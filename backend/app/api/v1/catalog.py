from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid

router = APIRouter(prefix="/catalog", tags=["catalog"])


# ------------------------------------------------------------------
# Shared models
# ------------------------------------------------------------------

class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    duration: Optional[float] = None  # seconds
    release_year: Optional[int] = None
    rating: Optional[str] = None  # e.g. "PG-13", "R", "TV-MA"
    genre: Optional[str] = None
    tags: Optional[List[str]] = None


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
# Endpoints
# ------------------------------------------------------------------

@router.post("", response_model=VideoPublic, status_code=201, summary="Create video (admin)")
async def create_video(payload: VideoCreate):
    """Accept a Pydantic model payload."""
    video_id = uuid.uuid4()
    video = VideoPublic(
        id=video_id,
        created_at=__import__("datetime").datetime.utcnow().isoformat(),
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
    """Public catalog listing."""
    return list(_videos_db.values())


@router.get("/{video_id}", response_model=VideoPublic, summary="Get video details")
async def get_video(video_id: uuid.UUID):
    """Return a single video by UUID."""
    video = _videos_db.get(str(video_id))
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video
