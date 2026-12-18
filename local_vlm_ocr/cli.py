"""CLI entrypoint for local-vlm-ocr."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .ocr import process_input


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="local-vlm-ocr",
        description="Convert screenshots, documents, and PDFs into Markdown or JSON using a local VLM (LM Studio / Ollama).",
    )
    parser.add_argument("input", type=Path, help="Path to an image (.png/.jpg/.webp) or .pdf file")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1", help="OpenAI-compatible VLM base URL (default: http://localhost:1234/v1)")
    parser.add_argument("--ollama", action="store_true", help="Use Ollama default endpoint (http://localhost:11434/v1)")
    parser.add_argument("--model", default="qwen3-vl-4b", help="Vision model ID loaded in LM Studio or Ollama")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", dest="fmt", help="Output format (default: markdown)")
    parser.add_argument("--prompt", default=None, help="Optional custom extraction prompt")
    parser.add_argument("--out", type=Path, default=None, help="Write output to a file instead of stdout")
    parser.add_argument("--mock", action="store_true", help="Run offline mock OCR without a live VLM server")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.input.exists():
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        return 2

    endpoint = "http://localhost:11434/v1" if args.ollama else args.endpoint
    result = process_input(
        args.input,
        endpoint=endpoint,
        model=args.model,
        fmt=args.fmt,
        prompt=args.prompt,
        mock=args.mock,
    )

    if args.out is not None:
        args.out.write_text(result + "\n", encoding="utf-8")
        print(f"Wrote {args.fmt} output to {args.out}")
    else:
        print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
