"""Authorized public video retrieval and media preparation.

No cookies, credentials, DRM workarounds, or private-content access are used.
The caller must confirm they have rights to process the submitted media.
"""
from __future__ import annotations

import ipaddress
import os
import re
import shutil
import socket
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

PLATFORMS = {
    "youtube": ("youtube.com", "youtu.be", "youtube-nocookie.com"),
    "facebook": ("facebook.com", "fb.watch"),
    "instagram": ("instagram.com",),
    "tiktok": ("tiktok.com",),
}


class MediaError(ValueError):
    pass


def identify_platform(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise MediaError("Provide a valid http(s) video URL.")
    host = parsed.hostname.lower().rstrip(".")
    for platform, domains in PLATFORMS.items():
        if any(host == d or host.endswith("." + d) for d in domains):
            return platform
    raise MediaError("Unsupported host. Supported platforms: YouTube, Facebook, Instagram, TikTok.")


def validate_public_host(url: str) -> None:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if not host or host in {"localhost", "localhost.localdomain"}:
        raise MediaError("Local or private network URLs are not allowed.")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    # Keep this check outside the ValueError handler: MediaError is also a
    # ValueError subclass, so raising it inside that handler would swallow it.
    if ip is not None and not ip.is_global:
        raise MediaError("Private or non-public IP addresses are not allowed.")
    # Platform hostnames are checked against the allow-list separately.


def download_video(url: str, workdir: Path) -> Path:
    platform = identify_platform(url)
    validate_public_host(url)
    target = workdir / "source.%(ext)s"
    opts = {
        "outtmpl": str(target),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
        "max_filesize": int(os.getenv("FVI_MAX_UPLOAD_MB", "250")) * 1024 * 1024,
        "socket_timeout": 20,
        "retries": 1,
        "fragment_retries": 1,
        "format": "best[height<=1080]/best",
        "merge_output_format": "mp4",
        "nocheckcertificate": False,
        "cookiefile": None,
        "cookiesfrombrowser": None,
        "ignoreerrors": False,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if not info:
                raise MediaError("The platform did not return a downloadable video.")
            duration = float(info.get("duration") or 0)
            max_duration = int(os.getenv("FVI_MAX_DURATION_SECONDS", "7200"))
            if duration and duration > max_duration:
                raise MediaError(f"Video exceeds the configured {max_duration // 60}-minute limit.")
            files = [p for p in workdir.glob("source.*") if p.is_file() and p.suffix not in {".part", ".ytdl"}]
            if not files:
                raise MediaError("Video retrieval completed without a media file.")
            return files[0]
    except MediaError:
        raise
    except Exception as exc:
        # Do not leak extractor internals, signed URLs, or platform tokens.
        raise MediaError(f"{platform.title()} media could not be retrieved. The post may require login, be restricted, or disallow downloading. Upload a copy you are authorized to process.") from exc


def probe_media(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration,format_name", "-of", "json", str(path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=True)
    import json
    data = json.loads(result.stdout)
    duration = float(data.get("format", {}).get("duration") or 0)
    if duration <= 0:
        raise MediaError("Could not determine media duration.")
    if duration > int(os.getenv("FVI_MAX_DURATION_SECONDS", "7200")):
        raise MediaError("Video exceeds the configured duration limit.")
    return {"duration_seconds": duration, "format": data.get("format", {}).get("format_name")}


def extract_audio_and_frames(video: Path, workdir: Path) -> tuple[Path, list[Path]]:
    audio = workdir / "audio.wav"
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(audio)],
        capture_output=True, timeout=180, check=True,
    )
    frames_dir = workdir / "frames"
    frames_dir.mkdir(exist_ok=True)
    # One frame every 15 seconds; this is a sparse visual sample, not complete visual coverage.
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-i", str(video), "-vf", "fps=1/15,scale=768:-1", "-frames:v", "480", str(frames_dir / "frame-%05d.jpg")],
        capture_output=True, timeout=180, check=True,
    )
    return audio, sorted(frames_dir.glob("*.jpg"))


def transcribe(audio: Path) -> list[dict]:
    from faster_whisper import WhisperModel
    model_name = os.getenv("FVI_WHISPER_MODEL", "small")
    model = WhisperModel(model_name, device=os.getenv("FVI_WHISPER_DEVICE", "cpu"), compute_type=os.getenv("FVI_WHISPER_COMPUTE", "int8"))
    segments, info = model.transcribe(str(audio), beam_size=3, vad_filter=True)
    output = []
    for segment in segments:
        output.append({
            "start": round(float(segment.start), 2),
            "end": round(float(segment.end), 2),
            "text": segment.text.strip(),
        })
    return {"language": info.language, "language_probability": round(float(info.language_probability), 3), "segments": output}


def process_video_file(path: Path, workdir: Path) -> dict:
    metadata = probe_media(path)
    audio, frames = extract_audio_and_frames(path, workdir)
    transcript = transcribe(audio)
    return {
        "duration_seconds": metadata["duration_seconds"],
        "container_format": metadata["format"],
        "audio_transcription": transcript,
        "visual_sampling": {
            "frame_interval_seconds": 15,
            "frame_count": len(frames),
            "coverage_note": "Sparse sampled frames only. This is not continuous or complete visual inspection.",
        },
    }
