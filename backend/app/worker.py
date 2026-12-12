"""Persistent Docker worker for the Hatchable video-job queue.

Run with: python -m app.worker
The worker only retrieves public media when platform access permits it.
"""
from __future__ import annotations

import logging
import os
import tempfile
import time
from pathlib import Path
from typing import Any

import httpx

from .media import MediaError, download_video, identify_platform, process_video_file, validate_public_host

logging.basicConfig(
    level=os.getenv("FVI_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("fvi.worker")

API_BASE = os.getenv("HATCHABLE_API_BASE_URL", "https://full-video.hatchable.site/api").rstrip("/")
WORKER_SECRET = os.getenv("FVI_WORKER_WEBHOOK_SECRET", "")
POLL_SECONDS = max(3, int(os.getenv("FVI_WORKER_POLL_SECONDS", "10")))


def headers() -> dict[str, str]:
    return {"x-fvi-worker-secret": WORKER_SECRET, "content-type": "application/json"}


def claim_job(client: httpx.Client) -> dict[str, Any] | None:
    response = client.post(f"{API_BASE}/worker/claim", headers=headers(), json={})
    response.raise_for_status()
    payload = response.json()
    return payload.get("job")


def send_callback(
    client: httpx.Client,
    job_id: str,
    status: str,
    progress: int,
    result: dict[str, Any] | None = None,
    error: str | None = None,
) -> None:
    response = client.post(
        f"{API_BASE}/worker/callback",
        headers=headers(),
        json={
            "job_id": job_id,
            "status": status,
            "progress": progress,
            "result": result,
            "error": error[:1000] if error else None,
        },
    )
    response.raise_for_status()


def process_job(client: httpx.Client, job: dict[str, Any]) -> None:
    job_id = str(job["id"])
    source_url = str(job["source_url"])
    try:
        platform = identify_platform(source_url)
        validate_public_host(source_url)
        if platform != job.get("source_platform"):
            raise MediaError("The queued platform metadata does not match the submitted URL.")

        send_callback(client, job_id, "processing", 5)
        with tempfile.TemporaryDirectory(prefix="fvi-worker-") as temp:
            workdir = Path(temp)
            source = download_video(source_url, workdir)
            send_callback(client, job_id, "processing", 25)
            result = process_video_file(source, workdir)

        result.update({
            "status": "completed",
            "platform": platform,
            "source_url": source_url,
            "media_access": "downloaded",
            "analysis_mode": "transcript_plus_sparse_visual_sampling",
            "coverage": {
                "audio": "transcribed",
                "visual": "sampled_every_15_seconds",
                "continuous_visual_inspection": False,
            },
        })
        send_callback(client, job_id, "completed", 100, result=result)
        log.info("Completed job %s", job_id)
    except MediaError as exc:
        send_callback(client, job_id, "failed", 0, error=str(exc))
        log.warning("Job %s unavailable: %s", job_id, exc)
    except Exception as exc:
        log.exception("Job %s failed", job_id)
        try:
            send_callback(
                client,
                job_id,
                "failed",
                0,
                error=f"Worker processing failed ({type(exc).__name__}). Check worker logs.",
            )
        except Exception:
            log.exception("Could not report failure for job %s", job_id)


def main() -> None:
    if not WORKER_SECRET:
        raise SystemExit("FVI_WORKER_WEBHOOK_SECRET is required.")
    if not API_BASE.startswith("https://") and "localhost" not in API_BASE:
        raise SystemExit("HATCHABLE_API_BASE_URL must use HTTPS.")
    log.info("FVI worker started; polling %s every %ss", API_BASE, POLL_SECONDS)
    timeout = httpx.Timeout(60.0, connect=15.0)
    with httpx.Client(timeout=timeout) as client:
        while True:
            try:
                job = claim_job(client)
                if job:
                    log.info("Claimed job %s", job.get("id"))
                    process_job(client, job)
                else:
                    time.sleep(POLL_SECONDS)
            except httpx.HTTPError as exc:
                log.error("Queue request failed: %s", exc)
                time.sleep(min(POLL_SECONDS * 2, 60))
            except Exception:
                log.exception("Unexpected worker loop error")
                time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
