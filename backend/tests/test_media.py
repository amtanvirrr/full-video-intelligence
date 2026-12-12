import pytest
from app.media import MediaError, identify_platform, validate_public_host


@pytest.mark.parametrize(("url", "expected"), [
    ("https://www.youtube.com/watch?v=abc123", "youtube"),
    ("https://youtu.be/abc123", "youtube"),
    ("https://www.facebook.com/reel/123", "facebook"),
    ("https://www.instagram.com/reel/ABC/", "instagram"),
    ("https://www.tiktok.com/@user/video/123", "tiktok"),
])
def test_platform_detection(url, expected):
    assert identify_platform(url) == expected


@pytest.mark.parametrize("url", [
    "https://example.com/video",
    "file:///etc/passwd",
    "http://localhost/video",
    "http://127.0.0.1/video",
])
def test_reject_unsupported_or_local_urls(url):
    with pytest.raises(MediaError):
        if url.startswith("http") and "example.com" in url:
            identify_platform(url)
        elif url.startswith("file:"):
            identify_platform(url)
        else:
            validate_public_host(url)


def test_reject_private_ip():
    with pytest.raises(MediaError):
        validate_public_host("http://192.168.1.10/video")
