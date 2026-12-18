# local-vlm-ocr

> **Offline, zero-dependency CLI wrapping local Vision Language Models (LM Studio / Ollama) to convert screenshots, documents, and PDFs into clean Markdown or JSON.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-0%20(Stdlib%20Only)-10B981)](#quickstart)
[![Privacy: 100% Local](https://img.shields.io/badge/Privacy-100%25%20Offline-8B5CF6)](#how-it-works)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B)](LICENSE)

No cloud uploads, no API bills, and no heavy SDK dependencies. Point `local-vlm-ocr` at any local OpenAI-compatible vision endpoint (**LM Studio** or **Ollama**) and extract structured **Markdown** or **JSON** straight from images or multi-page PDFs.

---

## How It Works

```mermaid
flowchart LR
  IN["Input (.png / .jpg / .webp / .pdf)"] -->|If PDF| PDF["pdftoppm (PNG Pages)"]
  IN -->|If Image| B64["Base64 Data URI"]
  PDF --> B64
  B64 -->|OpenAI Vision Payload| VLM["Local VLM (LM Studio :1234 / Ollama :11434)"]
  VLM -->|Structured Output| OUT["Markdown / JSON (stdout or --out)"]
```

---

## Features

- **Zero Python Dependencies:** Built strictly on Python 3.10+ standard library (`urllib.request`, `base64`, `json`, `argparse`).
- **LM Studio & Ollama Ready:** Defaults to LM Studio (`http://localhost:1234/v1`) with a one-flag `--ollama` switch (`http://localhost:11434/v1`).
- **Markdown & JSON Modes:** Preserves headings, tables, and code blocks in Markdown, or extracts structured `title`, `sections`, and `tables` in JSON.
- **Multi-Page PDF Support:** Automatically renders PDF pages via `pdftoppm` and joins or aggregates outputs cleanly.
- **Offline `--mock` Mode:** Test pipelines and CI scripts without a running model server.

---

## Quickstart

```bash
git clone https://github.com/5UM-4N/local-vlm-ocr.git
cd local-vlm-ocr
pip install -e .
```

### 1. With LM Studio (default `http://localhost:1234/v1`)

```bash
local-vlm-ocr screenshot.png --model qwen3-vl-4b --out notes.md
```

### 2. With Ollama (`http://localhost:11434/v1`)

```bash
local-vlm-ocr invoice.png --ollama --model llama3.2-vision --format json
```

### 3. Multi-Page PDF

Requires `pdftoppm` (`brew install poppler` on macOS, `apt install poppler-utils` on Ubuntu/Debian):

```bash
local-vlm-ocr paper.pdf --out paper.md
```

### 4. Offline Mock Mode

```bash
local-vlm-ocr screenshot.png --mock
```

---

## CLI Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `input` | *(required)* | Path to an image (`.png`, `.jpg`, `.webp`) or `.pdf` file |
| `--endpoint` | `http://localhost:1234/v1` | OpenAI-compatible VLM base URL |
| `--ollama` | `false` | Use Ollama's default endpoint (`http://localhost:11434/v1`) |
| `--model` | `qwen3-vl-4b` | Vision model ID loaded in LM Studio or Ollama |
| `--format` | `markdown` | Output format (`markdown` or `json`) |
| `--prompt` | `None` | Custom extraction prompt override |
| `--out` | `None` | Write output to a file instead of `stdout` |
| `--mock` | `false` | Run offline mock OCR without a live VLM server |

---

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```
