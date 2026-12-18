"""Stage 4 contract: everything that shapes the output is pinned, fingerprinted and diffed."""

import copy

import pytest

from migration import ConfigStore, check_bundle, diff, fingerprint

BUNDLE = {
    "model": "acme-8b-v1.2",
    "prompt": "support@2.1.0",
    "temperature": 0.2,
    "retrieval": {"top_k": 5, "index": "kb@2026-12-01"},
}


def changed(**updates):
    bundle = copy.deepcopy(BUNDLE)
    for path, value in updates.items():
        target = bundle
        *parents, last = path.split("__")
        for p in parents:
            target = target[p]
        target[last] = value
    return bundle


def test_a_pinned_bundle_passes():
    assert check_bundle(BUNDLE) == []
    assert check_bundle(changed(model="hosted-large-20260115")) == []


def test_aliases_and_loose_values_are_refused():
    assert check_bundle(changed(model="acme-8b-latest", prompt="support", temperature=3,
                                retrieval__top_k=0, retrieval__index="kb")) == [
        "model: 'acme-8b-latest' is not a pinned version",
        "prompt: 'support' is not name@x.y.z",
        "temperature: 3 is not between 0 and 2",
        "retrieval.top_k: 0 is not between 1 and 50",
        "retrieval.index: 'kb' is not name@YYYY-MM-DD",
    ]
    assert check_bundle({}) == [
        "model: None is not a pinned version",
        "prompt: None is not name@x.y.z",
        "temperature: None is not between 0 and 2",
        "retrieval: missing",
    ]
    assert check_bundle(changed(temperature=True)) == ["temperature: True is not between 0 and 2"]


def test_the_fingerprint_ignores_key_order_only():
    assert fingerprint(BUNDLE) == "09093a250531"
    reordered = {"retrieval": {"index": "kb@2026-12-01", "top_k": 5}, "temperature": 0.2,
                 "prompt": "support@2.1.0", "model": "acme-8b-v1.2"}
    assert fingerprint(reordered) == fingerprint(BUNDLE)
    assert fingerprint(changed(retrieval__top_k=6)) != fingerprint(BUNDLE)


def test_the_diff_names_each_changed_path():
    new = changed(model="acme-8b-v1.3", retrieval__top_k=8)
    new["max_tokens"] = 800
    assert diff(BUNDLE, new) == [
        "max_tokens: (missing) -> 800",
        "model: 'acme-8b-v1.2' -> 'acme-8b-v1.3'",
        "retrieval.top_k: 5 -> 8",
    ]
    assert diff(BUNDLE, BUNDLE) == []


def test_the_store_answers_what_changed():
    store = ConfigStore()
    first = store.publish(BUNDLE, "ana")
    assert store.publish(copy.deepcopy(BUNDLE), "ana") == first
    second = store.publish(changed(prompt="support@2.2.0"), "bruno")
    assert store.live() == second
    assert store.history == [(first, "ana"), (second, "bruno")]
    assert store.what_changed(first, second) == ["prompt: 'support@2.1.0' -> 'support@2.2.0'"]
    with pytest.raises(ValueError, match="model: 'x-latest' is not a pinned version"):
        store.publish(changed(model="x-latest"), "ana")
    assert store.live() == second
    with pytest.raises(KeyError):
        store.what_changed(first, "nope")


def test_the_store_keeps_its_own_copy():
    store = ConfigStore()
    bundle = copy.deepcopy(BUNDLE)
    fp = store.publish(bundle, "ana")
    bundle["retrieval"]["top_k"] = 50
    assert store.what_changed(fp, fp) == []
    assert store.bundles[fp]["retrieval"]["top_k"] == 5
