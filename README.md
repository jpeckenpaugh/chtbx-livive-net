<p align="center">
  <a href="https://www.livive.net/">
    <img src="docs/assets/livive-banner.png" alt="Livive — interactive portfolio of games, AI/ML, vision, language, and dev tools" width="100%">
  </a>
</p>

# chtbx-livive-net

Zero-shot voice cloning with [Chatterbox](https://github.com/resemble-ai/chatterbox)
— clone a voice from a short reference clip and render web-optimized audio for
[chtbx.livive.net](https://chtbx.livive.net/).

[![CI](https://github.com/jpeckenpaugh/chtbx-livive-net/actions/workflows/ci.yml/badge.svg)](https://github.com/jpeckenpaugh/chtbx-livive-net/actions/workflows/ci.yml)
[![Live demo](https://img.shields.io/badge/demo-chtbx.livive.net-22d3ee)](https://chtbx.livive.net/)
[![Python 3.14](https://img.shields.io/badge/python-3.14-3776ab)](https://www.python.org/downloads/)

**▶ [Hear the four voice demos](https://chtbx.livive.net/)** — the same sentence
rendered in four zero-shot clones: Jarad, Einstein, Gemini 4 Carbon, and GPT 6.2
Astra.

<p align="center">
  <a href="https://chtbx.livive.net/">
    <img src="docs/assets/demo.png" alt="Four-voice Chatterbox demo page: Jarad, Einstein, Gemini 4 Carbon, and GPT 6.2 Astra audio players" width="100%">
  </a>
</p>
<p align="center"><sub>Four voices, one sentence · <a href="https://chtbx.livive.net/">Listen live</a> · <a href="https://www.livive.net/p/chtbx-livive-net/">Livive project page</a></sub></p>

## What it is

- **Zero-shot cloning.** Chatterbox conditions on a 3–10 s reference clip;
  nothing is trained or fine-tuned.
- **Four voice prints.** Jarad's original recording, an Einstein print derived
  from a 1943 broadcast, and the fictional Gemini 4 Carbon and GPT 6.2 Astra
  personas.
- **Batch web rendering.** `render_phrases.py` loads the model once and turns
  line-based phrase or sentence-span manifests into mono 24 kHz, 64 kbps MP3.
- **Consistent levels.** Active-speech RMS normalization to −25 dBFS with a
  −1 dBFS peak ceiling keeps a clip set within about 1 dB without limiter
  pumping.
- **Static, shipped demo.** `index.html`, `audio/v1/`, and `audio/voices/v1/`
  are served directly by GitHub Pages at chtbx.livive.net; Docker and a
  `unittest` suite are included.

## Quick start

```sh
# One-time setup: create .venv (Python 3.14) and install chatterbox-tts
./install.sh

# Synthesize a phrase in a cloned voice
.venv/bin/python gen.py \
  --ref refs/jarad.m4a \
  --text "Artificial Intelligence & Machine Learning" \
  --out out/voice.wav

make web        # phrases.txt -> audio/v1/ (mono 24 kHz MP3)
make preview    # play out/voice.wav
```

Verify the pipeline and run the unit tests:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Or run through Docker:

```sh
docker compose -f docker/compose.yaml run --rm chatterbox --help
```

## Documentation

| Doc | Contents |
| --- | --- |
| [Full guide](docs/guide.md) | voice patterns, demo page, MP3 and level rationale, span rendering, tuning knobs, troubleshooting |
| [Default config](config/default.toml) | sample rate, channels, bitrate, normalization, synthesis defaults |
| [Phrase manifest](phrases.txt) | portfolio phrases rendered to `audio/v1/` |
| [Span manifests](spans/) | per-voice sentence-span examples for Einstein, Carbon, and Astra |

## Project layout

```
audio/      committed web audio: v1 phrase clips, voices/v1 demo MP3s
config/     default.toml synthesis and encoding defaults
docker/     Dockerfile and compose service
docs/       full guide and image assets
out/        generated WAVs and intermediates (gitignored)
refs/       voice prints: Jarad, Einstein, Carbon, Astra
spans/      per-voice sentence-span manifests
tests/      unittest suite
```

Root entrypoints: `gen.py` (single phrase), `render_phrases.py` (batch
manifests), `render_voice_demos.py` (four demo clips), and `index.html` (the
static demo page).

## License

No repository-wide license file is included, so the source and generated audio
are not licensed for reuse by default. The Einstein print
(`refs/einstein/einstein-1943.wav`) is derived from a CC BY-SA 3.0 recording and
carries that obligation independently.

-----

[![Mapped by AI-Atlas](https://getaiatlas.com/api/badge/jpeckenpaugh/chtbx-livive-net)](https://getaiatlas.com/projects/jpeckenpaugh/chtbx-livive-net)
