from __future__ import annotations

import os
import secrets
import shutil
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from pydantic import BaseModel, HttpUrl

from .media import MediaError, download_video, identify_platform, process_video_file, validate_public_host

app = FastAPI(
    title="Full Video Intelligence API",
    version="0.1.0",
    description="Authorized video retrieval, FFmpeg decoding, speech transcription, and sparse visual sampling.",
)

MAX_BYTES = int(os.getenv("FVI_MAX_UPLOAD_MB", "250")) * 1024 * 1024
API_KEY = os.getenv("FVI_API_KEY", "")


class AnalyzeURLRequest(BaseModel):
    video_url: HttpUrl
    confirm_rights: bool = False


def authorize(authorization: str | None) -> None:
    if API_KEY and not secrets.compare_digest((authorization or "").removeprefix("Bearer ").strip(), API_KEY):
        raise HTTPException(status_code=401, detail="Invalid API key.")


@app.get("/healthz")
def health():
    return {"status": "ok", "service": "full-video-intelligence-backend", "version": app.version}


@app.post("/v1/analyze/url")
def analyze_url(payload: AnalyzeURLRequest, authorization: Annotated[str | None, Header()] = None):
    authorize(authorization)
    if not payload.confirm_rights:
        raise HTTPException(status_code=400, detail="Confirm that you own the video or have permission to process it.")
    url = str(payload.video_url)
    try:
        platform = identify_platform(url)
        validate_public_host(url)
        with tempfile.TemporaryDirectory(prefix="fvi-") as temp:
            workdir = Path(temp)
            source = download_video(url, workdir)
            result = process_video_file(source, workdir)
            return {
                "status": "completed",
                "platform": platform,
                "source_url": url,
                "media_access": "downloaded",
                "analysis_mode": "transcript_plus_sparse_visual_sampling",
                "coverage": {
                    "audio": "transcribed",
                    "visual": "sampled_every_15_seconds",
                    "continuous_visual_inspection": False,
                },
                **result,
            }
    except MediaError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        # Keep internals out of public responses; full details stay in server logs.
        print("video processing error:", type(exc).__name__, str(exc)[:500])
        raise HTTPException(status_code=502, detail="Video processing failed. Check server logs and try an authorized upload.") from exc


@app.post("/v1/analyze/upload")
async def analyze_upload(
    file: UploadFile = File(...),
    confirm_rights: bool = Form(False),
    authorization: Annotated[str | None, Header()] = None,
):
    authorize(authorization)
    if not confirm_rights:
        raise HTTPException(status_code=400, detail="Confirm that you own the video or have permission to process it.")
    allowed = {"video/mp4", "video/quicktime", "video/webm", "video/x-matroska", "video/x-msvideo"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=415, detail="Unsupported video type. Use MP4, MOV, WebM, MKV, or AVI.")
    with tempfile.TemporaryDirectory(prefix="fvi-upload-") as temp:
        path = Path(temp) / (Path(file.filename or "upload.mp4").name)
        size = 0
        with path.open("wb") as target:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(status_code=413, detail=f"File exceeds {MAX_BYTES // (1024 * 1024)} MB.")
                target.write(chunk)
        try:
            result = process_video_file(path, Path(temp))
            return {
                "status": "completed",
                "platform": "user_upload",
                "media_access": "uploaded",
                "analysis_mode": "transcript_plus_sparse_visual_sampling",
                "coverage": {
                    "audio": "transcribed",
                    "visual": "sampled_every_15_seconds",
                    "continuous_visual_inspection": False,
                },
                **result,
            }
        except Exception as exc:
            print("upload processing error:", type(exc).__name__, str(exc)[:500])
            raise HTTPException(status_code=422, detail="The uploaded file could not be decoded or transcribed.") from exc
