"""Tests for transcript fetching and processing."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from youtube_transcript_tool.transcript import (
    extract_video_id,
    fetch_transcript,
    transcript_to_text,
)

# --- extract_video_id tests ---


@pytest.mark.parametrize(
    "url,expected",
    [
        # Standard watch URL
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        # Watch URL with extra params
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s", "dQw4w9WgXcQ"),
        # Short URL (youtu.be)
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        # /v/ format
        ("https://www.youtube.com/v/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        # /shorts/ format
        ("https://youtube.com/shorts/0pYVrd7dviM", "0pYVrd7dviM"),
        # Bare video ID
        ("dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ],
)
def test_extract_video_id(url, expected):
    assert extract_video_id(url) == expected


def test_extract_video_id_invalid():
    with pytest.raises(ValueError, match="Could not extract video ID"):
        extract_video_id("https://example.com/not-a-video")


# --- fetch_transcript tests (mocked, using chicken nuggets recipe data) ---

CHICKEN_NUGGETS_SNIPPETS = [
    SimpleNamespace(
        text="here's an easy recipe for chicken nuggets",
        start=0.0,
        duration=2.5,
    ),
    SimpleNamespace(
        text="add chicken breast to a food processor",
        start=2.5,
        duration=2.8,
    ),
    SimpleNamespace(
        text="and pulse until it's ground up",
        start=5.3,
        duration=2.0,
    ),
    SimpleNamespace(
        text="season with salt pepper garlic powder and onion powder",
        start=7.3,
        duration=3.2,
    ),
    SimpleNamespace(
        text="form into nugget shapes",
        start=10.5,
        duration=1.8,
    ),
    SimpleNamespace(
        text="coat in cornstarch then egg then breadcrumbs",
        start=12.3,
        duration=3.0,
    ),
    SimpleNamespace(
        text="fry at 350 fahrenheit until golden brown",
        start=15.3,
        duration=2.5,
    ),
    SimpleNamespace(
        text="serve with your favorite dipping sauce",
        start=17.8,
        duration=2.2,
    ),
]


@patch("youtube_transcript_tool.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_content(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api
    mock_result = MagicMock()
    mock_result.snippets = CHICKEN_NUGGETS_SNIPPETS
    mock_api.fetch.return_value = mock_result

    entries = fetch_transcript("0pYVrd7dviM")
    full_text = " ".join(e["text"] for e in entries)

    assert "chicken nuggets" in full_text
    assert "cornstarch" in full_text
    assert "food processor" in full_text
    assert "350 fahrenheit" in full_text
    assert "dipping sauce" in full_text

    mock_api.fetch.assert_called_once_with("0pYVrd7dviM", languages=["en"])


@patch("youtube_transcript_tool.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_structure(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api
    mock_result = MagicMock()
    mock_result.snippets = CHICKEN_NUGGETS_SNIPPETS
    mock_api.fetch.return_value = mock_result

    entries = fetch_transcript("0pYVrd7dviM")

    assert len(entries) == len(CHICKEN_NUGGETS_SNIPPETS)
    for entry in entries:
        assert "text" in entry
        assert "start" in entry
        assert "duration" in entry


@patch("youtube_transcript_tool.transcript.YouTubeTranscriptApi")
def test_fetch_transcript_with_lang(mock_api_class):
    mock_api = MagicMock()
    mock_api_class.return_value = mock_api
    mock_result = MagicMock()
    mock_result.snippets = CHICKEN_NUGGETS_SNIPPETS
    mock_api.fetch.return_value = mock_result

    fetch_transcript("0pYVrd7dviM", lang="es")
    mock_api.fetch.assert_called_once_with("0pYVrd7dviM", languages=["es"])


# --- transcript_to_text tests ---


def test_transcript_to_text_join():
    entries = [
        {"text": "hello", "start": 0.0, "duration": 1.0},
        {"text": "world", "start": 1.0, "duration": 1.0},
        {"text": "foo", "start": 2.0, "duration": 1.0},
    ]
    assert transcript_to_text(entries) == "hello world foo"


def test_transcript_to_text_empty():
    assert transcript_to_text([]) == ""


def test_transcript_to_text_single():
    entries = [{"text": "only one", "start": 0.0, "duration": 1.0}]
    assert transcript_to_text(entries) == "only one"
