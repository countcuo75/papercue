import base64
import sys
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402
from app.services.pdf_parser import parse_pdf_bytes  # noqa: E402


def _build_minimal_pdf(text_lines: list[str]) -> bytes:
    """Create a minimal valid single-page PDF containing plain ASCII text lines."""
    escaped = []
    y = 740
    for line in text_lines:
        safe = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        escaped.append(f"BT /F1 12 Tf 72 {y} Td ({safe}) Tj ET")
        y -= 18
    stream_data = "\n".join(escaped).encode("latin-1")

    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n",
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        f"5 0 obj << /Length {len(stream_data)} >> stream\n".encode("ascii")
        + stream_data
        + b"\nendstream endobj\n",
    ]
    header = b"%PDF-1.4\n"
    buf = bytearray(header)
    offsets = [0]
    for obj in objs:
        offsets.append(len(buf))
        buf.extend(obj)
    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    buf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.extend(
        f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(buf)


class TestPdfParserT1(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)
        self.sample_pdf = _build_minimal_pdf(
            [
                "Attention Is All You Need",
                "where d_k is the key vector dimension.",
                "Attention(Q,K,V) = softmax(QK/sqrt(d_k))V (1)",
                "Figure 1: Scaled Dot-Product Attention overview.",
            ]
        )

    def test_parse_pdf_extracts_symbols_figures_and_equations(self) -> None:
        parsed = parse_pdf_bytes(self.sample_pdf, filename="attention.pdf")
        self.assertEqual(parsed["page_count"], 1)
        self.assertEqual(len(parsed["sha256"]), 64)
        self.assertIn("Attention Is All You Need", parsed["title"])
        self.assertEqual(parsed["symbols"][0]["latex_symbol"], "d_k")
        self.assertEqual(parsed["diagrams"][0]["figure_label"], "Figure 1")
        self.assertEqual(parsed["equations"][0]["equation_label"], "(1)")

    def test_parse_pdf_rejects_invalid_bytes(self) -> None:
        with self.assertRaises(ValueError):
            parse_pdf_bytes(b"not a pdf")

    def test_papers_parse_endpoint(self) -> None:
        b64 = base64.b64encode(self.sample_pdf).decode("ascii")
        r = self.client.post(
            "/api/v1/papers/parse",
            json={"request_id": "t1-1", "filename": "attention.pdf", "pdf_base64": b64},
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["page_count"], 1)
        self.assertGreaterEqual(len(data["symbols"]), 1)

        bad = self.client.post(
            "/api/v1/papers/parse",
            json={"request_id": "t1-2", "filename": "bad.pdf", "pdf_base64": "aGVsbG8="},
        )
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(bad.json()["detail"]["error_code"], "INVALID_PDF")


if __name__ == "__main__":
    unittest.main()
