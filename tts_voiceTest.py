import sys
import json
import os
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW")


def load_tts_config():
    return json.loads((PROJECT_ROOT / "tts_config.json").read_text())


def generate_elevenlabs(text: str, test_config: dict, tts_config: dict) -> bytes:
    from elevenlabs.client import ElevenLabs
    from elevenlabs import VoiceSettings

    client = ElevenLabs(api_key=tts_config["api_key"])
    audio = client.text_to_speech.convert(
        text=text,
        voice_id=test_config["voice_id"],
        model_id=tts_config.get("model", "eleven_multilingual_v2"),
        output_format=tts_config.get("output_format", "mp3_44100_128"),
        voice_settings=VoiceSettings(
            stability=0.5,
            similarity_boost=0.75,
            style=0.0,
            speed=test_config.get("speed", 0.75),
        ),
    )
    return b"".join(audio)


def generate_openai(text: str, test_config: dict, tts_config: dict) -> bytes:
    from pathlib import Path as P
    from openai import OpenAI
    import tempfile

    client = OpenAI(api_key=tts_config["api_key"])
    fmt = test_config.get("response_format", tts_config.get("response_format", "wav"))
    tmp = P(tempfile.mktemp(suffix=f".{fmt}"))
    model = tts_config.get("model", "gpt-4o-mini-tts")
    params = dict(
        model=model,
        voice=test_config.get("voice", tts_config.get("voice", "coral")),
        input=text,
        speed=test_config.get("speed", tts_config.get("speed", 1.0)),
        response_format=fmt,
    )
    # instructions only supported on gpt-4o-mini-tts
    if model == "gpt-4o-mini-tts":
        params["instructions"] = test_config.get("instructions", tts_config.get("instructions", ""))
    with client.audio.speech.with_streaming_response.create(**params) as response:
        response.stream_to_file(str(tmp))
    audio_bytes = tmp.read_bytes()
    tmp.unlink(missing_ok=True)
    return audio_bytes


def generate_google(text: str, test_config: dict, tts_config: dict) -> bytes:
    from google.cloud import texttospeech
    import os

    # Auth: service account key path in config or env var
    key_path = tts_config.get("credentials_path")
    if key_path:
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = key_path

    client = texttospeech.TextToSpeechClient()
    synthesis_input = texttospeech.SynthesisInput(text=text)
    voice = texttospeech.VoiceSelectionParams(
        language_code=test_config.get("language_code", tts_config.get("language_code", "en-US")),
        name=test_config.get("voice", tts_config.get("voice", "en-US-Studio-O")),
    )
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=test_config.get("speed", tts_config.get("speed", 1.0)),
        pitch=test_config.get("pitch", tts_config.get("pitch", 0.0)),
    )
    response = client.synthesize_speech(
        input=synthesis_input, voice=voice, audio_config=audio_config
    )
    return response.audio_content


PROVIDERS = {
    "elevenlabs": generate_elevenlabs,
    "openai": generate_openai,
    "google": generate_google,
}


def play(out_file: Path):
    try:
        subprocess.run(
            ["ffplay", "-nodisp", "-autoexit", str(out_file)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=True
        )
    except FileNotFoundError:
        os.startfile(str(out_file))


def test_voice(json_path: str):
    path = Path(json_path)
    test_config = json.loads(path.read_text())
    tts_config = load_tts_config()
    provider = tts_config["provider"]
    generate_fn = PROVIDERS[provider]
    voice_name = test_config["voice_name"]
    out_dir = path.parent

    print(f"Testing voice: {voice_name} (provider: {provider})")

    volume_boost = test_config.get("volume_boost", tts_config.get("volume_boost", 0))

    for i, line in enumerate(test_config["lines"], 1):
        print(f"  [{i}] {line}")
        audio_bytes = generate_fn(line, test_config, tts_config)
        fmt = test_config.get("response_format", tts_config.get("response_format", "wav"))
        out_file = out_dir / f"voicetest_{voice_name}_{i}.{fmt}"

        if volume_boost and fmt == "wav":
            from pydub import AudioSegment
            import io
            seg = AudioSegment.from_wav(io.BytesIO(audio_bytes))
            seg = seg + volume_boost  # dB boost
            buf = io.BytesIO()
            seg.export(buf, format="wav")
            audio_bytes = buf.getvalue()

        out_file.write_bytes(audio_bytes)
        print(f"  Saved: {out_file.name}")

    print(f"Done. {len(test_config['lines'])} clips saved.")


if __name__ == "__main__":
    test_voice(sys.argv[1])
