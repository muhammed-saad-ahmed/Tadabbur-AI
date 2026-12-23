from __future__ import annotations
import base64, io
from typing import Any
from PIL import Image, UnidentifiedImageError
from pypdf import PdfReader
import fitz

MAX_FILE_MB = 20
MAX_FILES_PER_MESSAGE = 10
MAX_IMAGES_PER_API_REQUEST = 3
MAX_PDF_PAGES = 12
MAX_PDF_TEXT_CHARS = 12000


def _data_url(data: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def process_upload(uploaded: Any) -> tuple[list[dict[str, str]], str]:
    raw = uploaded.getvalue()
    name = str(uploaded.name)
    if len(raw) > MAX_FILE_MB * 1024 * 1024: raise ValueError(f"File exceeds the {MAX_FILE_MB} MB limit.")
    lower = name.lower()
    if lower.endswith((".jpg", ".jpeg", ".png", ".webp")):
        try:
            with Image.open(io.BytesIO(raw)) as source:
                source.verify()
            with Image.open(io.BytesIO(raw)) as source:
                image = source.convert("RGB")
                image.thumbnail((2200, 2200))
                buf = io.BytesIO()
                image.save(buf, "JPEG", quality=86, optimize=True)
            return ([{"name": name, "url": _data_url(buf.getvalue(), "image/jpeg")}], "")
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("The image could not be decoded. Please upload a valid JPG, PNG or WEBP file.") from exc
    if lower.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(raw), strict=False)
            if reader.is_encrypted: raise ValueError("Password-protected PDFs are not supported.")
            text_parts = []
            for page in reader.pages[:MAX_PDF_PAGES]:
                try: text_parts.append(page.extract_text() or "")
                except Exception: text_parts.append("")
            extracted = "\n\n".join(text_parts).strip()[:MAX_PDF_TEXT_CHARS]
            images = []
            with fitz.open(stream=raw, filetype="pdf") as doc:
                for i in range(min(len(doc), MAX_PDF_PAGES)):
                    pix = doc.load_page(i).get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False)
                    images.append({"name": f"{name} — page {i + 1}", "url": _data_url(pix.tobytes("png"), "image/png")})
            if not extracted and not images: raise ValueError("No readable pages were found in this PDF.")
            return images, extracted
        except Exception as exc:
            if isinstance(exc, ValueError): raise
            raise ValueError("The PDF could not be processed. Try exporting it again or uploading page images.") from exc
    raise ValueError("Unsupported file type. Use JPG, JPEG, PNG, WEBP or PDF.")
