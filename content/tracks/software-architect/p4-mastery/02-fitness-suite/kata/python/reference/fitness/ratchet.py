from fitness.ratchet_result import RatchetResult


def ratchet(baseline: set[str], current: set[str]) -> RatchetResult:
    """Lets known violations stay, and fails on new ones."""
    return RatchetResult(sorted(current - baseline), sorted(baseline - current))
