"""Regression checks for PDF text fidelity and output boundaries."""
from pathlib import Path
import os

import pytest
from pypdf import PdfReader
from protection_advisor_docx_report import report_fonts_available
from salus_pdf import Paragraph, ParagraphStyle, render_story


@pytest.mark.skipif(not report_fonts_available(), reason="Controlled fonts required")
def test_unicode_and_receipt_limit(tmp_path):
    fonts = Path(os.environ.get("SALUS_REPORT_FONT_DIR",
        r"C:\Windows\Fonts" if os.name == "nt" else "/usr/share/fonts/truetype/msttcorefonts"))
    style = ParagraphStyle("body",fontName="SalusBody",fontSize=11,leading=14)
    target = tmp_path / "receipt.pdf"
    text = "Łódź • Ελληνικά — José (A) <tag> ™"
    render_story(target,[Paragraph(text,style)],fonts,receipt=True)
    assert text in PdfReader(target,strict=True).pages[0].extract_text()
    original = target.read_bytes()
    with pytest.raises(RuntimeError,match="exceeds one page"):
        render_story(target,[Paragraph("Example " * 3000,style)],fonts,receipt=True)
    assert target.read_bytes() == original
