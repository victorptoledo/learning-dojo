"""Answer questions over a long document: chunk, retrieve, extract, merge with citations, and judge. See README.md."""

import math


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


def paragraphs(text):
    raise NotImplementedError("todo: write paragraphs")


def pieces(text, max_tokens):
    raise NotImplementedError("todo: write pieces")


def chunk(text, max_tokens=500, overlap=1):
    raise NotImplementedError("todo: write chunk")
