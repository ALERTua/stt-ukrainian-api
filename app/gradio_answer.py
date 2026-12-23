"""The transcript inside the answer of the gradio app."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence


def transcript_from(answer: str | Sequence[object]) -> str:
    """
    Return the recognized text of a gradio answer.

    The app answers with Markdown that quotes the text in one line. An app that also makes subtitles answers with a
    sequence, and its first item is that Markdown. The line number of the quote differs between versions of the app.
    """
    markdown = answer if isinstance(answer, str) else str(answer[0])
    for line in markdown.splitlines():
        if line.startswith("> "):
            return line.removeprefix("> ").strip()
    msg = "The gradio answer has no quoted transcript"
    raise ValueError(msg)
