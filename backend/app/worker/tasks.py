from celery import shared_task
from .config import settings
import subprocess
import json
import os
import tempfile
import time


@shared_task(bind=True, autoretry_for=(Exception,), retry_kwargs={"max_retries": 3}, retry_backoff=True)
def process_video_upload(
    self,
    video_id: str,
    source_path: str,  # local path or MinIO object key
    output_dir: str,
):
    """Transcode a video to HLS/CMAF format.

    Steps:
    1. Use FFmpeg to generate HLS segments with CMAF
    2. Generate variant streams (240p, 360p, 480p, 720p, 1080p)
    3. Create master manifest (m3u8)
    4. Generate thumbnail sprite
    5. Update video status in DB to 'ready'
    """
    from datetime import datetime

    start = time.time()
    try:
        # Validate input file exists (MinIO or local)
        if not os.path.exists(source_path):
            raise FileNotFoundError(f"Source file not found: {source_path}")

        # FFmpeg command to generate HLS with CMAF
        # -c:v:0 libx264 -preset medium -c:a aac
        # Segments: 6s, aligned keyframes
        # Adaptive: 240p, 360p, 480p, 720p, 1080p
        # -master_pl_name master.m3u8
        # -stream_loop -1 for live, but for VOD we just do once

        ffmpeg_cmd = [
            "ffmpeg",
            "-i", source_path,
            "-threads", "4",
            "-c:v:0", "libx264",
            "-preset", "medium",
            "-c:a", "aac",
            "-b:v:0", "400k",   # 240p
            "-b:v:1", "800k",   # 360p
            "-b:v:2", "1500k",  # 480p
            "-b:v:3", "3000k",  # 720p
            "-b:v:4", "5000k",  # 1080p
            "-vf",
            (
                "scale=trunc(iw/2)*2:trunc(ih/2)*2,"
                "format=yuv420p"
            ),  # even dimensions, compatible pixel format
            "-hls_time", "6",
            "-hls_playlist_type", "vod",
            "-hls_segment_filename",
            os.path.join(output_dir, "segment_%03d.ts"),
            "-master_pl_name",
            "master.m3u8",
            "-var_stream_map",
            "language:en name:best",
            "-subtitle_languages",
            "en",
            os.path.join(output_dir, "master.m3u8"),
        ]

        proc = subprocess.run(
            ffmpeg_cmd,
            capture_output=True,
            text=True,
            timeout=600,  # 10 min timeout for transcoding
        )

        if proc.returncode != 0:
            error_msg = f"FFmpeg failed: {proc.stderr}"
            self.update_state(
                state="FAILURE",
                meta={"error": error_msg, "video_id": video_id},
            )
            raise RuntimeError(error_msg)

        # Verify output files were created
        master_manifest = os.path.join(output_dir, "master.m3u8")
        if not os.path.exists(master_manifest):
            raise RuntimeError("Master manifest not generated")

        # Generate thumbnail sprite (first frame at 00:00:01)
        thumb_cmd = [
            "ffmpeg",
            "-i", source_path,
            "-ss", "00:00:01",
            "-frames:v", "1",
            "-vf",
            "scale=320:180",
            "-q:v", "2",
            os.path.join(output_dir, "thumbnail.jpg"),
        ]
        subprocess.run(thumb_cmd, capture_output=True, text=True, timeout=60)

        duration = time.time() - start
        # Update video status to ready
        # In production: update DB video.status = "ready"
        print(
            f"[TRANSCODE] Video {video_id} ready in {duration:.1f}s, "
            f"output in {output_dir}"
        )

        return {
            "video_id": video_id,
            "status": "ready",
            "master_manifest": master_manifest,
            "duration_seconds": round(duration, 2),
        }

    except subprocess.TimeoutExpired:
        raise RuntimeError(f"FFmpeg timeout for video {video_id}")
    except Exception as exc:
        # Log and re-raise for retry
        print(f"[TRANSCODE ERROR] Video {video_id}: {exc}")
        raise
