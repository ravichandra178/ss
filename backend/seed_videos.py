"""Seed script for sample videos with open-licensed metadata.

In production, this would populate PostgreSQL with video entries
pointing to MinIO/S3 object keys. For local development, videos
can be placeholder files or streamed from open-licensed sources.

Open-licensed video sources:
- https://archive.org/details/stock_footage
- https://cc0.biz/videos/
- https://www.pexels.com/license/
- https://www.pexels.com/license/
"""

VIDEO_METADATA = [
    {
        "title": "Ocean Sunrise",
        "description": "Beautiful sunrise over the ocean",
        "duration": 120,
        "release_year": 2023,
        "rating": "G",
        "genre": "Nature",
        "tags": ["ocean", "sunrise", "beach", "relaxing"],
        "object_key": "ocean-sunrise.mp4",
    },
    {
        "title": "City Sunset",
        "description": "Urban sunset timelapse",
        "duration": 180,
        "release_year": 2022,
        "rating": "G",
        "genre": "Cityscape",
        "tags": ["city", "sunset", "timelapse", "urban"],
        "object_key": "city-sunset.mp4",
    },
    {
        "title": "Mountain Trail",
        "description": "Hiking through mountain trails",
        "duration": 180,
        "release_year": 2021,
        "rating": "G",
        "genre": "Outdoors",
        "tags": ["hiking", "mountain", "trail", "nature"],
        "object_key": "mountain-trail.mp4",
    },
    {
        "title": "Kitchen Demo",
        "description": "Cooking demonstration - pasta carbonara",
        "duration": 90,
        "release_year": 2024,
        "rating": "G",
        "genre": "Cooking",
        "tags": ["cooking", "pasta", "carbonara", "food"],
        "object_key": "kitchen-demo.mp4",
    },
    {
        "title": "Space Documentary",
        "description": "Exploring the outer solar system",
        "duration": 300,
        "release_year": 2020,
        "rating": "G",
        "genre": "Documentary",
        "tags": ["space", "solar system", "documentary", "education"],
        "object_key": "space-doc.mp4",
    },
]

def seed_database(session):
    """Seed the database with video metadata.
    
    In production, this would INSERT into the videos table.
    For development, just print the metadata.
    """
    print(f"Seeding {len(VIDEO_METADATA)} sample videos...")
    for video in VIDEO_METADATA:
        print(f"  - {video['title']} ({video['release_year']}) - {video['genre']}")
        # In production: INSERT INTO videos (title, description, ...)
        # VALUES (:title, :description, ...)

if __name__ == "__main__":
    seed_database(None)
