"""Signs for the doors of the dojo."""

import sys


def door_sign(room: str, *, busy: bool = False) -> str:
    """The text on the door of a room."""
    name = room.strip() or "Room"
    message = "do not disturb" if busy else "come in"
    return f"{name}: {message}"


def main(argv: list[str]) -> int:
    """Print one sign per room in argv; --busy makes them all busy."""
    rooms = [word for word in argv if word != "--busy"]
    for room in rooms:
        print(door_sign(room, busy="--busy" in argv))
    return 0 if rooms else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
