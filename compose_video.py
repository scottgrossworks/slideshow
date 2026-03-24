import sys
import json
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW")

FFMPEG = r"C:\Users\Scott\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
FFPROBE = r"C:\Users\Scott\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffprobe.exe"

SCALE_FILTER = "scale=1080:1080:force_original_aspect_ratio=decrease,pad=1080:1080:(ow-iw)/2:(oh-ih)/2:black"

INTRO_DURATION = 1  # seconds of silent intro on first slide


def load_config():
    return json.loads((PROJECT_ROOT / "tts_config.json").read_text())


def load_script(folder):
    return json.loads((folder / "script.json").read_text())


def get_duration(file_path: str) -> float:
    result = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", file_path],
        capture_output=True, text=True
    )
    return float(result.stdout.strip())


def make_segment_video(asset_path: str, audio_path: str, output: str):
    """Create a video segment from one asset + one audio clip (legacy per-line mode)."""
    ext = Path(asset_path).suffix.lower()

    if ext in (".png", ".jpg", ".jpeg"):
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-loop", "1",
            "-i", asset_path,
            "-i", audio_path,
            "-vf", SCALE_FILTER,
            "-c:v", "libx264", "-tune", "stillimage",
            "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p", "-shortest",
            output
        ], check=True)
    elif ext == ".gif":
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-ignore_loop", "0",
            "-r", "1",
            "-i", asset_path,
            "-i", audio_path,
            "-vf", SCALE_FILTER,
            "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p", "-shortest",
            output
        ], check=True)
    elif ext == ".mp4":
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-i", asset_path,
            "-i", audio_path,
            "-vf", SCALE_FILTER,
            "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p", "-shortest",
            output
        ], check=True)
    else:
        raise ValueError(f"Unsupported asset type: {ext}")


def compose_single_take(folder, script, config):
    """Compose video using single audio file + silence timestamps."""
    from pydub import AudioSegment

    full_audio_path = folder / f"full_audio.{config.get('response_format', 'wav')}"
    timestamps_path = folder / "timestamps.json"

    if not full_audio_path.exists() or not timestamps_path.exists():
        return False

    timestamps = json.loads(timestamps_path.read_text())
    audio = AudioSegment.from_file(str(full_audio_path))
    music_path = config.get("music")
    temp_files = []

    # resolve music path
    music_full = None
    if music_path:
        music_full = str((PROJECT_ROOT / music_path).resolve())
        if not Path(music_full).exists():
            print(f"Warning: music file not found: {music_full}, skipping music")
            music_full = None

    # Build segments: each slide shows during its speech range
    # Add intro silence before first segment
    # Slide transitions happen at the midpoint of each silence gap

    # Calculate slide durations:
    # - Intro: INTRO_DURATION seconds on first slide
    # - Each slide: from midpoint of preceding silence to midpoint of following silence
    # - First slide: from 0 to midpoint of first gap
    # - Last slide: from midpoint of last gap to end of audio

    # Build transition points (midpoints of silence gaps between speech segments)
    transitions = [0.0]  # start
    for i in range(len(timestamps) - 1):
        gap_start = timestamps[i][1]      # end of current speech
        gap_end = timestamps[i + 1][0]    # start of next speech
        midpoint = (gap_start + gap_end) / 2
        transitions.append(midpoint / 1000)  # convert to seconds
    transitions.append(len(audio) / 1000)    # end of audio

    # Add intro duration offset to all transitions
    for i in range(len(transitions)):
        transitions[i] += INTRO_DURATION

    total_duration = transitions[-1]

    print(f"  Total duration: {total_duration:.1f}s (including {INTRO_DURATION}s intro)")

    # Build silent intro + full audio as one track
    intro_silence = AudioSegment.silent(duration=INTRO_DURATION * 1000)
    combined_audio = intro_silence + audio
    combined_audio_path = str(folder / "_temp_combined_audio.wav")
    combined_audio.export(combined_audio_path, format="wav")
    temp_files.append(combined_audio_path)

    # Build video segments — one per slide with its duration
    for i, block in enumerate(script):
        asset = block.get("asset")
        if not asset:
            print(f"  [{i}] No asset, skipping")
            continue

        asset_path = str((PROJECT_ROOT / asset).resolve())
        slide_start = transitions[i]
        slide_end = transitions[i + 1]
        slide_duration = slide_end - slide_start

        seg_output = str(folder / f"_temp_seg_{i}.mp4")
        print(f"  [{i}] {Path(asset_path).name} ({slide_duration:.1f}s)")

        ext = Path(asset_path).suffix.lower()
        if ext in (".png", ".jpg", ".jpeg"):
            subprocess.run([
                FFMPEG, "-y", "-loglevel", "error",
                "-loop", "1",
                "-i", asset_path,
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                "-vf", SCALE_FILTER,
                "-c:v", "libx264", "-tune", "stillimage",
                "-c:a", "aac", "-b:a", "128k",
                "-pix_fmt", "yuv420p",
                "-t", f"{slide_duration:.3f}",
                seg_output
            ], check=True)
        elif ext == ".gif":
            subprocess.run([
                FFMPEG, "-y", "-loglevel", "error",
                "-ignore_loop", "0",
                "-i", asset_path,
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                "-vf", SCALE_FILTER,
                "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
                "-pix_fmt", "yuv420p",
                "-t", f"{slide_duration:.3f}",
                seg_output
            ], check=True)
        elif ext == ".mp4":
            subprocess.run([
                FFMPEG, "-y", "-loglevel", "error",
                "-i", asset_path,
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                "-vf", SCALE_FILTER,
                "-c:v", "libx264", "-c:a", "aac", "-b:a", "128k",
                "-pix_fmt", "yuv420p",
                "-t", f"{slide_duration:.3f}",
                seg_output
            ], check=True)

        temp_files.append(seg_output)

    # Concatenate all video segments (video only, no audio yet)
    seg_files = [f for f in temp_files if f.endswith(".mp4")]
    concat_file = folder / "_concat_list.txt"
    concat_file.write_text("\n".join(f"file '{f}'" for f in seg_files))

    silent_video = str(folder / "_temp_silent_video.mp4")
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy", silent_video
    ], check=True)
    temp_files.append(silent_video)

    # Merge the combined audio (intro silence + full narration) onto the video
    no_music_output = str(folder / "_temp_no_music.mp4")
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-i", silent_video,
        "-i", combined_audio_path,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        no_music_output
    ], check=True)
    temp_files.append(no_music_output)

    # Mix background music
    output_name = config.get("output", "output.mp4")
    final_output = str(folder / output_name)
    if music_full:
        video_duration = get_duration(no_music_output)
        print(f"  Mixing music: {Path(music_full).name} (video duration: {video_duration:.1f}s)")
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-i", no_music_output,
            "-stream_loop", "-1", "-i", music_full,
            "-filter_complex",
            f"[1:a]volume={config.get('music_volume', 0.08)}[music];[0:a][music]amix=inputs=2:duration=first[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            final_output
        ], check=True)
    else:
        Path(no_music_output).rename(final_output)

    # Cleanup
    for f in temp_files:
        Path(f).unlink(missing_ok=True)
    concat_file.unlink(missing_ok=True)
    full_audio_path.unlink(missing_ok=True)
    timestamps_path.unlink(missing_ok=True)
    # Remove any stale per-line audio files
    for block in script:
        stale = folder / f"audio_{block['index']}.{config.get('response_format', 'wav')}"
        stale.unlink(missing_ok=True)

    print(f"Done: {final_output}")
    return True


def compose_per_line(folder, script, config):
    """Original per-line composition (fallback)."""
    fmt = config.get("response_format", "wav")
    music_path = config.get("music")
    temp_files = []

    # resolve music path
    music_full = None
    if music_path:
        music_full = str((PROJECT_ROOT / music_path).resolve())
        if not Path(music_full).exists():
            print(f"Warning: music file not found: {music_full}, skipping music")
            music_full = None

    # 2-second silent intro
    first_asset = script[0].get("asset")
    if first_asset:
        intro_asset = str((PROJECT_ROOT / first_asset).resolve())
        intro_output = str(folder / "_temp_seg_intro.mp4")
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-loop", "1",
            "-i", intro_asset,
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
            "-vf", SCALE_FILTER,
            "-c:v", "libx264", "-tune", "stillimage",
            "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            "-t", "1.5",
            intro_output
        ], check=True)
        temp_files.append(intro_output)
        print("  [intro] silent intro on first slide")

    for block in script:
        idx = block["index"]
        asset = block.get("asset")
        if not asset:
            print(f"  [{idx}] No asset, skipping")
            continue

        asset_path = str((PROJECT_ROOT / asset).resolve())
        audio_path = str(folder / f"audio_{idx}.{fmt}")

        if not Path(audio_path).exists():
            print(f"  [{idx}] No audio file {audio_path}, skipping")
            continue

        seg_output = str(folder / f"_temp_seg_{idx}.mp4")
        print(f"  [{idx}] {Path(asset_path).name} + audio_{idx}.{fmt}")
        make_segment_video(asset_path, audio_path, seg_output)
        temp_files.append(seg_output)

    if not temp_files:
        print("No segments produced. Nothing to compose.")
        return

    concat_file = folder / "_concat_list.txt"
    concat_file.write_text("\n".join(f"file '{f}'" for f in temp_files))

    no_music_output = str(folder / "_temp_no_music.mp4")
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy", no_music_output
    ], check=True)

    output_name = config.get("output", "output.mp4")
    final_output = str(folder / output_name)
    if music_full:
        video_duration = get_duration(no_music_output)
        print(f"  Mixing music: {Path(music_full).name} (video duration: {video_duration:.1f}s)")
        subprocess.run([
            FFMPEG, "-y", "-loglevel", "error",
            "-i", no_music_output,
            "-stream_loop", "-1", "-i", music_full,
            "-filter_complex",
            f"[1:a]volume={config.get('music_volume', 0.08)}[music];[0:a][music]amix=inputs=2:duration=first[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            final_output
        ], check=True)
        Path(no_music_output).unlink(missing_ok=True)
    else:
        Path(no_music_output).rename(final_output)

    for f in temp_files:
        Path(f).unlink(missing_ok=True)
    concat_file.unlink(missing_ok=True)

    for block in script:
        audio_file = folder / f"audio_{block['index']}.{fmt}"
        audio_file.unlink(missing_ok=True)

    print(f"Done: {final_output}")


def compose_video(folder_path: str):
    folder = Path(folder_path)
    script = load_script(folder)
    config = load_config()

    # Try single-take mode (timestamps.json + full_audio.wav)
    success = compose_single_take(folder, script, config)

    if not success:
        # Fall back to per-line mode (audio_0.wav, audio_1.wav, etc.)
        compose_per_line(folder, script, config)


if __name__ == "__main__":
    compose_video(sys.argv[1])
