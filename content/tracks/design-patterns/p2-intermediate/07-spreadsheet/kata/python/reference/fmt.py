"""Given: how a value is written in a report. Whole numbers have no decimals."""


def format_number(value: float) -> str:
    if value == int(value) and abs(value) < 1e15:
        return str(int(value))
    return repr(value)
