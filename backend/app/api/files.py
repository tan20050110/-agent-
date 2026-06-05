from fastapi import APIRouter, UploadFile, File

from app.services.file import save_upload, get_preview

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    file_path, stored_name = save_upload(content, file.filename)

    preview = get_preview(file_path, file.content_type)

    # 上传后自动建立 RAG 索引
    if preview:
        try:
            from app.services.rag import index_text
            chunks = index_text(file_path, preview)
        except Exception:
            chunks = 0
    else:
        chunks = 0

    return {
        "code": 0,
        "message": "success",
        "data": {
            "filename": file.filename,
            "stored_name": stored_name,
            "file_path": file_path,
            "mime_type": file.content_type,
            "size": len(content),
            "content_preview": preview,
            "indexed_chunks": chunks,
        },
    }
