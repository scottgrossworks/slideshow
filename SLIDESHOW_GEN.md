# Leedz Slideshow Generator

## What Is This?
Claude-orchestrated pipeline to produce short (~10 sec) narrated demo videos for The Leedz marketing. Replaces manual Premiere workflow. Not a standalone app. Claude calls Python tools that pass info to each other and dump the result in a local directory.

## UX
1. Scott drops assets (screenshots + short video clips) in `SLIDESHOW\assets\`
2. Scott provides script lines (in chat or edits `script.json` directly)
3. Claude verifies asset-to-script matching, orchestrates the pipeline, drops final MP4 in the folder

Fire and forget.

---

## Pipeline

```
STEP 1 — SCRIPT (Claude or Scott):
  script.json is a flat array of blocks: [{index, text, asset}, ...]
  Each block = one narration line + one asset
  Claude generates script OR Scott writes/edits it directly
  Output: script.json saved to SLIDESHOW\

STEP 2 — TTS (tts_generate.py):
  Reads script.json (flat array of blocks)
  Reads tts_config.json for provider, voice, speed, instructions, volume_boost
  Sends each block's text to TTS provider
  Applies volume boost via pydub (if configured, WAV only)
  Output: audio_0.wav, audio_1.wav, etc. in SLIDESHOW\

STEP 3 — COMPOSITE (compose_video.py):
  Reads script.json (flat array) + assets + audio_N.wav files
  Reads tts_config.json for music path
  FFmpeg scales each asset to 1080x1080, pairs with audio
  Concatenates all segments, mixes background music under narration
  Output: output.mp4 in SLIDESHOW\
```

---

## Folder Structure

```
C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\
  tts_config.json       ← voice/provider config (provider, api_key, voice, speed, music, etc.)
  script.json           ← flat array of {index, text, asset} blocks
  tts_generate.py       ← Step 2: generates audio from script
  tts_voiceTest.py      ← voice audition tool (separate from main pipeline)
  compose_video.py      ← Step 3: composites assets + audio into MP4
  requirements.txt      ← Python dependencies
  audio_0.wav           ← tts_generate.py creates (Step 2)
  audio_1.wav
  ...
  output.mp4            ← compose_video.py creates (Step 3)
  assets\
    share_0.jpg         ← numbered assets
    share_1.jpg
    ...
    share_7.jpg
    deLaSoul_loop_1.wav ← background music track
  test\                 ← voice audition test JSONs (not part of main pipeline)
    test_openai_sage.json
    test_openai_nova.json
    ...
  SKILL\
    SKILL.md            ← Claude skill instructions (mirror of ~/.claude/skills/)
```

---

## Two JSON Files — Separate Concerns

### tts_config.json — Voice/Provider Config
All TTS settings live here. Never contains script lines.

```json
{
  "provider": "openai",
  "api_key": "...",
  "model": "gpt-4o-mini-tts",
  "voice_name": "sage",
  "voice": "sage",
  "speed": 1.3,
  "response_format": "wav",
  "volume_boost": 2,
  "music": "./assets/deLaSoul_loop_1.wav",
  "instructions": "Instructional video for software product..."
}
```

**Fields:**
- `provider` — "openai", "elevenlabs", or "google"
- `api_key` — provider API key
- `model` — TTS model name
- `voice_name` — human-readable voice name
- `voice` — voice ID/name for the API
- `speed` — playback speed (provider-specific range)
- `response_format` — output audio format ("wav" or "mp3")
- `volume_boost` — dB boost applied via pydub post-processing (WAV only). 0 = no boost.
- `music` — path to background music file, relative to SLIDESHOW root
- `instructions` — meta-prompt for OpenAI TTS (how to speak, what to emphasize). OpenAI gpt-4o-mini-tts only.

### script.json — Narration Script
Flat array of blocks. Each block = one narration line paired with one asset.

```json
[
  {
    "index": 0,
    "text": "Answering emails will turn your side-hustle into a full-time job.",
    "asset": "./assets/share_0.jpg"
  },
  {
    "index": 1,
    "text": "Sometimes you get a request you just don't want.",
    "asset": "./assets/share_1.jpg"
  }
]
```

**Fields:**
- `index` — block number, matches the number in the asset filename and the output audio filename (`audio_0.wav`)
- `text` — narration line for TTS
- `asset` — (optional) path to image or video clip, relative to SLIDESHOW root. If omitted, compose_video.py skips that block.

---

## Asset-to-Script Matching

Assets and script blocks are paired by index number. `share_0.jpg` maps to the block with `"index": 0`.

**When the match is clear:** asset filenames are numbered and count matches script block count. Claude auto-maps.

**When the match is ambiguous:** different counts, non-numbered filenames, or unclear pairing. Claude asks Scott to clarify before modifying script.json. Claude never silently drops assets or script lines.

**When Scott drops new assets:** Claude compares to existing script.json blocks. If counts or names don't align, Claude asks.

**When Scott provides new script lines:** Claude checks if assets exist. If asset count matches line count and naming is numbered, auto-map. Otherwise ask.

---

## Duration Logic
- **Images:** duration = length of TTS audio for that sentence
- **Video clips:** duration = clip length (trimmed to audio length via `-shortest`)
- Total video length = sum of all segment durations

---

## Script Generation Rules (Claude, Step 1)

When Claude writes the narration script:

- One sentence per asset.
- Short, punchy. 5-12 words per sentence.
- Scott's voice: vendor-at-a-bar, not startup pitch.
- No em dashes. No flourishes. No filler words.
- Lead with one of three messaging angles based on the video topic:
  - **Pain Hook**: "Tired of paying $30 for ghosted leads?"
  - **The Flip**: "What if 'sorry, I'm booked' made you money?"
  - **The Vision**: "Vendors taking back control. No middlemen."
- Never say: "game-changer," "disrupt," "revolutionary," "download our app," "sign up now"
- Always say: "try it free," "check it out" (if CTA needed)

---

## tts_generate.py

### Location
`C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\tts_generate.py`

### What It Does
Reads `script.json` (flat array) from the working folder. Reads `tts_config.json` from PROJECT_ROOT for provider/voice settings. Sends each block's text to the TTS provider. Applies volume boost if configured. Saves audio files.

### Input
- Path to working folder (command line arg)
- Expects `script.json` in that folder
- Reads `tts_config.json` from `SLIDESHOW\tts_config.json`

### Output
- `audio_0.wav`, `audio_1.wav`, etc. in the working folder (index matches block index)

### Usage
```
python tts_generate.py C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW
```

### Pluggable TTS
Provider is set in `tts_config.json`. Change `"provider"` field to switch. No code changes needed.

**Supported providers:**
- `openai` — gpt-4o-mini-tts. Supports `instructions` meta-prompt. Current default.
- `elevenlabs` — eleven_multilingual_v2. No meta-prompt. Uses voice_settings.
- `google` — Google Cloud TTS. Wired but not configured. Largest voice catalog, SSML support.

---

## tts_voiceTest.py

### Location
`C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\tts_voiceTest.py`

### What It Does
Voice audition tool. Separate from the main pipeline. Takes a test JSON with voice params + lines. Reads `tts_config.json` for provider/API key. Generates audio per line, saves to disk.

### Input
- Test JSON file path (command line arg)
- Test JSON contains: `voice_name`, `voice`, `speed`, `lines[]`, optionally `instructions`, `volume_boost`

### Output
- `voicetest_<voice_name>_1.wav`, `voicetest_<voice_name>_2.wav`, etc.

### Usage
```
python tts_voiceTest.py test\test_openai_sage.json
```

---

## compose_video.py

### Location
`C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\compose_video.py`

### What It Does
Reads `script.json` (flat array) from the working folder. For each block, pairs the asset with its `audio_N.wav` file. Scales all assets to 1080x1080. Concatenates segments. Mixes background music under narration if configured in `tts_config.json`.

### Input
- Path to working folder (command line arg)
- Expects `script.json`, all asset files, and all `audio_N.wav` files in that folder
- Reads `tts_config.json` for music path

### Output
- `output.mp4` in the working folder

### Usage
```
python compose_video.py C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW
```

### FFmpeg Logic

For each block:
1. If asset is an image (.png, .jpg, .jpeg): hold image for audio duration
2. If asset is a video clip (.mp4): use clip, trim to audio length
3. Scale+pad to 1080x1080
4. Encode with libx264 + AAC

Then concatenate all segment videos. Then mix background music (looped, ducked to 15% volume) if music path is set.

### Output Specs
- Codec: H.264 (libx264)
- Audio: AAC 128kbps
- Resolution: **1080x1080** (square)
- Frame rate: 30fps for image segments
- Scale filter: `scale=1080:1080:force_original_aspect_ratio=decrease,pad=1080:1080:(ow-iw)/2:(oh-ih)/2:black`

---

## Dependencies

### Required
- Python 3.11+ (installed)
- `openai` package (installed)
- `pydub` package (installed) — for volume boost post-processing
- FFmpeg (installed)

### Optional (for provider switching)
- `elevenlabs` package: `pip install elevenlabs`
- `google-cloud-texttospeech` package: `pip install google-cloud-texttospeech`

---

## Provider Details

### OpenAI TTS (current)
- **Model:** `gpt-4o-mini-tts` (current best. Replaces tts-1/tts-1-hd.)
- **Voices:** alloy, ash, ballad, coral, echo, fable, onyx, nova, sage, shimmer
- **Speed:** range 0.25 - 4.0. Default 1.0.
- **Meta-prompt:** YES. The `instructions` field tells the voice what to emphasize, tone, pacing.
- `tts-1` and `tts-1-hd` do NOT support instructions. Never use them.
- **Install:** `pip install openai`

### ElevenLabs
- **Model:** `eleven_multilingual_v2`
- **Speed:** 0.75 default. Stock voices run fast. Range: 0.5 - 2.0.
- **No meta-prompt.** Voice settings (stability, similarity_boost, style) only.
- **Install:** `pip install elevenlabs`

### Google Cloud TTS (future)
- Wired in code but not configured (no service account key).
- Largest voice catalog: Studio, Neural2, WaveNet tiers.
- Full SSML support for fine-grained delivery control.
- **Install:** `pip install google-cloud-texttospeech`

---

## Voice & Tone

**Scott sounds like:**
- A vendor at a trade show bar after hours
- Someone who's been burned and found a better way
- Helpful, not preachy. Confident but not arrogant.
- Funny when appropriate. He draws cartoons for a living.

**Scott NEVER sounds like:**
- A startup founder pitching VCs
- A marketing agency or corporate press release
- Someone selling snake oil. Desperate or begging.

**Writing rules:**
- No em dashes (they read as AI-generated)
- Short sentences. Not compound, not complex.
- Specific details > vague advice
- No flourishes, no unnecessary qualifiers

**Messaging angles (pick one per video):**
1. **Pain Hook**: "Paying $30+ for ghosted leads that went to 5 other vendors."
2. **The Flip**: "What if 'sorry, I'm booked' made you money?"
3. **The Vision**: "Vendors taking back control. No middlemen."

**Anti-patterns (never say):**
- "Download our app" (web platform)
- "Sign up now!" (too pushy)
- "The #1 platform for..." (unsubstantiated)
- "Disruptive" / "game-changing" / "revolutionary"
- Fake urgency, fake testimonials

---

## Product Context

**The Leedz** (theleedz.com) is a P2P marketplace where gig-economy vendors buy and sell overflow booking leads directly to each other.

**How sharing works:**
- Forward booking email to share@theleedz.com, or create manually from dashboard
- Set your price
- Other vendors in the same trade see it and buy through Square
- Seller gets paid. 9% Leedz fee + 3% Square.

**How buying works:**
- Subscribe to your trades (DJ, Photographer, etc.)
- Browse leedz on dashboard or email find@theleedz.com
- Buy through Square checkout. Full client details emailed.

**How login works:**
- Email grow@theleedz.com. Get magic link. Click. Done. No passwords.

---

## File Paths
- This doc: `C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW_GEN.md`
- Project root: `C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\`
- tts_generate.py: `SLIDESHOW\tts_generate.py`
- tts_voiceTest.py: `SLIDESHOW\tts_voiceTest.py`
- compose_video.py: `SLIDESHOW\compose_video.py`
- tts_config.json: `SLIDESHOW\tts_config.json`
- script.json: `SLIDESHOW\script.json`
- Assets: `SLIDESHOW\assets\`
- Voice tests: `SLIDESHOW\test\`
- Skill: `SLIDESHOW\SKILL\SKILL.md`
- Claude skill (active): `C:\Users\Scott\.claude\skills\leedz-slideshow-gen\SKILL.md`

---

## Status
- Design doc: current (this file)
- tts_generate.py: written, reads flat array script.json + tts_config.json
- tts_voiceTest.py: written, working (used for voice auditions)
- compose_video.py: written, reads flat array script.json + tts_config.json for music
- script.json: written, 8 blocks mapped to share_0.jpg through share_7.jpg
- tts_config.json: written, OpenAI provider, sage voice, speed 1.3
- FFmpeg: installed
- Voice selected: OpenAI sage (female), speed 1.3, volume boost +2dB
- Background music: deLaSoul_loop_1.wav, ducked to 15% under narration
