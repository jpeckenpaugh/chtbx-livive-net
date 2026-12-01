#!/usr/bin/env python3
"""Render the four voice-pattern demos to audio/voices/v1/<slug>.mp3.

Loads Chatterbox once, generates the same sentence in each voice, normalizes to
the common speech level, and encodes web-safe MP3. Intermediate WAVs are kept in
out/voice-demos/ (gitignored).
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import soundfile as sf
import torch

from chatterbox.tts import ChatterboxTTS
from gen import normalize_ref, pick_device
from render_phrases import encode

DEFAULT_TEXT = (
    "Hello. This is a voice demo from the Chatterbox pipeline. "
    "The words are generated locally, but each voice comes from a short "
    "reference recording."
)

VOICES = [
    {
        "slug": "jarad",
        "name": "Jarad",
        "ref": "refs/jarad.m4a",
        "cfg_weight": 0.3,
        "exaggeration": 0.5,
        "temperature": 0.6,
        "seed": 42,
    },
    {
        "slug": "einstein",
        "name": "Einstein",
        "ref": "refs/einstein/einstein-1943.wav",
        "cfg_weight": 0.5,
        "exaggeration": 0.5,
        "temperature": 0.6,
        "seed": 42,
    },
    {
        "slug": "carbon",
        "name": "Gemini 4 Carbon",
        "ref": "refs/carbon_f.wav",
        "cfg_weight": 0.4,
        "exaggeration": 0.35,
        "temperature": 0.6,
        "seed": 0,
    },
    {
        "slug": "astra",
        "name": "GPT 6.2 Astra",
        "ref": "refs/voices/astra/ref-long.wav",
        "cfg_weight": 0.4,
        "exaggeration": 0.5,
        "temperature": 0.7,
        "seed": 0,
    },
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--text", default=DEFAULT_TEXT)
    parser.add_argument("--out-dir", default="audio/voices/v1")
    parser.add_argument("--wav-dir", default="out/voice-demos")
    parser.add_argument(
        "--format", default="mp3", choices=["mp3", "m4a", "opus", "wav"]
    )
    parser.add_argument("--bitrate", default="64k")
    parser.add_argument("--level", type=float, default=-25.0)
    parser.add_argument("--device", default=None)
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--voices",
        default="jarad,einstein,carbon,astra",
        help="comma-separated slugs to render",
    )
    args = parser.parse_args()

    wanted = {s.strip() for s in args.voices.split(",") if s.strip()}
    selected = [v for v in VOICES if v["slug"] in wanted]
    if not selected:
        sys.exit(f"no matching voices in {args.voices}")

    out_dir = pathlib.Path(args.out_dir)
    wav_dir = pathlib.Path(args.wav_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav_dir.mkdir(parents=True, exist_ok=True)

    device = args.device or pick_device()
    print(f"device={device}  voices={', '.join(v['slug'] for v in selected)}")
    model = ChatterboxTTS.from_pretrained(device=device)

    for voice in selected:
        out_path = out_dir / f"{voice['slug']}.{args.format}"
        if out_path.exists() and not args.force:
            print(f"skip   {out_path} (exists; --force to redo)")
            continue

        ref = normalize_ref(pathlib.Path(voice["ref"]))
        torch.manual_seed(voice["seed"])
        wav = model.generate(
            args.text,
            audio_prompt_path=str(ref),
            exaggeration=voice["exaggeration"],
            cfg_weight=voice["cfg_weight"],
            temperature=voice["temperature"],
        )
        peak = float(wav.abs().max())
        if peak > 0.99:
            wav = wav * (0.891 / peak)

        wav_path = wav_dir / f"{voice['slug']}.wav"
        sf.write(str(wav_path), wav.squeeze(0).numpy(), model.sr)
        encode(
            wav_path,
            out_path,
            args.format,
            args.bitrate,
            args.level if args.level else None,
        )
        duration = wav.shape[-1] / model.sr
        size = out_path.stat().st_size
        print(
            f"wrote  {out_path}  {duration:.2f}s  {size / 1024:.1f} KB  "
            f"({voice['name']})"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
