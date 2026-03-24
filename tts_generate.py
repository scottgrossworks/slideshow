import sys
import json
import io
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW")


def load_config():
    return json.loads((PROJECT_ROOT / "tts_config.json").read_text())


def load_script(folder):
    return json.loads((folder / "script.json").read_text())


def generate_elevenlabs(text: str, config: dict) -> bytes:
    import wave
    import struct
    from elevenlabs.client import ElevenLabs
    from elevenlabs import VoiceSettings

    client = ElevenLabs(api_key=config["api_key"])
    vs = config.get("voice_settings", {})
    output_format = config.get("output_format", "mp3_44100_128")
    audio = client.text_to_speech.convert(
        text=text,
        voice_id=config["voice_id"],
        model_id=config["model"],
        output_format=output_format,
        voice_settings=VoiceSettings(
            stability=vs.get("stability", 0.5),
            similarity_boost=vs.get("similarity_boost", 0.75),
            style=vs.get("style", 0.0),
            speed=config.get("speed", 0.75),
        ),
    )
    raw_bytes = b"".join(audio)

    # Convert mp3 to wav so compose_video gets consistent format
    if output_format.startswith("mp3"):
        import subprocess, tempfile
        FFMPEG = r"C:\Users\Scott\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe"
        tmp_mp3 = tempfile.mktemp(suffix=".mp3")
        tmp_wav = tempfile.mktemp(suffix=".wav")
        Path(tmp_mp3).write_bytes(raw_bytes)
        subprocess.run([FFMPEG, "-y", "-i", tmp_mp3, tmp_wav], capture_output=True)
        wav_bytes = Path(tmp_wav).read_bytes()
        Path(tmp_mp3).unlink(missing_ok=True)
        Path(tmp_wav).unlink(missing_ok=True)
        return wav_bytes

    # pcm formats return raw PCM — wrap in WAV header
    if output_format.startswith("pcm_"):
        sample_rate = int(output_format.split("_")[1])
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(raw_bytes)
        return buf.getvalue()

    return raw_bytes


def generate_openai(text: str, config: dict) -> bytes:
    import tempfile
    from openai import OpenAI

    client = OpenAI(api_key=config["api_key"])
    fmt = config.get("response_format", "wav")
    tmp = Path(tempfile.mktemp(suffix=f".{fmt}"))
    model = config.get("model", "gpt-4o-mini-tts")
    params = dict(
        model=model,
        voice=config.get("voice", "coral"),
        input=text,
        speed=config.get("speed", 1.0),
        response_format=fmt,
    )
    if model == "gpt-4o-mini-tts":
        params["instructions"] = config.get("instructions", "")
    with client.audio.speech.with_streaming_response.create(**params) as response:
        response.stream_to_file(str(tmp))
    audio_bytes = tmp.read_bytes()
    tmp.unlink(missing_ok=True)
    return audio_bytes


PROVIDERS = {
    "elevenlabs": generate_elevenlabs,
    "openai": generate_openai,
}


def generate_single_take(script, config, folder, fmt):
    """Generate all audio in one API call, detect silence timestamps."""
    from pydub import AudioSegment
    from pydub.silence import detect_nonsilent

    # Join all lines with double newline to encourage pauses
    full_text = "\n\n".join([block["text"] for block in script])

    # Append pause hint to instructions (don't modify config)
    instructions = config.get("instructions", "")
    instructions += " Insert a clear 2 second pause between each sentence."

    print(f"  Generating single-take ({len(script)} blocks)...")
    print(f"  Full text: {len(full_text)} chars")

    # Single API call via openai
    from openai import OpenAI
    client = OpenAI(api_key=config["api_key"])
    model = config.get("model", "gpt-4o-mini-tts")
    params = dict(
        model=model,
        voice=config.get("voice", "coral"),
        input=full_text,
        speed=config.get("speed", 1.0),
        response_format=fmt,
        instructions=instructions,
    )

    full_path = folder / f"full_audio.{fmt}"
    with client.audio.speech.with_streaming_response.create(**params) as response:
        response.stream_to_file(str(full_path))

    # Volume boost
    boost = config.get("volume_boost", 0)
    audio = AudioSegment.from_file(str(full_path))
    if boost and fmt == "wav":
        audio = audio + boost
        audio.export(str(full_path), format="wav")
        audio = AudioSegment.from_file(str(full_path))

    print(f"  Full audio: {len(audio)/1000:.1f}s")

    # Find ALL silences with low threshold, then pick the N-1 longest as split points
    from pydub.silence import detect_silence

    num_splits_needed = len(script) - 1

    # Detect all silences (use short min_silence_len to find everything)
    silences = detect_silence(audio, min_silence_len=150, silence_thresh=-35, seek_step=10)
    print(f"  Found {len(silences)} silence gaps")

    if len(silences) < num_splits_needed:
        print(f"  Not enough silences ({len(silences)}) for {num_splits_needed} splits. Falling back...")
        full_path.unlink(missing_ok=True)
        return False

    # Calculate duration of each silence gap
    silence_durations = []
    for start_ms, end_ms in silences:
        duration = end_ms - start_ms
        midpoint = (start_ms + end_ms) / 2
        silence_durations.append((duration, midpoint, start_ms, end_ms))

    # Sort by duration (longest first), pick top N-1
    silence_durations.sort(key=lambda x: x[0], reverse=True)
    best_splits = silence_durations[:num_splits_needed]

    # Sort the chosen splits by time position (left to right)
    best_splits.sort(key=lambda x: x[1])

    print(f"  Using {num_splits_needed} longest silences as split points:")
    for dur, mid, s, e in best_splits:
        print(f"    {s}ms-{e}ms ({dur}ms gap)")

    # Build speech ranges from split points
    # Range 0: start of audio -> midpoint of first split
    # Range N: midpoint of last split -> end of audio
    split_midpoints = [int(s[1]) for s in best_splits]

    timestamps = []
    # First segment
    timestamps.append([0, split_midpoints[0]])
    # Middle segments
    for i in range(len(split_midpoints) - 1):
        timestamps.append([split_midpoints[i], split_midpoints[i + 1]])
    # Last segment
    timestamps.append([split_midpoints[-1], len(audio)])

    print(f"  Segments:")
    for i, (start_ms, end_ms) in enumerate(timestamps):
        duration_s = (end_ms - start_ms) / 1000
        print(f"  [{i}] {start_ms}ms -> {end_ms}ms ({duration_s:.1f}s)")

    # Write timestamps JSON for compose_video.py
    timestamps_path = folder / "timestamps.json"
    timestamps_path.write_text(json.dumps(timestamps))

    print(f"  Single-take complete. Timestamps saved.")
    return True


def generate_per_line(script, config, folder, fmt):
    """Original per-line generation (fallback)."""
    provider = config["provider"]
    generate_fn = PROVIDERS[provider]
    volume_boost = config.get("volume_boost", 0)

    for block in script:
        idx = block["index"]
        text = block["text"]
        print(f"  [{idx}] {text}")
        audio_bytes = generate_fn(text, config)

        if volume_boost and fmt == "wav":
            from pydub import AudioSegment
            seg = AudioSegment.from_wav(io.BytesIO(audio_bytes))
            seg = seg + volume_boost
            buf = io.BytesIO()
            seg.export(buf, format="wav")
            audio_bytes = buf.getvalue()

        out_path = folder / f"audio_{idx}.{fmt}"
        out_path.write_bytes(audio_bytes)
        print(f"  Saved {out_path.name}")


def generate_audio(folder_path: str):
    folder = Path(folder_path)
    script = load_script(folder)
    config = load_config()
    provider = config["provider"]
    fmt = config.get("response_format", "wav")

    print(f"Using TTS provider: {provider}, voice: {config.get('voice')}, speed: {config.get('speed')}")

    if provider == "openai":
        success = generate_single_take(script, config, folder, fmt)
        if not success:
            generate_per_line(script, config, folder, fmt)
    else:
        generate_per_line(script, config, folder, fmt)

    print(f"Done. {len(script)} audio files generated.")


if __name__ == "__main__":
    generate_audio(sys.argv[1])
