from dataclasses import dataclass


@dataclass(frozen=True)
class RatchetResult:
    """What a ratchet run found. Do not change it."""

    new_violations: list[str]
    fixed: list[str]

    @property
    def passes(self) -> bool:
        return not self.new_violations
