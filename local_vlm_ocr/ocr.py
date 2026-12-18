"""Core image encoding, PDF page rendering, and local OpenAI-compatible VLM client."""

from __future__ import annotations

import base64
import json
import mimetypes
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_PROMPTS: dict[str, str] = {
    "markdown": (
        "Transcribe every visible heading, paragraph, table, and code block in this image into clean, "
        "accurate GitHub-flavored Markdown. Preserve structure and numbers verbatim. Output only Markdown."
    ),
    "json": (
        "Extract the structured contents of this document or screenshot as valid JSON with keys: "
        "\"title\", \"sections\" (list of {\"heading\", \"content\"}), and \"tables\" (if any). Output only JSON."
    ),
}


def encode_image_data_url(image_path: Path) -> str:
    """Read an image file and return a base64 data URI."""
    mime, _ = mimetypes.guess_type(str(image_path))
    if not mime or not mime.startswith("image/"):
        mime = "image/png"
    raw = image_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def pdf_to_images(pdf_path: Path, out_dir: Path, dpi: int = 180) -> list[Path]:
    """Render PDF pages to PNGs using pdftoppm if installed."""
    if shutil.which("pdftoppm") is None:
        raise RuntimeError(
            "PDF input requires 'pdftoppm' (poppler). Install with 'brew install poppler' or pass PNG/JPG images directly."
        )
    prefix = out_dir / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), str(pdf_path), str(prefix)],
        check=True,
        capture_output=True,
    )
    pages = sorted(out_dir.glob(f"{pdf_path.stem}-*.png"))
    if not pages:
        raise RuntimeError(f"No pages rendered from {pdf_path}")
    return pages


def query_vlm(
    image_path: Path,
    *,
    endpoint: str = "http://localhost:1234/v1",
    model: str = "qwen3-vl-4b",
    fmt: str = "markdown",
    prompt: str | None = None,
    api_key: str = "lm-studio",
    timeout: int = 120,
    mock: bool = False,
) -> str:
    """Send an image to a local OpenAI-compatible VLM endpoint and return extracted text."""
    if mock:
        if fmt == "json":
            return json.dumps(
                {
                    "title": image_path.name,
                    "sections": [{"heading": "Mock OCR", "content": f"Extracted from {image_path.name}"}],
                    "tables": [],
                },
                indent=2,
            )
        return f"# {image_path.name}\n\nMock OCR transcription from `{image_path.name}`."

    user_prompt = prompt or DEFAULT_PROMPTS[fmt]
    data_url = encode_image_data_url(image_path)
    payload: dict[str, Any] = {
        "model": model,
        "temperature": 0.0,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
    }
    url = endpoint.rstrip("/") + "/chat/completions"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str(data["choices"][0]["message"]["content"]).strip()


def process_input(
    input_path: Path,
    *,
    endpoint: str = "http://localhost:1234/v1",
    model: str = "qwen3-vl-4b",
    fmt: str = "markdown",
    prompt: str | None = None,
    mock: bool = False,
) -> str:
    """Process an image or PDF file into Markdown or JSON."""
    if input_path.suffix.lower() == ".pdf":
        with tempfile.TemporaryDirectory() as tmp:
            pages = pdf_to_images(input_path, Path(tmp))
            outputs = [
                query_vlm(page, endpoint=endpoint, model=model, fmt=fmt, prompt=prompt, mock=mock)
                for page in pages
            ]
            if fmt == "json":
                return json.dumps({"file": input_path.name, "pages": outputs}, indent=2)
            return "\n\n---\n\n".join(outputs)

    return query_vlm(input_path, endpoint=endpoint, model=model, fmt=fmt, prompt=prompt, mock=mock)
