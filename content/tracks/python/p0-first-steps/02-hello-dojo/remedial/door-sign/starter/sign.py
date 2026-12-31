"""Signs for the doors of the dojo."""

import sys


def door_sign(room: str, *, busy: bool = False) -> str:
    """The text on the door of a room."""
    raise NotImplementedError("todo: write door_sign()")


def main(argv: list[str]) -> int:
    """Print one sign per room in argv; --busy makes them all busy."""
    raise NotImplementedError("todo: write main()")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
