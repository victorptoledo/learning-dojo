"""Moving an AI feature to a new model, safely: data, shadow, experiment, configuration, drift. See README.md."""

import math

ROLES = ("system", "user", "assistant")
MAX_TOKENS = 4096


def count_tokens(text):
    """A rough count, about four characters a token, as most tokenizers give for English."""
    return math.ceil(len(text) / 4)


def check_example(example):
    raise NotImplementedError("todo: write check_example")


def normalize(text):
    raise NotImplementedError("todo: write normalize")


def dedupe(examples):
    raise NotImplementedError("todo: write dedupe")


def split(examples, group_key, eval_share=0.1):
    raise NotImplementedError("todo: write split")


def prepare(examples, group_key, eval_share=0.1):
    raise NotImplementedError("todo: write prepare")
