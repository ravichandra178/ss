import mimetypes
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from fastapi import APIRouter, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.config import settings

router = APIRouter(prefix="/catalog", tags=["catalog"])


# ------------------------------------------------------------------
# Shared models
# ------------------------------------------------------------------

class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    duration: Optional[float] = Field(None, ge=0)  # seconds
    release_year: Optional[int] = Field(None, ge=1900, le=2100)
    rating: Optional[str] = Field(None, max_length=10)  # e.g. "PG-13", "R", "TV-MA"
    genre: Optional[str] = Field(None, max_length=100)
    tags: Optional[List[str]] = Field(None, max_length=50)
    stream_url: Optional[str] = Field(None, max_length=2048)
    thumbnail_url: Optional[str] = Field(None, max_length=2048)


class VideoCreate(VideoBase):
    pass


class VideoPublic(VideoBase):
    id: uuid.UUID
    created_at: str  # ISO timestamp

    model_config = {"from_attributes": True}


# ------------------------------------------------------------------
# In-memory catalog for development.
# In production this would query PostgreSQL.
# ------------------------------------------------------------------

# DB-like store: id -> VideoPublic
_videos_db: dict = {}


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _to_dict(video: VideoPublic) -> dict:
    """Convert VideoPublic to dict (Pydantic v2 with from_attributes)."""
    if hasattr(video, "model_dump"):
        return video.model_dump()
    # Fallback for v1-style
    return {k: getattr(video, k) for k in video.model_fields if hasattr(video, k)}


def _find_video(video_id: uuid.UUID) -> VideoPublic:
    video = _videos_db.get(str(video_id))
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@router.post("", response_model=VideoPublic, status_code=201, summary="Create video (admin)")
async def create_video(payload: VideoCreate):
    """Accept a Pydantic model payload and store the video."""
    video_id = uuid.uuid4()
    now = datetime.now(timezone.utc).isoformat()
    video = VideoPublic(
        id=video_id,
        created_at=now,
        title=payload.title,
        description=payload.description,
        duration=payload.duration,
        release_year=payload.release_year,
        rating=payload.rating,
        genre=payload.genre,
        tags=payload.tags,
        stream_url=payload.stream_url,
        thumbnail_url=payload.thumbnail_url,
    )
    _videos_db[str(video_id)] = video
    return video


def _storage_client(endpoint: str):
    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        region_name="us-east-1",
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )


async def upload_video_file(
    payload: VideoCreate,
    file: UploadFile,
    video_id: Optional[uuid.UUID] = None,
):
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)
    if file_size > settings.MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Video exceeds the upload size limit")

    bucket = settings.MINIO_BUCKET
    storage = _storage_client(settings.MINIO_ENDPOINT)
    try:
        storage.head_bucket(Bucket=bucket)
    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")
        if error_code not in {"404", "NoSuchBucket", "NotFound"}:
            raise HTTPException(status_code=502, detail="Could not access video storage") from error
        storage.create_bucket(Bucket=bucket)

    origins = [origin.strip() for origin in settings.FRONTEND_ORIGINS.split(",") if origin.strip()]
    suffix = Path(file.filename or "video").suffix.lower()[:12]
    object_key = f"uploads/{uuid.uuid4()}{suffix}"
    content_type = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "application/octet-stream"
    try:
        storage.upload_fileobj(
            file.file,
            bucket,
            object_key,
            ExtraArgs={"ContentType": content_type},
        )
    except ClientError as error:
        raise HTTPException(status_code=502, detail="Video upload to storage failed") from error

    stream_url = f"/api/v1/catalog/media/{object_key}"
    stored_payload = payload.model_copy(update={"stream_url": stream_url})

    if video_id:
        existing = _videos_db.get(str(video_id))
        if not existing:
            raise HTTPException(status_code=404, detail="Video not found")
        updated = existing.model_copy(update=stored_payload.model_dump())
        _videos_db[str(video_id)] = updated
        return updated

    return await create_video(stored_payload)


def get_video_object(object_key: str, range_header: Optional[str] = None):
    if not object_key.startswith("uploads/") or ".." in object_key.split("/"):
        raise HTTPException(status_code=404, detail="Video file not found")

    storage = _storage_client(settings.MINIO_ENDPOINT)
    try:
        metadata = storage.head_object(Bucket=settings.MINIO_BUCKET, Key=object_key)
    except ClientError as error:
        code = error.response.get("Error", {}).get("Code")
        if code in {"404", "NoSuchKey", "NotFound"}:
            raise HTTPException(status_code=404, detail="Video file not found") from error
        raise HTTPException(status_code=502, detail="Could not read video from storage") from error

    total_size = metadata["ContentLength"]
    start = 0
    end = total_size - 1
    status_code = 200
    extra_headers = {"Accept-Ranges": "bytes"}

    if range_header:
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header.strip())
        if not match or "," in range_header:
            raise HTTPException(status_code=416, detail="Invalid byte range", headers={"Content-Range": f"bytes */{total_size}"})
        first, last = match.groups()
        if not first:
            suffix_length = int(last or "0")
            start = max(total_size - suffix_length, 0)
        else:
            start = int(first)
        end = min(int(last), total_size - 1) if last and first else (total_size - 1 if not last else start + int(last) - 1)
        if total_size <= 0 or start >= total_size or start > end:
            raise HTTPException(status_code=416, detail="Range not satisfiable", headers={"Content-Range": f"bytes */{total_size}"})
        status_code = 206
        extra_headers["Content-Range"] = f"bytes {start}-{end}/{total_size}"

    try:
        result = storage.get_object(
            Bucket=settings.MINIO_BUCKET,
            Key=object_key,
            **({"Range": f"bytes={start}-{end}"} if range_header else {}),
        )
    except ClientError as error:
        raise HTTPException(status_code=502, detail="Could not stream video from storage") from error

    extra_headers["Content-Length"] = str(result.get("ContentLength", end - start + 1))
    return {
        "body": result["Body"],
        "content_type": metadata.get("ContentType", "application/octet-stream"),
        "headers": extra_headers,
        "status_code": status_code,
    }


@router.get("", response_model=List[VideoPublic], summary="List videos")
async def list_videos():
    """Public catalog listing – returns all videos in the store."""
    return list(_videos_db.values())


@router.get("/{video_id}", response_model=VideoPublic, summary="Get video details")
async def get_video(video_id: uuid.UUID):
    """Return a single video by UUID. Raises 404 if not found."""
    return _find_video(video_id)
