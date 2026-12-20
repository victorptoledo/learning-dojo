"""Answer questions over a long document: chunk, retrieve, extract, merge with citations, and judge. See README.md."""

import math
import re


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


def paragraphs(text):
    """(start, end) spans of the paragraphs: text between blank lines, without surrounding whitespace."""
    spans, pos = [], 0
    for m in re.finditer(r"\n[ \t]*\n\s*", text):
        spans.append((pos, m.start()))
        pos = m.end()
    spans.append((pos, len(text)))
    out = []
    for start, end in spans:
        segment = text[start:end]
        if segment.strip():
            lead = len(segment) - len(segment.lstrip())
            out.append((start + lead, start + len(segment.rstrip())))
    return out


def pieces(text, max_tokens):
    """Paragraph spans, with a paragraph longer than the budget cut at whitespace (or anywhere if it has none)."""
    limit = max_tokens * 4
    out = []
    for start, end in paragraphs(text):
        while end - start > limit:
            cut = text.rfind(" ", start + 1, start + limit + 1)
            cut = cut if cut > start else start + limit
            out.append((start, cut))
            start = cut
            while start < end and text[start].isspace():
                start += 1
        out.append((start, end))
    return out


def chunk(text, max_tokens=500, overlap=1):
    if max_tokens < 1 or overlap < 0:
        raise ValueError("max_tokens must be positive and overlap not negative")

    def fits(group):
        return estimate_tokens(text[group[0][0] : group[-1][1]]) <= max_tokens

    chunks, current = [], []
    for piece in pieces(text, max_tokens):
        if current and not fits([*current, piece]):
            chunks.append(current)
            current = current[len(current) - overlap :] if overlap else []
            while current and not fits([*current, piece]):
                current = current[1:]
        current.append(piece)
    if current:
        chunks.append(current)
    return [
        {
            "index": i,
            "start": group[0][0],
            "end": group[-1][1],
            "text": text[group[0][0] : group[-1][1]],
        }
        for i, group in enumerate(chunks)
    ]
