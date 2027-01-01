import pytest
from shop.pricing.api import Category, PriceRequest
from shop.pricing.strangler import Mismatch, Mode, StranglerPricing

BOOKS, ELECTRONICS, GROCERY = Category.BOOKS, Category.ELECTRONICS, Category.GROCERY


class Fake:
    """A pricing that remembers what it was asked."""

    def __init__(self, answer=lambda request: request.unit_price_cents * request.quantity) -> None:
        self._answer = answer
        self.asked: list[PriceRequest] = []

    def price_cents(self, request: PriceRequest) -> int:
        self.asked.append(request)
        return self._answer(request)


def failing(error: Exception) -> Fake:
    def answer(request: PriceRequest) -> int:
        raise error

    return Fake(answer)


def one(unit: int, category: Category = BOOKS) -> PriceRequest:
    return PriceRequest(category, unit, 1, member=False)


def ask(pricing: StranglerPricing, units: range, category: Category = BOOKS) -> None:
    for unit in units:
        pricing.price_cents(one(unit, category))


@pytest.fixture
def legacy() -> Fake:
    return Fake()


@pytest.fixture
def modern() -> Fake:
    return Fake()


@pytest.fixture
def pricing(legacy, modern) -> StranglerPricing:
    return StranglerPricing(legacy, modern)


def test_every_category_starts_on_legacy_and_modern_is_never_asked(pricing, legacy, modern):
    assert {pricing.mode(category) for category in Category} == {Mode.LEGACY}
    assert pricing.price_cents(one(500)) == 500
    assert (len(legacy.asked), modern.asked) == (1, [])


def test_a_shadow_run_asks_both_and_answers_with_legacy(legacy):
    wrong = Fake(lambda request: 1)
    pricing = StranglerPricing(legacy, wrong)
    pricing.route(BOOKS, Mode.SHADOW)
    assert pricing.price_cents(one(700)) == 700
    assert wrong.asked == [one(700)]
    assert pricing.mismatches == [Mismatch(one(700), 700, "1")]


def test_a_matching_shadow_run_logs_nothing(pricing, modern):
    pricing.route(BOOKS, Mode.SHADOW)
    assert pricing.price_cents(one(700)) == 700
    assert pricing.mismatches == []
    assert len(modern.asked) == 1


def test_a_failing_modern_never_fails_the_customer(legacy):
    pricing = StranglerPricing(legacy, failing(LookupError("rule missing")))
    pricing.route(GROCERY, Mode.SHADOW)
    assert pricing.price_cents(one(500, GROCERY)) == 500
    assert pricing.mismatches == [Mismatch(one(500, GROCERY), 500, "error: rule missing")]


def test_a_failing_legacy_still_fails_and_modern_is_not_asked(modern):
    pricing = StranglerPricing(failing(ValueError("bad line")), modern)
    pricing.route(BOOKS, Mode.SHADOW)
    with pytest.raises(ValueError, match="bad line"):
        pricing.price_cents(one(1))
    assert modern.asked == []
    assert pricing.mismatches == []


def test_routes_are_per_category(pricing, modern):
    pricing.route(ELECTRONICS, Mode.SHADOW)
    pricing.price_cents(one(10))
    assert modern.asked == [], "books are still legacy only"
    assert pricing.mode(BOOKS) is Mode.LEGACY
    assert pricing.mode(ELECTRONICS) is Mode.SHADOW


def test_cutting_over_needs_three_clean_comparisons(pricing):
    with pytest.raises(RuntimeError, match="^books needs a clean shadow run first$"):
        pricing.route(BOOKS, Mode.MODERN)
    pricing.route(BOOKS, Mode.SHADOW)
    ask(pricing, range(2))
    with pytest.raises(RuntimeError):
        pricing.route(BOOKS, Mode.MODERN)
    assert pricing.mode(BOOKS) is Mode.SHADOW, "a refused cut-over changes nothing"
    ask(pricing, range(1))
    pricing.route(BOOKS, Mode.MODERN)
    assert pricing.mode(BOOKS) is Mode.MODERN


def test_the_comparisons_of_other_categories_do_not_count(pricing):
    pricing.route(BOOKS, Mode.SHADOW)
    pricing.route(GROCERY, Mode.SHADOW)
    ask(pricing, range(5), GROCERY)
    with pytest.raises(RuntimeError):
        pricing.route(BOOKS, Mode.MODERN)


def test_a_mismatch_blocks_the_cut_over_until_a_new_shadow_run(legacy):
    flaky = Fake(lambda request: 0 if request.unit_price_cents == 101 else request.unit_price_cents)
    pricing = StranglerPricing(legacy, flaky)
    pricing.route(BOOKS, Mode.SHADOW)
    ask(pricing, range(100, 106))
    with pytest.raises(RuntimeError):
        pricing.route(BOOKS, Mode.MODERN)
    pricing.route(BOOKS, Mode.SHADOW)
    ask(pricing, range(102, 105))
    with pytest.raises(RuntimeError):  # staying in shadow does not forget the mismatch
        pricing.route(BOOKS, Mode.MODERN)
    pricing.route(BOOKS, Mode.LEGACY)
    pricing.route(BOOKS, Mode.SHADOW)
    ask(pricing, range(102, 105))
    pricing.route(BOOKS, Mode.MODERN)
    assert len(pricing.mismatches) == 1, "the log keeps the history"


def test_after_the_cut_over_only_modern_answers_and_rollback_is_always_allowed(pricing, legacy):
    pricing.route(BOOKS, Mode.SHADOW)
    ask(pricing, range(3))
    pricing.route(BOOKS, Mode.MODERN)
    calls = len(legacy.asked)
    assert pricing.price_cents(one(42)) == 42
    assert len(legacy.asked) == calls, "legacy is not asked any more"
    pricing.route(BOOKS, Mode.LEGACY)
    assert pricing.mode(BOOKS) is Mode.LEGACY
    with pytest.raises(RuntimeError):  # after a rollback, cutting over needs a new shadow run
        pricing.route(BOOKS, Mode.MODERN)


def test_the_mismatch_log_cannot_be_changed_from_outside(legacy):
    pricing = StranglerPricing(legacy, Fake(lambda request: 1))
    pricing.route(BOOKS, Mode.SHADOW)
    pricing.price_cents(one(5))
    if hasattr(pricing.mismatches, "clear"):
        pricing.mismatches.clear()
    assert len(pricing.mismatches) == 1
