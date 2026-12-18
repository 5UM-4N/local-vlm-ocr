"""Unit tests for local-vlm-ocr."""

from __future__ import annotations

import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from local_vlm_ocr.cli import main
from local_vlm_ocr.ocr import encode_image_data_url, query_vlm


class TestLocalVlmOcr(unittest.TestCase):
    def test_encode_image_data_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "shot.png"
            img.write_bytes(b"\x89PNG\r\n\x1a\nfakepng")
            uri = encode_image_data_url(img)
            self.assertTrue(uri.startswith("data:image/png;base64,"))

    def test_cli_mock_markdown_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = tmp_path / "invoice.png"
            img.write_bytes(b"fake")
            out_md = tmp_path / "out.md"
            out_json = tmp_path / "out.json"

            self.assertEqual(main([str(img), "--mock", "--out", str(out_md)]), 0)
            self.assertIn("Mock OCR transcription", out_md.read_text(encoding="utf-8"))

            self.assertEqual(main([str(img), "--mock", "--format", "json", "--out", str(out_json)]), 0)
            parsed = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(parsed["title"], "invoice.png")

    def test_query_vlm_posts_openai_vision_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "doc.jpg"
            img.write_bytes(b"jpegdata")
            fake_resp = BytesIO(json.dumps({"choices": [{"message": {"content": "# Extracted"}}]}).encode("utf-8"))
            fake_resp.__enter__ = lambda s: s
            fake_resp.__exit__ = lambda s, *a: None

            with patch("urllib.request.urlopen", return_value=fake_resp) as mock_open:
                out = query_vlm(img, endpoint="http://localhost:1234/v1", model="qwen3-vl-4b")
            self.assertEqual(out, "# Extracted")
            req = mock_open.call_args[0][0]
            body = json.loads(req.data.decode("utf-8"))
            self.assertEqual(body["model"], "qwen3-vl-4b")
            self.assertEqual(body["messages"][0]["content"][1]["type"], "image_url")


if __name__ == "__main__":
    unittest.main()
