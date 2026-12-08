# Chatterbox voice-clone experiment

Zero-shot voice cloning with [Chatterbox](https://github.com/resemble-ai/chatterbox):
clone a voice from a short reference clip and synthesize arbitrary text.

Target phrase for this experiment: **"Artificial Intelligence & Machine Learning"**.
Rendered for the portfolio audio at <https://chtbx.livive.net/audio/v1/>.

## Voice patterns

Three derived prints are included for experimentation; `refs/jarad.m4a` remains
the original. All prints are mono 24 kHz WAV (except Jarad's `.m4a` source), and
Chatterbox truncates conditioning audio, so anything past ~10 s does not help.

| Pattern | Print | Length | Character | Settings |
| :--- | :--- | ---: | :--- | :--- |
| **Jarad** | `refs/jarad.m4a` | 6.66 s | Original voice | defaults |
| **Einstein** | `refs/einstein/einstein-1943.wav` | 10 s | 1943 broadcast; narrowband, aged, deliberate | `--cfg-weight 0.5 --exaggeration 0.5 --temperature 0.6 --seed 42` |
| **Gemini 4 Carbon** | `refs/carbon_f.wav` | 3.74 s | Crisp, neutral female; brighter and a little faster | `--cfg-weight 0.4 --exaggeration 0.35 --temperature 0.6 --seed 0` |
| **GPT 6.2 Astra** | `refs/voices/astra/ref-long.wav` | 8.66 s | Warm, conversational female; measured | `--cfg-weight 0.4 --exaggeration 0.5 --temperature 0.7 --seed 0` |

The Astra print is bootstrapped: `refs/gpt-female.wav` is only 2.35 s, so a
neutral 8.66 s passage was rendered from it and promoted to the print. Its
profile and settings live in `refs/voices/astra/profile.json`; a genuine 6–10 s
source is preferable if you have one.

To fetch longer female references from the hosted services, put keys in
`.env.local` (see `.env.example`) and run:

```sh
.venv/bin/python fetch_tts_refs.py --provider both
```

It writes OpenAI and Gemini candidates under `refs/voices/{openai,gemini}/`,
already trimmed to 10 s, mono 24 kHz. The Einstein print is derived from the
1943 United Jewish Appeal address on Wikimedia Commons (CC BY-SA 3.0); attribute
it and share alike if you redistribute it. Carbon and Astra are generated
personas, not actual Google or OpenAI voices — label outputs as synthetic and do
not imply endorsement.

### Demo page

The root page at <https://chtbx.livive.net/> plays one clip per voice. Rebuild it
with:

```sh
.venv/bin/python render_voice_demos.py --force
```

That writes `audio/voices/v1/{jarad,einstein,carbon,astra}.mp3` and leaves the
intermediate WAVs in `out/voice-demos/`. The page itself is `index.html` at the
repo root; GitHub Pages serves it directly.

## Repeatable workflow

```sh
# 1. One-time setup: create .venv (Python 3.14) and install chatterbox-tts
./install.sh

# 2. Record ~10s of your voice -> ref.wav
./record_ref.sh ref.wav

#    Or convert an existing recording (QuickTime, Voice Memos, iPhone):
./prep_ref.sh ~/Desktop/my-voice.m4a ref.wav

# 3. Synthesize the phrase in your cloned voice
.venv/bin/python gen.py \
  --ref ref.wav \
  --text "Artificial Intelligence & Machine Learning" \
  --out out/voice.wav

# 4. Listen
afplay out/voice.wav
```

Or via `make`: `make setup && make record && make say && make preview`.

## Web audio for chtbx.livive.net

Render a whole set of phrases (category titles, taglines) as web-optimized audio
and ship them from this repo (CNAME `chtbx.livive.net`, remote
`jpeckenpaugh/chtbx-livive-net`):

```sh
make web                     # renders phrases.txt -> audio/v1
# or explicitly:
.venv/bin/python render_phrases.py --ref refs/jarad.m4a --out-dir audio/v1
```

The model loads once for the whole batch. Existing clips are skipped unless you
pass `--force`. Edited `phrases.txt`? Just re-run.

### Why `audio/v1/` and not `build/`, `dist/`, or `cdn/`

GitHub Pages serves the repo root as-is; there is no build step, so `build/` and
`dist/` (which conventionally mean generated, gitignored output) would be
misleading, and `cdn/` would imply a separate origin. `audio/` matches the
repo's root-level topic folders. The `v1/` segment versions the set so a
re-render can be published atomically under a new path while the old one stays
cached — bump it when the phrase set changes materially.

### Format recommendation: MP3, mono, 24 kHz, 64 kbps

| Option | Verdict |
| :--- | :--- |
| **MP3 (chosen)** | Universally decodable; GitHub Pages serves `.mp3` as `audio/mpeg`. |
| AAC / `.m4a` | Good for Apple, but Firefox-on-Linux may lack an AAC decoder, and Pages may not map the MIME type. |
| Opus in `.webm`/`.opus` | Best quality-per-byte (~half the size), but Safari/Opus container support is uneven and Pages likely serves `.opus` as `application/octet-stream`, which can break `<audio>`. |

The portfolio clips are 1–3 seconds, so size is a non-issue (~224 KB for all
13). Prefer the format with zero playback risk. Keep MP3 mono at the source's
24 kHz — no resampling, no stereo, and CBR is fine at these sizes.

`<audio>` MIME types matter: Pages serves known extensions (`video/webm`,
`image/webp`) with correct `Content-Type`, but unknown ones fall back to
`application/octet-stream`, which some browsers refuse to play.

### Levels

Clips are normalized to a common **speech level** (active RMS, default
`-25 dBFS`) with a `-1 dBFS` safety limiter. This is deliberately *not* EBU R128
`loudnorm`: these short clips have 18–24 dB crest factors, so `loudnorm` caps its
gain at the true-peak ceiling and each clip lands wherever its own dynamics put
it (measured −26…−20 LUFS when targeting −16 — a 6 dB spread). Speech-level
normalization brought the set to roughly a **1 dB spread** with no limiting
engaged.

### Naming and layout

Files are named by slugified phrase, e.g. `It's a live vive` →
`its-a-live-vive.mp3`, under `audio/v1/`.

To use a clip:

```html
<audio src="/audio/v1/its-a-live-vive.mp3" preload="none"></audio>
```

## Compressed spans of sentences

A *span* is one or more sentences rendered as one clip. `render_phrases.py`
loads the model once for the whole batch, normalizes every span to the common
speech level, and encodes it to web-safe MP3 (mono, 24 kHz, 64 kbps). Put one
span per line in a manifest; blank lines and `#` comments are ignored:

```text
# spans/astra.txt
Your observation that one report forwarded twice still gives us one witness suggests a trial for the two of you.
```

Render one voice (the included manifests are `spans/einstein.txt`,
`spans/carbon.txt`, and `spans/astra.txt`):

```sh
.venv/bin/python render_phrases.py \
  --ref refs/voices/astra/ref-long.wav \
  --phrases spans/astra.txt \
  --out-dir audio/astra/v1 \
  --format mp3 --bitrate 64k \
  --cfg-weight 0.4 --exaggeration 0.5 --temperature 0.7 --seed 0
```

Same command for the other prints, with their own ref and knobs:

```sh
# Einstein
.venv/bin/python render_phrases.py \
  --ref refs/einstein/einstein-1943.wav \
  --phrases spans/einstein.txt \
  --out-dir audio/einstein/v1 \
  --format mp3 --bitrate 64k \
  --cfg-weight 0.5 --exaggeration 0.5 --temperature 0.6 --seed 42

# Gemini 4 Carbon
.venv/bin/python render_phrases.py \
  --ref refs/carbon_f.wav \
  --phrases spans/carbon.txt \
  --out-dir audio/carbon/v1 \
  --format mp3 --bitrate 64k \
  --cfg-weight 0.4 --exaggeration 0.35 --temperature 0.6 --seed 0
```

Existing clips are skipped unless you pass `--force`. Output filenames are
slugified from the full span, so long spans produce long filenames; keep one
span per line and use a separate manifest per voice.

For a one-off span that only needs a WAV, use `gen.py` and compress with ffmpeg:

```sh
.venv/bin/python gen.py --ref refs/voices/astra/ref-long.wav \
  --text "$(grep -vE '^(#|$)' spans/astra.txt)" \
  --out out/astra-span.wav

ffmpeg -y -loglevel error -i out/astra-span.wav \
  -ac 1 -ar 24000 -c:a libmp3lame -b:a 64k out/astra-span.mp3
```

## Reference clip guidelines

Included prints: `refs/einstein/einstein-1943.wav` (10 s),
`refs/carbon_f.wav` (3.74 s), and `refs/voices/astra/ref-long.wav` (8.66 s).
Astra's print is bootstrapped from a 2.35 s source; a genuine longer sample is
better.

- **~10 seconds** of clean, single-speaker speech. Longer is not better; Chatterbox
  truncates the conditioning audio (`ENC_COND_LEN` / `DEC_COND_LEN`).
- **At least ~3 seconds.** Short prints still work but drift more on long
  passages; the Carbon print is 3.74 s and the original Astra source is 2.35 s.
- Mono, 24 kHz WAV is ideal. Any sample rate works (it is resampled internally).
- No music, background noise, or other speakers.
- Match the language of the reference to the text to avoid accent transfer.

## Tuning knobs

Passed through `gen.py` and `render_phrases.py`:

| Flag                 | Default | Effect                                                    |
| :------------------- | :------ | :-------------------------------------------------------- |
| `--exaggeration`     | `0.5`   | Expressiveness. Higher = more dramatic, slightly faster.  |
| `--cfg-weight`       | `0.5`   | Pacing/guidance. Lower (`~0.3`) for slower, deliberate speech. Use `0` to drop the reference accent. |
| `--temperature`      | `0.8`   | Sampling randomness. Lower = more stable.                 |
| `--seed`             | none    | Fix for reproducible output.                              |
| `--device`           | auto    | `cuda` → `mps` → `cpu`. This Mac uses `mps`.              |

## Reproducibility

- Pin the package version in `requirements.txt` (`chatterbox-tts==0.1.7`).
- Fix `--seed` so a given (reference, text, knob) tuple yields the same audio.
- Every output carries Resemble's PerTh watermark — expected, not a bug.
- `gen.py` normalizes non-WAV references to 24 kHz mono WAV via ffmpeg, so
  `.m4a`/`.mp3` behave identically to `.wav` and skip librosa's deprecated
  `audioread` fallback.
- `refs/voices/astra/profile.json` records the Astra print, its bootstrap
  source, and the settings used to render its samples.
- `gen.py` applies a −1 dBFS peak ceiling before writing, so one-off WAVs do not
  clip when Chatterbox overshoots full scale.

## Reading the debug output

`gen.py` silences the known-benign chatter from third-party libraries, so a
clean run only shows real information:

| Suppressed message | Why it appears | Handled by |
| :--- | :--- | :--- |
| `pkg_resources is deprecated` | `perth` imports `pkg_resources`; that is why `setuptools<81` is pinned | `warnings` filter |
| ``LoRACompatibleLinear` is deprecated` | `diffusers==0.29.0` constructs the class | `warnings` filter |
| ``torch.backends.cuda.sdp_kernel()` is deprecated` | Chatterbox internals; a no-op on MPS | `warnings` filter |
| ``sdpa` attention does not support `output_attentions=True`` | `transformers` `logger.warning_once` | logging filter |

Note: **installing `peft` does not silence** the `LoRACompatibleLinear` warning.
That warning is emitted inside `LoRACompatibleLinear.__init__` on every
construction — not an "is peft installed?" check — so only a diffusers upgrade
would remove it. `peft` is therefore not a dependency here.

Remaining output worth acting on:

| Message | Meaning / fix |
| :--- | :--- |
| `You are sending unauthenticated requests to the HF Hub` | Set `HF_TOKEN` (e.g. `export HF_TOKEN=hf_...`) for faster, rate-limit-free model downloads. Only matters on first run; the weights are cached afterwards |
| `loaded PerthNet (Implicit) at step 250,000` | Info — watermarker ready |
| `Sampling: N%` | Progress bar (generation stops early at end-of-utterance) |
| `PySoundFile failed. Trying audioread instead` | Should no longer occur: `gen.py` converts non-WAV references to 24 kHz mono WAV first. If you see it, `ffmpeg` was not on `PATH`, or you called `prepare_conditionals` directly |
| `wrote ... (0.5s @ 24000 Hz)` for a long sentence | Early EOS / truncation. Retry with a different `--seed`, raise `--cfg-weight`, or record a cleaner reference |

## Layout

```
install.sh        # create .venv + install deps
record_ref.sh     # record a reference clip
prep_ref.sh       # convert an existing recording to ref.wav
check_level.py    # (used by the two above) duration/level verdict
gen.py            # clone + synthesize one phrase
render_phrases.py # batch render a span manifest -> web audio
render_voice_demos.py  # render the four voice demos -> audio/voices/v1
phrases.txt       # phrase manifest (category titles, taglines)
fetch_tts_refs.py # fetch longer female refs from OpenAI/Gemini TTS
Makefile          # setup / record / prep / say / web / preview / clean
requirements.txt  # pinned chatterbox-tts
index.html        # four-voice demo page at chtbx.livive.net
refs/              # voice prints (Jarad, Einstein, Carbon, Astra)
refs/voices/astra/ # Astra print + profile.json
spans/             # example span manifests (one span per line)
audio/v1/         # shipped web audio (committed)
audio/voices/v1/  # four demo MP3s (committed)
out/              # generated audio + intermediate WAVs (gitignored)
```
