#!/usr/bin/env python3
"""Fetch short female TTS reference clips from OpenAI and Gemini TTS.

Reads OPENAI_API_KEY and GEMINI_API_KEY from the environment (or --env-file).
Each clip is trimmed to --max-seconds, downmixed to mono, and resampled to
24 kHz so Chatterbox can use it directly as an --ref.

Examples:
    cp .env.example .env.local      # then fill in the keys
    .venv/bin/python fetch_tts_refs.py --provider both
    .venv/bin/python fetch_tts_refs.py --provider gemini \
        --gemini-voices Kore,Despina,Erinome,Sulafat
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
import requests
import soundfile as sf

DEFAULT_TEXT = (
    "Hello. I'm here to help you think, search, and create. "
    "Ask me anything, and I'll give you a clear, useful answer."
)

OPENAI_URL = "https://api.openai.com/v1/audio/speech"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def load_env(path: pathlib.Path) -> None:
    """Load KEY=VALUE pairs without overwriting existing environment values."""
    if not path.is_file():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def split_csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def fetch_openai(
    voice: str, text: str, model: str, instructions: str, out: pathlib.Path
) -> None:
    key = os.environ["OPENAI_API_KEY"]
    response = requests.post(
        OPENAI_URL,
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": model,
            "voice": voice,
            "input": text,
            "instructions": instructions,
            "response_format": "wav",
        },
        timeout=180,
    )
    if not response.ok:
        raise RuntimeError(
            f"OpenAI {response.status_code}: {response.text[:1500]}"
        )
    out.write_bytes(response.content)


def fetch_gemini(
    voice: str, text: str, model: str, style: str, out: pathlib.Path
) -> None:
    key = os.environ["GEMINI_API_KEY"]
    body = {
        "model": model,
        "input": [
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                        "annotations": [
                            {"type": "speech_metadata", "style": style}
                        ],
                    }
                ],
            }
        ],
        "response_format": {"type": "audio"},
        "generation_config": {
            "speech_config": [{"voice": voice}],
        },
    }
    response = requests.post(
        GEMINI_URL,
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        json=body,
        timeout=180,
    )
    if not response.ok:
        raise RuntimeError(
            f"Gemini {response.status_code}: {response.text[:1500]}"
        )
    data = response.json()
    # Unary responses put the WAV in the last audio content block.
    audios = [
        content
        for step in data.get("steps", [])
        if step.get("type") == "model_output"
        for content in step.get("content", [])
        if content.get("type") == "audio"
    ]
    if not audios and isinstance(data.get("output_audio"), dict):
        audios = [data["output_audio"]]
    if not audios or not audios[-1].get("data"):
        raise RuntimeError(
            f"Gemini returned no audio: {json.dumps(data)[:1500]}"
        )
    out.write_bytes(base64.b64decode(audios[-1]["data"]))


def normalize(src: pathlib.Path, dst: pathlib.Path, max_seconds: float) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-t",
            f"{max_seconds:.3f}",
            "-ac",
            "1",
            "-ar",
            "24000",
            str(dst),
        ],
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--provider", choices=["openai", "gemini", "both"], default="both")
    parser.add_argument("--openai-voices", default="coral,marin,nova,sage")
    parser.add_argument("--gemini-voices", default="Kore,Despina,Erinome,Sulafat")
    parser.add_argument("--text", default=DEFAULT_TEXT)
    parser.add_argument("--out-dir", default="refs/voices")
    parser.add_argument("--env-file", default=".env.local")
    parser.add_argument("--max-seconds", type=float, default=10.0)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--openai-model", default="gpt-4o-mini-tts")
    parser.add_argument("--gemini-model", default="gemini-3.8-flash-tts")
    parser.add_argument(
        "--openai-instructions",
        default=(
            "Speak in a warm, clear, conversational American female voice, "
            "natural pace, medium pitch."
        ),
    )
    parser.add_argument(
        "--gemini-style",
        default="warm, clear, conversational, natural pace",
    )
    args = parser.parse_args()

    load_env(pathlib.Path(args.env_file))

    missing = []
    if args.provider in ("openai", "both") and not os.environ.get("OPENAI_API_KEY"):
        missing.append("OPENAI_API_KEY")
    if args.provider in ("gemini", "both") and not os.environ.get("GEMINI_API_KEY"):
        missing.append("GEMINI_API_KEY")
    if missing:
        print(
            "missing " + ", ".join(missing) + f" (set them in {args.env_file} "
            "or export them); see .env.example",
            file=sys.stderr,
        )
        return 2

    root = pathlib.Path(args.out_dir)
    jobs: list[tuple[str, str]] = []
    if args.provider in ("openai", "both"):
        jobs += [("openai", voice) for voice in split_csv(args.openai_voices)]
    if args.provider in ("gemini", "both"):
        jobs += [("gemini", voice) for voice in split_csv(args.gemini_voices)]

    failures = 0
    written = 0
    for provider, voice in jobs:
        out_dir = root / provider
        out_dir.mkdir(parents=True, exist_ok=True)
        dst = out_dir / f"{voice.lower()}.wav"
        if dst.exists() and not args.force:
            print(f"skip   {dst} (exists; --force to redo)")
            continue
        try:
            with tempfile.TemporaryDirectory(prefix="tts_ref_") as tmp:
                raw = pathlib.Path(tmp) / "raw.wav"
                if provider == "openai":
                    fetch_openai(
                        voice,
                        args.text,
                        args.openai_model,
                        args.openai_instructions,
                        raw,
                    )
                else:
                    fetch_gemini(
                        voice,
                        args.text,
                        args.gemini_model,
                        args.gemini_style,
                        raw,
                    )
                normalize(raw, dst, args.max_seconds)
            audio, sr = sf.read(dst, dtype="float64")
            duration = len(audio) / sr
            peak = float(np.abs(audio).max())
            print(
                f"wrote  {dst}  {duration:.2f}s  peak {peak:.3f}  "
                f"({provider}/{voice})"
            )
            written += 1
        except Exception as exc:  # keep going; report the provider error
            failures += 1
            print(f"FAILED {provider}/{voice}: {exc}", file=sys.stderr)

    print(f"\n{written} written, {failures} failed -> {root}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
