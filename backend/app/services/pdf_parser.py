import hashlib
import io
import re
from typing import Any

from pypdf import PdfReader

_FIG_RE = re.compile(r"\b((?:Figure|Fig\.)\s*\d+)\s*[:.\-]?\s*([^\n]{0,160})", re.IGNORECASE)
_EQ_RE = re.compile(r"(\(\d+\))")
# Match common notation definitions such as "where d_k is the dimension" or "let Q be ..."
_SYM_DEF_RE = re.compile(
    r"\b(?:where|let)\s+([A-Za-z](?:_[A-Za-z0-9]+|\^[A-Za-z0-9]+)?)\s+(?:is|denotes|represents|be)\s+([^.,;\n]{3,80})",
    re.IGNORECASE,
)


def parse_pdf_bytes(pdf_bytes: bytes, filename: str = "paper.pdf", max_pages: int = 150) -> dict[str, Any]:
    """Extract metadata, per-page text, candidate symbols, figure captions, and equation labels."""
    if not pdf_bytes or not pdf_bytes.startswith(b"%PDF"):
        raise ValueError("Invalid PDF bytes: missing %PDF header.")

    sha256 = hashlib.sha256(pdf_bytes).hexdigest()
    reader = PdfReader(io.BytesIO(pdf_bytes))
    total_pages = len(reader.pages)
    if total_pages > max_pages:
        raise ValueError(f"PDF exceeds max allowed pages ({max_pages}). Got {total_pages}.")

    meta_title = ""
    if reader.metadata and reader.metadata.title:
        meta_title = str(reader.metadata.title).strip()

    pages: list[dict[str, Any]] = []
    symbols: list[dict[str, Any]] = []
    seen_symbols: set[str] = set()
    diagrams: list[dict[str, Any]] = []
    equation_labels: list[dict[str, Any]] = []

    for idx, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        pages.append(
            {
                "page": idx,
                "char_count": len(text),
                "text_preview": text[:600],
            }
        )

        for match in _FIG_RE.finditer(text):
            label = match.group(1).strip()
            caption = match.group(2).strip()
            diagrams.append(
                {
                    "page": idx,
                    "figure_label": label,
                    "caption_text": caption,
                }
            )

        for match in _SYM_DEF_RE.finditer(text):
            sym = match.group(1).strip()
            meaning = match.group(2).strip()
            key = sym.lower()
            if key not in seen_symbols:
                seen_symbols.add(key)
                symbols.append(
                    {
                        "latex_symbol": sym,
                        "meaning": meaning,
                        "defined_page": idx,
                    }
                )

        # Detect inline equation tags like (1), (2) when line contains '='
        for line in text.splitlines():
            if "=" in line:
                eq_match = _EQ_RE.search(line)
                if eq_match:
                    equation_labels.append(
                        {
                            "page": idx,
                            "equation_label": eq_match.group(1),
                            "snippet": line.strip()[:160],
                        }
                    )

    first_line = ""
    if pages and pages[0]["text_preview"]:
        first_line = pages[0]["text_preview"].splitlines()[0].strip()[:120]

    return {
        "filename": filename,
        "title": meta_title or first_line or filename,
        "sha256": sha256,
        "page_count": total_pages,
        "pages": pages,
        "symbols": symbols,
        "diagrams": diagrams,
        "equations": equation_labels,
    }
