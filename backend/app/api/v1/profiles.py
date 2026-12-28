from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
from datetime import datetime, timezone


router = APIRouter(prefix="/profiles", tags=["profiles"])


# ------------------------------------------------------------------
# Profile models
# ------------------------------------------------------------------

class ProfileBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    is_kids_mode: bool = False
    pin: Optional[str] = Field(None, min_length=4, max_length=6, description="4-6 digit PIN for kids mode")


class ProfileCreate(ProfileBase):
    pass


class ProfilePublic(ProfileBase):
    id: uuid.UUID
    created_at: str
    watch_progress: dict = Field(default_factory=dict)  # video_id -> last_watched_time
    favorites: List[str] = Field(default_factory=list)  # video IDs

    model_config = {"from_attributes": True}


# ------------------------------------------------------------------
# In-memory profile store (dev only)
# ------------------------------------------------------------------

_profiles_db: dict = {}


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _find_profile(profile_id: uuid.UUID) -> ProfilePublic:
    profile = _profiles_db.get(str(profile_id))
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------

@router.post("", response_model=ProfilePublic, status_code=201, summary="Create profile (user/admin)")
async def create_profile(payload: ProfileCreate):
    """Create a new user profile. Kids mode requires a PIN."""
    profile_id = uuid.uuid4()
    now = datetime.now(timezone.utc).isoformat()
    profile = ProfilePublic(
        id=profile_id,
        created_at=now,
        name=payload.name,
        is_kids_mode=payload.is_kids_mode,
        pin=payload.pin if payload.is_kids_mode else None,
    )
    _profiles_db[str(profile_id)] = profile
    return profile


@router.get("", response_model=List[ProfilePublic], summary="List profiles")
async def list_profiles():
    """List all profiles."""
    return list(_profiles_db.values())


@router.get("/{profile_id}", response_model=ProfilePublic, summary="Get profile")
async def get_profile(profile_id: uuid.UUID):
    """Get a specific profile by UUID."""
    return _find_profile(profile_id)


@router.patch("/{profile_id}", response_model=ProfilePublic, summary="Update profile")
async def update_profile(profile_id: uuid.UUID, payload: ProfileBase):
    """Update profile fields (name, kids mode, PIN)."""
    profile = _find_profile(profile_id)
    update_data = payload.model_dump(exclude_unset=True)
    
    # If switching kids mode on/off, adjust PIN accordingly
    if "is_kids_mode" in update_data and update_data["is_kids_mode"] and not profile.is_kids_mode:
        # Kids mode enabled - need PIN in payload if not provided
        if "pin" not in update_data:
            raise HTTPException(status_code=400, detail="PIN required for kids mode enable")
        profile.pin = update_data.pop("pin")
    elif "is_kids_mode" in update_data and not update_data["is_kids_mode"]:
        # Kids mode disabled - clear PIN
        profile.pin = None
    
    for key, value in update_data.items():
        setattr(profile, key, value)
    _profiles_db[str(profile_id)] = profile
    return profile


@router.post("/{profile_id}/watch-progress", summary="Update watch progress")
async def update_watch_progress(profile_id: uuid.UUID, payload: dict):
    """Update watch progress for a video (seconds watched)."""
    profile = _find_profile(profile_id)
    video_id = payload.get("video_id")
    watch_time = payload.get("watch_time", 0)
    
    if not video_id:
        raise HTTPException(status_code=400, detail="video_id is required")
    
    progress = profile.watch_progress or {}
    progress[video_id] = {
        "watch_time_seconds": watch_time,
        "last_updated": datetime.now(timezone.utc).isoformat(),
    }
    profile.watch_progress = progress
    _profiles_db[str(profile_id)] = profile
    return {"detail": "Watch progress updated", "profile_id": str(profile_id), "video_id": video_id}


@router.post("/{profile_id}/toggle-favorite/{video_id}", summary="Toggle favorite")
async def toggle_favorite(profile_id: uuid.UUID, video_id: str):
    """Add or remove a video from favorites."""
    profile = _find_profile(profile_id)
    favorites = profile.favorites or []
    
    if video_id in favorites:
        favorites.remove(video_id)
    else:
        favorites.append(video_id)
    
    profile.favorites = favorites
    _profiles_db[str(profile_id)] = profile
    return {"detail": "Favorite updated", "profile_id": str(profile_id), "video_id": video_id, "is_favorite": video_id in profile.favorites}


@router.get("/{profile_id}/recommendations", summary="Get recommendations")
async def get_recommendations(profile_id: uuid.UUID):
    """Get video recommendations based on watch history and profile."""
    profile = _find_profile(profile_id)
    watched = profile.watch_progress or {}
    favorites = profile.favorites or []
    
    # Simple stub: return recently watched videos as "recommendations"
    recs = []
    for vid, progress in watched.items():
        if isinstance(vid, str):
            recs.append({"video_id": vid, "watch_time": progress.get("watch_time_seconds", 0)})
    
    # Also include favorites
    for vid in favorites:
        if vid not in [r["video_id"] for r in recs]:
            recs.append({"video_id": vid, "type": "favorite"})
    
    # Limit to 10 recommendations
    return recs[:10]
