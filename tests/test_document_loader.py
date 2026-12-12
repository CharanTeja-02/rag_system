from docx import Document
import pymupdf

from backend.app.services.document_loader import extract_document


def test_pdf_extraction_keeps_page_numbers(tmp_path):
    path = tmp_path / "sample.pdf"
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Source text on page one")
    pdf.save(path)
    pdf.close()
    result = extract_document(path, ".pdf")
    assert result[0]["page"] == 1
    assert "Source text" in result[0]["text"]


def test_docx_extraction_reads_paragraphs(tmp_path):
    path = tmp_path / "sample.docx"
    document = Document()
    document.add_paragraph("A useful paragraph.")
    document.save(path)
    result = extract_document(path, ".docx")
    assert result == [{"text": "A useful paragraph.", "page": None}]
