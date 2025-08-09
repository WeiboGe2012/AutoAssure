from pathlib import Path
from fastapi import APIRouter, UploadFile, File
from ..core.config import settings

router = APIRouter()


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    dest: Path = settings.uploads_dir / file.filename
    content = await file.read()
    dest.write_bytes(content)
    return {"filename": file.filename, "bytes": len(content), "path": str(dest)}