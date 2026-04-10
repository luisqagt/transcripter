"""CLI entry point for youtube-transcript-tool."""

import click

from .transcript import extract_video_id, fetch_transcript, transcript_to_text
from .summarize import summarize_transcript


@click.group()
def cli():
    """Fetch and summarize YouTube video transcripts."""


@cli.command()
@click.argument("url")
@click.option("--lang", "-l", default="en", help="Transcript language code.")
@click.option("--output", "-o", default=None, help="Save output to a file.")
def fetch(url, lang, output):
    """Fetch and print the transcript for a YouTube video."""
    video_id = extract_video_id(url)
    entries = fetch_transcript(video_id, lang=lang)
    text = transcript_to_text(entries)

    if output:
        with open(output, "w") as f:
            f.write(text)
        click.echo(f"Transcript saved to {output}")
    else:
        click.echo(text)


@cli.command()
@click.argument("url")
@click.option("--lang", "-l", default="en", help="Transcript language code.")
@click.option("--output", "-o", default=None, help="Save output to a file.")
@click.option("--model", "-m", default="claude-sonnet-4-20250514", help="Claude model to use.")
def summarize(url, lang, output, model):
    """Fetch transcript and summarize it using Claude."""
    video_id = extract_video_id(url)
    entries = fetch_transcript(video_id, lang=lang)
    text = transcript_to_text(entries)
    summary = summarize_transcript(text, model=model)

    if output:
        with open(output, "w") as f:
            f.write(summary)
        click.echo(f"Summary saved to {output}")
    else:
        click.echo(summary)
