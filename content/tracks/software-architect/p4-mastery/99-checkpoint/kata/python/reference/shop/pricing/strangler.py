from dataclasses import dataclass
from enum import Enum, auto

from shop.pricing.api import Category, PriceRequest, Pricing

CLEAN_COMPARISONS_BEFORE_CUTOVER = 3


class Mode(Enum):
    LEGACY = auto()
    SHADOW = auto()
    MODERN = auto()


@dataclass(frozen=True)
class Mismatch:
    """A shadow run where the modern price differed: `modern` is the price or "error: ..."."""

    request: PriceRequest
    legacy_cents: int
    modern: str


@dataclass
class _ShadowRun:
    compared: int = 0
    clean: bool = True


class StranglerPricing:
    """Routes each category to the legacy engine, to a shadow run of both, or to the modern one.

    A category cuts over only after a clean shadow run.
    """

    def __init__(self, legacy: Pricing, modern: Pricing) -> None:
        self._legacy = legacy
        self._modern = modern
        self._modes = dict.fromkeys(Category, Mode.LEGACY)
        self._runs: dict[Category, _ShadowRun] = {}
        self._mismatches: list[Mismatch] = []

    def mode(self, category: Category) -> Mode:
        return self._modes[category]

    @property
    def mismatches(self) -> list[Mismatch]:
        return list(self._mismatches)

    def route(self, category: Category, mode: Mode) -> None:
        if mode is Mode.MODERN and not self._ready_to_cut_over(category):
            raise RuntimeError(f"{category} needs a clean shadow run first")
        if mode is Mode.SHADOW and self._modes[category] is not Mode.SHADOW:
            self._runs[category] = _ShadowRun()
        self._modes[category] = mode

    def price_cents(self, request: PriceRequest) -> int:
        match self._modes[request.category]:
            case Mode.LEGACY:
                return self._legacy.price_cents(request)
            case Mode.SHADOW:
                return self._shadow(request)
            case Mode.MODERN:
                return self._modern.price_cents(request)

    def _shadow(self, request: PriceRequest) -> int:
        expected = self._legacy.price_cents(request)
        actual = self._modern_result(request)
        run = self._runs[request.category]
        run.compared += 1
        if actual != str(expected):
            run.clean = False
            self._mismatches.append(Mismatch(request, expected, actual))
        return expected

    def _modern_result(self, request: PriceRequest) -> str:
        """The modern answer as text: a modern failure must never fail the customer's request."""
        try:
            return str(self._modern.price_cents(request))
        except Exception as error:
            return f"error: {error}"

    def _ready_to_cut_over(self, category: Category) -> bool:
        if self._modes[category] is not Mode.SHADOW:
            return False
        run = self._runs[category]
        return run.clean and run.compared >= CLEAN_COMPARISONS_BEFORE_CUTOVER
