import os
import uuid
import base64

from PyPDF2 import PdfReader

from app.config import settings


def extract_pdf_text(file_path: str, max_pages: int = 20) -> str:
    reader = PdfReader(file_path)
    texts = []
    for page in reader.pages[:max_pages]:
        t = page.extract_text()
        if t:
            texts.append(t)
    return "\n".join(texts)


def extract_excel_text(file_path: str) -> str:
    import openpyxl
    wb = openpyxl.load_workbook(file_path, data_only=True)
    texts = []
    for sheet_name in wb.sheetnames[:3]:
        ws = wb[sheet_name]
        texts.append(f"[Sheet: {sheet_name}]")
        for row in ws.iter_rows(values_only=True):
            texts.append("\t".join(str(c) if c is not None else "" for c in row))
    return "\n".join(texts)


def extract_docx_text(file_path: str) -> str:
    import docx
    doc = docx.Document(file_path)
    texts = []
    for para in doc.paragraphs:
        if para.text.strip():
            texts.append(para.text)
    # 也读取表格
    for table in doc.tables:
        for row in table.rows:
            row_text = "\t".join(cell.text for cell in row.cells)
            if row_text.strip():
                texts.append(row_text)
    return "\n".join(texts)


def encode_image_base64(file_path: str) -> str:
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_preview(filepath: str, mime: str) -> str | None:
    if mime == "application/pdf":
        return extract_pdf_text(filepath)
    if mime in ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "application/vnd.ms-excel"):
        return extract_excel_text(filepath)
    if mime == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        return extract_docx_text(filepath)
    if mime and (mime.startswith("text/") or mime in ("application/json",)):
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return None
    return None


def save_upload(content: bytes, filename: str) -> tuple[str, str]:
    ext = os.path.splitext(filename)[1] or ".bin"
    name = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.upload_dir, name)
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(path, "wb") as f:
        f.write(content)
    return path, name
