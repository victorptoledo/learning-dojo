from dataclasses import dataclass


@dataclass(frozen=True)
class PackageMetrics:
    """The metrics of one package. Do not change it."""

    package: str
    afferent: int
    efferent: int
    instability: float
    abstractness: float
    distance: float
