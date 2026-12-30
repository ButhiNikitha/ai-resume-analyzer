import re
from io import BytesIO
from zipfile import ZipFile

import pymupdf
from docx import Document
from flask import current_app
from werkzeug.utils import secure_filename


class DocumentError(ValueError):
    pass


def pdf_text(raw):
    if not raw.startswith(b"%PDF-"):
        raise DocumentError("The file is not a PDF.")
    with pymupdf.open(stream=raw, filetype="pdf") as doc:
        if doc.needs_pass:
            raise DocumentError("Remove PDF password protection first.")
        if doc.page_count > 30:
            raise DocumentError("Use a resume with at most 30 pages.")
        parts = []
        images = False
        for page in doc:
            images |= bool(page.get_images())
            parts.append(page.get_text("text", sort=True))
        text = "\n".join(parts)
        if images and not text.strip():
            raise DocumentError("Scanned PDF detected. OCR is unavailable. Export a text PDF.")
        return text


def docx_text(raw):
    with ZipFile(BytesIO(raw)) as archive:
        files = archive.infolist()
        if len(files) > 500 or sum(f.file_size for f in files) > 25 * 1024 ** 2:
            raise DocumentError("DOCX expands beyond the safety limit.")
        if "word/document.xml" not in archive.namelist() or any(
                f.flag_bits & 1 or f.filename.lower().endswith("vbaproject.bin") for f in files):
            raise DocumentError("Use an unencrypted, macro-free DOCX.")
        for item in files:
            if item.filename.endswith((".xml", ".rels")):
                content = archive.read(item)
                if b"<!DOCTYPE" in content.replace(b"\x00", b"").upper():
                    raise DocumentError("Unsupported XML declaration.")
    doc = Document(BytesIO(raw))
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        parts.extend(cell.text for row in table.rows for cell in row.cells)
    for section in doc.sections:
        parts.extend(p.text for p in section.header.paragraphs)
    return "\n".join(parts)


HEADINGS = {
    "education": "Education", "work experience": "Experience", "experience": "Experience",
    "professional experience": "Experience", "projects": "Projects", "personal projects": "Projects",
    "certifications": "Certifications", "skills": "Skills", "technical skills": "Skills",
    "summary": "Summary", "objective": "Objective", "languages": "Languages"
}


def information(text):
    result = {}
    patterns = {"Email": r"[\w.+-]+@[\w.-]+\.\w{2,}",
                "Phone": r"(?<!\d)\+?\d[\d ().-]{8,17}\d(?!\d)",
                "Name": r"(?im)^(?:full )?name[ \t]*:[ \t]*([^\n]+)"}
    for key, pattern in patterns.items():
        found = re.search(pattern, text)
        if found and (key != "Phone" or 10 <= len(re.sub(r"\D", "", found[0])) <= 15):
            result[key] = found[1] if key == "Name" else found[0]
    section = None
    sections = {}
    for line in text.splitlines():
        label, _, rest = line.partition(":")
        if label.lower() in HEADINGS:
            section = HEADINGS[label.lower()]
            line = rest.strip()
        if section and line:
            sections.setdefault(section, {})[line] = None
    result.update({name: "\n".join(values)[:2000] for name, values in sections.items()})
    return result


def parse(file):
    if not file or "." not in file.filename:
        raise DocumentError("Select a PDF or DOCX resume.")
    ext = file.filename.rsplit(".", 1)[1].lower()
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        raise DocumentError("Unsupported format. Use PDF or DOCX.")
    limit = current_app.config["FILE_LIMIT"]
    raw = file.stream.read(limit + 1)
    if not raw or len(raw) > limit:
        raise DocumentError("Select a nonempty file up to 5 MB.")
    try:
        text = pdf_text(raw) if ext == "pdf" else docx_text(raw)
    except DocumentError:
        raise
    except Exception as exc:
        raise DocumentError("Cannot read document. Check for damage or encryption.") from exc
    text = "\n".join(" ".join(line.split()) for line in text.splitlines() if line.strip())
    if not text:
        raise DocumentError("No readable text. OCR is unavailable for image-only documents.")
    if len(text) > 60000:
        raise DocumentError("Resume exceeds 60,000 characters.")
    name = secure_filename(file.filename.rsplit(".", 1)[0])[:150] or "resume"
    return {"filename": name + "." + ext, "text": text, "info": information(text)}
