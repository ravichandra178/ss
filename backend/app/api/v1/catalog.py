from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
from datetime import datetime, timezone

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
    )
    _videos_db[str(video_id)] = video
    return video


@router.get("", response_model=List[VideoPublic], summary="List videos")
async def list_videos():
    """Public catalog listing – returns all videos in the store."""
    return list(_videos_db.values())


@router.get("/{video_id}", response_model=VideoPublic, summary="Get video details")
async def get_video(video_id: uuid.UUID):
    """Return a single video by UUID. Raises 404 if not found."""
    return _find_video(video_id)
