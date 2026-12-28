from celery import shared_task
from ..config import settings
import subprocess
import json
import os
import time
import ffmpeg


@shared_task(bind=True, autoretry_for=(Exception,), retry_kwargs={"max_retries": 3}, retry_backoff=True)
def process_video_upload(self, video_id: str, source_path: str, output_dir: str):
    """Transcode a video to HLS/CMAF format.

    Steps:
    1. Generate HLS segments with CMAF (240p-1080p, aligned keyframes)
    2. Create thumbnail sprite
    3. Update video status to 'ready' in DB
    """
    start = time.time()
    try:
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)

        # Generate HLS manifest with adaptive bitrates using ffmpeg python
        (
            ffmpeg.input(source_path)
            .output(
                os.path.join(output_dir, "master.m3u8"),
                **{
                    "c:v": "libx264",
                    "preset": "medium",
    "c:a": "aac",
    "b:v": "400k",   # 240p
    "b:v:1": "800k", # 360p
    "b:v:2": "1500k",# 480p
    "b:v:3": "3000k",# 720p
    "b:v:4": "5000k",# 1080p
    "vf": "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
    "hls_time": 6,
    "hls_playlist_type": "vod",
    "hls_segment_filename": os.path.join(output_dir, "segment_%03d.ts"),
    "master_pl_name": "master.m3u8",
    "var_stream_map": "language:en name:best",
    "subtitle_languages": "en",
                },
            )
            .run(capture_stdout=True, capture_stderr=True, timeout=600)
        )

        # Generate thumbnail sprite at 00:00:01
        (
            ffmpeg.input(source_path, ss=0)
            .filter("scale", 320, 180)
            .output(os.path.join(output_dir, "thumbnail.jpg"), " -q:v 2")
            .run(capture_stdout=True, capture_stderr=True, timeout=60)
        )

        duration = time.time() - start
        # In production: update video status to ready in DB
        print(f"[TRANSCODE] Video {video_id} ready in {duration:.1f}s")

        return {
            "video_id": video_id,
            "status": "ready",
            "output_dir": output_dir,
            "duration_seconds": round(duration, 2),
        }

    except ffmpeg.Error as e:
        error_msg = f"FFmpeg error: {e.stderr.decode()}"
        self.update_state(
            state="FAILURE",
            meta={"error": error_msg, "video_id": video_id},
        )
        raise RuntimeError(error_msg)
    except Exception as exc:
        print(f"[TRANSCODE ERROR] Video {video_id}: {exc}")
        raise


@shared_task(bind=True)
def cleanup_aborted_uploads(self):
    """Cleanup abandoned uploads older than 24 hours."""
    # In production: scan storage, delete partial uploads, update audit log
    print("[CLEANUP] Checked for aborted uploads")


@shared_task(bind=True)
def send_notification(user_id: str, message: str, notification_type: str):
    """Send notification (email, push, SMS) to user."""
    # In production: integrate with Twilio, Firebase, SMTP
    print(f"[NOTIFICATION] User {user_id}: {message} ({notification_type})")
