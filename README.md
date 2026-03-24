# Leedz Slideshow Generator

Claude-orchestrated pipeline that produces short narrated demo videos for [The Leedz](https://theleedz.com) marketing. Replaces manual Premiere workflow with a script-driven, AI-narrated video pipeline.

## What is The Leedz?

A peer-to-peer marketplace where gig-economy vendors (DJs, photographers, caterers, caricature artists, etc.) buy and sell overflow booking leads directly to each other. No middlemen, no aggregators. When you're booked for a date but leads keep coming in, post them on The Leedz and get paid instead of turning them away.

## How the Pipeline Works

```
STEP 1 — SCRIPT
  Drop numbered screenshots/clips into assets/
  Write narration lines in script.json (one line per asset)

STEP 2 — TTS (tts_generate.py)
  Reads script.json + tts_config.json
  Sends each line to TTS provider (OpenAI, ElevenLabs, or Google)
  Output: audio_0.wav, audio_1.wav, ...

STEP 3 — COMPOSITE (compose_video.py)
  Pairs each asset with its audio file
  Scales to 1080x1080, concatenates, mixes background music
  Output: final MP4
```

## Setup

### Prerequisites
- Python 3.11+
- FFmpeg installed and available on PATH
- API key for at least one TTS provider (OpenAI or ElevenLabs)

### Install

```bash
pip install openai elevenlabs pydub
```

### Configure

Copy the example config and add your API key:

```bash
cp tts_config.example.json tts_config.json
```

Edit `tts_config.json` with your provider and API key. See [SLIDESHOW_GEN.md](SLIDESHOW_GEN.md) for full field reference.

### FFmpeg

The scripts expect FFmpeg on your system. Update the `FFMPEG` and `FFPROBE` paths in `compose_video.py` if your install location differs.

## Usage

### 1. Prepare assets

Drop numbered image files into `assets/`:
```
assets/find_0.jpg
assets/find_1.jpg
assets/find_2.jpg
...
```

### 2. Write the script

Edit `script.json` — a flat array of blocks:

```json
[
  { "index": 0, "text": "Your narration line here.", "asset": "./assets/find_0.jpg" },
  { "index": 1, "text": "Next line.", "asset": "./assets/find_1.jpg" }
]
```

### 3. Generate audio

```bash
python tts_generate.py .
```

Produces `audio_0.wav`, `audio_1.wav`, etc.

### 4. Compose video

```bash
python compose_video.py .
```

Produces the final MP4 (filename set in `tts_config.json` → `output` field).

### Voice testing

Audition different voices without running the full pipeline:

```bash
python tts_voiceTest.py test/test_openai_sage.json
```

Test configs for OpenAI and ElevenLabs voices are in `test/`.

## Output Specs

- Resolution: 1080x1080 (square, optimized for Instagram/social)
- Codec: H.264 + AAC 128kbps
- Frame rate: 30fps
- Background music ducked under narration

## Supported TTS Providers

| Provider | Model | Meta-prompt | Notes |
|----------|-------|-------------|-------|
| OpenAI | gpt-4o-mini-tts | Yes (`instructions` field) | Current default |
| ElevenLabs | eleven_multilingual_v2 | No | Uses voice_settings |
| Google Cloud | various | SSML support | Wired but not configured |

## Project Structure

```
├── compose_video.py        # Step 3: asset + audio → MP4
├── tts_generate.py         # Step 2: script → audio files
├── tts_voiceTest.py        # Voice audition tool
├── tts_config.json         # Provider/voice config (NOT in repo — has API key)
├── tts_config.example.json # Template config (safe to commit)
├── script.json             # Narration script
├── requirements.txt        # Python dependencies
├── assets/                 # Screenshots and clips
├── test/                   # Voice test configs
├── SKILL/                  # Claude Code skill definitions
├── SLIDESHOW_GEN.md        # Full pipeline documentation
└── SLIDESHOW_SEO.md        # SEO video page generation docs
```

## License

Private project. All rights reserved.
