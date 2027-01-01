from enum import Enum, auto


class Check(Enum):
    """The outcome of checking a signed URL, in the order the checks are made."""

    OK = auto()
    MALFORMED = auto()
    BAD_SIGNATURE = auto()
    EXPIRED = auto()
    WRONG_PERMISSION = auto()
    TOO_LARGE = auto()
