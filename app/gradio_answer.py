"""The transcript inside the answer of the gradio app."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence


NO_SPEECH = "-"  # the app writes this in place of the text when it finds no speech


def transcript_from(answer: str | Sequence[object]) -> str:
    """
    Return the recognized text of a gradio answer.

    The app answers with Markdown that quotes the text in one line. An app that also makes subtitles answers with a
    sequence, and its first item is that Markdown. The line number of the quote differs between versions of the app.

    The text is empty when nobody speaks: Home Assistant then ends the voice command without an answer.
    """
    markdown = answer if isinstance(answer, str) else str(answer[0])
    for line in markdown.splitlines():
        if line.startswith("> "):
            text = line.removeprefix("> ").strip()
            return "" if text == NO_SPEECH else text
    msg = "The gradio answer has no quoted transcript"
    raise ValueError(msg)
