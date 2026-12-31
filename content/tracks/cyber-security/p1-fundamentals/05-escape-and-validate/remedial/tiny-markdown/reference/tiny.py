"""A very small and safe markdown."""

import html
import re

# These patterns run on text that is already escaped: a quote is &quot; or &#x27; here.
LINK = re.compile(r"\[([^\[\]\n]+)\]\((https?://(?:(?!&quot;|&#x27;|&lt;|&gt;)[^\s)])+)\)", re.IGNORECASE)
BOLD = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)
CODE = re.compile(r"`([^`]+)`")


def _bold(text: str) -> str:
    return BOLD.sub(r"<strong>\1</strong>", text)


def _inline(text: str) -> str:
    """Formats the text around the code, never the code."""
    parts = CODE.split(text)
    kept: list[str] = []

    def keep(piece: str) -> str:
        kept.append(piece)
        return f"\0{len(kept) - 1}\0"

    joined = ""
    for place, part in enumerate(parts):
        joined += keep(f"<code>{part}</code>") if place % 2 else part

    def link(match: re.Match[str]) -> str:
        # The address is finished: nothing in it may become bold or code.
        if "\0" in match[2]:
            return match[0]
        start = keep(f'<a href="{match[2]}" rel="nofollow noopener">')
        return start + _bold(match[1]) + keep("</a>")

    joined = _bold(LINK.sub(link, joined))
    return re.sub(r"\0(\d+)\0", lambda match: kept[int(match[1])], joined)


def render(text: str) -> str:
    clean = html.escape(text.replace("\r\n", "\n").replace("\0", "")).strip()
    if not clean:
        return ""
    paragraphs = re.split(r"\n\s*\n", clean)
    return "".join(f"<p>{_inline(part).replace('\n', '<br>')}</p>" for part in paragraphs)
