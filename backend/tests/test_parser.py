from io import BytesIO

import pymupdf
import pytest
from docx import Document
from werkzeug.datastructures import FileStorage

from app.services.parser import parse, DocumentError


def sample():
    doc = Document()
    doc.add_paragraph("Name: Test Student\ntest@example.org\nEducation\nB.Tech\nExperience\nIntern")
    doc.add_table(rows=1, cols=1).cell(0, 0).text = "Projects\nPython Flask React.js"
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def pdf(text="", encrypted=False, image=False):
    with pymupdf.open() as doc:
        page = doc.new_page()
        if text:
            page.insert_text((30, 30), text)
        if image:
            pix = pymupdf.Pixmap(pymupdf.csRGB, (0, 0, 10, 10), 0)
            pix.clear_with(255)
            page.insert_image(page.rect, pixmap=pix)
        return doc.tobytes(**(dict(encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="example",
                                   owner_pw="example2") if encrypted else {}))


def read(raw, name="resume.pdf"):
    return parse(FileStorage(stream=BytesIO(raw), filename=name))


def test_extract(app):
    with app.app_context():
        info = read(sample(), "../../test.docx")
        assert info["filename"] == "test.docx"
        assert info["info"]["Projects"] == "Python Flask React.js"
        assert info["info"]["Education"] == "B.Tech"
        assert info["info"]["Name"] == "Test Student"
        assert info["info"]["Experience"] == "Intern"
        assert read(pdf("Python developer"))["text"] == "Python developer"


def test_invalid(app):
    with app.app_context():
        for data, name, reason in [
            (pdf(encrypted=True), "a.pdf", "password"), (pdf(image=True), "a.pdf", "OCR"),
            (pdf(), "a.pdf", "No readable"), (b"", "a.pdf", "nonempty"),
            (b"bad", "a.docx", "damage"), (sample(), "a.pdf", "not a PDF"),
            (b"%PDF-invalid", "a.pdf", "damage"), (b"x", "a.exe", "Unsupported"),
            (b"x" * 5242881, "a.docx", "5 MB")
        ]:
            with pytest.raises(DocumentError, match=reason):
                read(data, name)
