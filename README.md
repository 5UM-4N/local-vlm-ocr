# local-vlm-ocr

Offline, zero-dependency CLI wrapping local Vision Language Models (**LM Studio** / **Ollama**) to convert screenshots, documents, and PDFs into clean **Markdown** or **JSON** with zero cloud uploads.

## Quickstart

```bash
pip install -e .
```

### With LM Studio (default `http://localhost:1234/v1`)
```bash
local-vlm-ocr screenshot.png --model qwen3-vl-4b --out notes.md
```

### With Ollama (`http://localhost:11434/v1`)
```bash
local-vlm-ocr invoice.png --ollama --model llama3.2-vision --format json
```

### PDF Support
Requires `pdftoppm` (`brew install poppler` on macOS):
```bash
local-vlm-ocr paper.pdf --out paper.md
```

### Offline Mock Mode
```bash
local-vlm-ocr screenshot.png --mock
```
