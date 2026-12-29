from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uuid

# Folders
ROOT = Path(__file__).resolve().parent
UPLOAD = ROOT / "uploads"
OUTPUT = ROOT / "clips"

UPLOAD.mkdir(exist_ok=True)
OUTPUT.mkdir(exist_ok=True)

# Application
app = FastAPI(title="ClipForge")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/api/health")
def health():
    return {
        "ok": True,
        "app": "ClipForge"
    }

# Video upload
@app.post("/api/upload")
async def upload_video(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Choose a video file"
        )

    allowed = {".mp4", ".mov", ".mkv", ".webm"}
    suffix = Path(file.filename).suffix.lower()

    if suffix not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format"
        )

    video_id = str(uuid.uuid4())
    destination = UPLOAD / f"{video_id}{suffix}"

    try:
        with destination.open("wb") as buffer:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                buffer.write(chunk)

    except Exception:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Video upload failed"
        )

    finally:
        await file.close()

    return {
        "video_id": video_id,
        "filename": file.filename,
        "status": "uploaded"
    }
