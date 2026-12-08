[![Livive](docs/assets/livive-banner.png)](https://www.livive.net/)

# Chatterbox Voice-Clone Experiment

Zero-shot voice cloning with [Chatterbox](https://github.com/resemble-ai/chatterbox) for [chtbx.livive.net](https://chtbx.livive.net/): clone a voice from a short reference clip and render web-optimized MP3 audio.

## Quick Start

```sh
# 1. One-time setup: create .venv (Python 3.14) and install chatterbox-tts
./install.sh

# 2. Synthesize a phrase in a cloned voice
.venv/bin/python gen.py \
  --ref refs/jarad.m4a \
  --text "Artificial Intelligence & Machine Learning" \
  --out out/voice.wav

# 3. Render phrases.txt to web audio (audio/v1/)
make web
```

Or run via Docker:

```sh
docker compose -f docker/compose.yaml run --rm chatterbox --help
```

## Documentation

- [Full Guide](docs/guide.md) — voice patterns, demo page, web audio format/levels, compressed spans, tuning knobs, and troubleshooting.
- [Default Config](config/default.toml) — audio encoding and synthesis defaults.

-----

[![Mapped by AI-Atlas](https://getaiatlas.com/api/badge/jpeckenpaugh/chtbx-livive-net)](https://getaiatlas.com/projects/jpeckenpaugh/chtbx-livive-net)
