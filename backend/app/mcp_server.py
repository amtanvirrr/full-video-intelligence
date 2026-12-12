"""MCP bridge for AI clients. Run with: python -m app.mcp_server"""
import os
import tempfile
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .media import MediaError, download_video, identify_platform, process_video_file, validate_public_host

mcp = FastMCP("Full Video Intelligence")


@mcp.tool()
def analyze_video_url(video_url: str, confirm_rights: bool = False) -> dict:
    """Retrieve and analyze a publicly accessible YouTube, Facebook, Instagram, or TikTok video when downloading is permitted. Returns transcript segments and sparse visual coverage metadata. Never bypasses login, DRM, privacy controls, or platform restrictions."""
    if not confirm_rights:
        return {"status": "permission_required", "message": "Confirm that you own this video or have permission to process it."}
    try:
        platform = identify_platform(video_url)
        validate_public_host(video_url)
        with tempfile.TemporaryDirectory(prefix="fvi-mcp-") as temp:
            workdir = Path(temp)
            source = download_video(video_url, workdir)
            return {
                "status": "completed",
                "platform": platform,
                "source_url": video_url,
                "coverage": "Audio transcribed; visual frames sampled every 15 seconds. Not continuous visual analysis.",
                **process_video_file(source, workdir),
            }
    except MediaError as exc:
        return {"status": "unavailable", "error": str(exc), "next_step": "Upload a media file you are authorized to process."}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
