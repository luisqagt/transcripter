"""Summarize transcripts using Claude."""

import anthropic


def summarize_transcript(text: str, model: str = "claude-sonnet-4-20250514") -> str:
    """Send transcript text to Claude for summarization.

    Requires ANTHROPIC_API_KEY environment variable to be set.
    """
    client = anthropic.Anthropic()
    message = client.messages.create(
        model=model,
        max_tokens=1024,
        system="You are a helpful assistant that summarizes video transcripts. "
               "Provide a clear, concise summary of the key points covered in the transcript.",
        messages=[
            {"role": "user", "content": f"Please summarize this video transcript:\n\n{text}"}
        ],
    )
    return message.content[0].text
