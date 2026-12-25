"""The transcript is found in the answer of each version of the gradio app."""

import pytest

from app.gradio_answer import transcript_from

V3_ANSWER = "**a.wav**\n\n\n\n> слава україні\n\n\n\n**Audio duration**: 1.5\n\n\n**Real-Time Factor**: 0.1"
V6_MARKDOWN = (
    "**a.wav**\n\n\n> Слава Україні!\n\n\n**Audio duration**: 1.5 s (1.2 s of speech in 1 segment(s))\n"
    "**Real-Time Factor**: 0.3\n**Decoding**: Beam search + Wikipedia LM\n\n\n**Sentences**\n\n\n"
    "- `00:00.1 – 00:01.3` Слава Україні!"
)
SUBTITLES = {"visible": True, "value": "a.srt", "__type__": "update"}


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        (V3_ANSWER, "слава україні"),
        ((V6_MARKDOWN, SUBTITLES), "Слава Україні!"),
        ([V6_MARKDOWN, SUBTITLES], "Слава Україні!"),
        (("**a.wav**\n\n\n> -\n\n\n**Audio duration**: 3.0 s (0.0 s of speech in 0 segment(s))", SUBTITLES), ""),
        ("**a.wav**\n\n\n\n> \n\n\n\n**Audio duration**: 3.0", ""),
        (("**a.wav**\n\n\n> - Так.\n\n\n**Audio duration**: 1.5 s", SUBTITLES), "- Так."),
    ],
)
def test_transcript_from(answer, expected):
    assert transcript_from(answer) == expected


def test_an_answer_without_a_transcript_is_an_error():
    with pytest.raises(ValueError, match="no quoted transcript"):
        transcript_from("Recognized text will appear here.")
