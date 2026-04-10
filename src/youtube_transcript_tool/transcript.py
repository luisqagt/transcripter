"""Fetch and process YouTube transcripts."""

import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str) -> str:
    """Extract video ID from various YouTube URL formats or a bare ID.

    Supported formats:
        - https://www.youtube.com/watch?v=VIDEO_ID
        - https://youtu.be/VIDEO_ID
        - https://www.youtube.com/v/VIDEO_ID
        - https://www.youtube.com/shorts/VIDEO_ID
        - VIDEO_ID (bare 11-character ID)
    """
    # Bare video ID (11 chars, alphanumeric + _ + -)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url

    parsed = urlparse(url)

    # youtu.be short links
    if parsed.hostname and "youtu.be" in parsed.hostname:
        video_id = parsed.path.lstrip("/")
        if video_id:
            return video_id

    # Standard youtube.com URLs
    if parsed.hostname and ("youtube.com" in parsed.hostname or "youtube-nocookie.com" in parsed.hostname):
        # /watch?v=VIDEO_ID
        if parsed.path == "/watch":
            qs = parse_qs(parsed.query)
            if "v" in qs:
                return qs["v"][0]

        # /v/VIDEO_ID, /shorts/VIDEO_ID, /embed/VIDEO_ID
        for prefix in ("/v/", "/shorts/", "/embed/"):
            if parsed.path.startswith(prefix):
                video_id = parsed.path[len(prefix):].split("/")[0]
                if video_id:
                    return video_id

    raise ValueError(f"Could not extract video ID from: {url}")


def fetch_transcript(video_id: str, lang: str = "en") -> list[dict]:
    """Fetch transcript for a YouTube video.

    Returns a list of dicts with 'text', 'start', and 'duration' keys.
    """
    api = YouTubeTranscriptApi()
    result = api.fetch(video_id, languages=[lang])
    return [
        {"text": snippet.text, "start": snippet.start, "duration": snippet.duration}
        for snippet in result.snippets
    ]


def transcript_to_text(entries: list[dict]) -> str:
    """Join transcript entries into a single text string."""
    return " ".join(entry["text"] for entry in entries)
