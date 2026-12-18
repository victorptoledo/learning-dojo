"""Stage 4 contract: a model registry with evals, a second pair of eyes, promotion and rollback."""

import pytest

from migration import Registry, RegistryError

GOOD = {"accuracy": 0.93, "safety": 0.995}


def registry():
    r = Registry()
    r.register("support-bot", "v1", "ana", GOOD)
    r.register("support-bot", "v2", "ana", {"accuracy": 0.95, "safety": 0.999})
    return r


def test_registering_twice_fails():
    r = registry()
    with pytest.raises(RegistryError):
        r.register("support-bot", "v1", "bob", GOOD)
    assert r.versions[("support-bot", "v1")].state == "draft"


def test_the_owner_cannot_approve():
    r = registry()
    with pytest.raises(RegistryError, match="own"):
        r.approve("support-bot", "v1", "ana")
    r.approve("support-bot", "v1", "bob")
    assert r.versions[("support-bot", "v1")].state == "approved"
    assert r.versions[("support-bot", "v1")].approved_by == "bob"


def test_evals_must_meet_the_bar():
    r = Registry()
    r.register("bot", "v1", "ana", {"accuracy": 0.95, "safety": 0.98})
    with pytest.raises(RegistryError, match="safety must be at least 0.99"):
        r.approve("bot", "v1", "bob")
    r.register("bot", "v2", "ana", {"safety": 1.0})
    with pytest.raises(RegistryError, match="accuracy"):
        r.approve("bot", "v2", "bob")
    lenient = Registry(required={"accuracy": 0.5})
    lenient.register("bot", "v1", "ana", {"accuracy": 0.6})
    lenient.approve("bot", "v1", "bob")


def test_only_approved_models_reach_production():
    r = registry()
    with pytest.raises(RegistryError, match="approve"):
        r.promote("support-bot", "v1", "ops")
    with pytest.raises(RegistryError):
        r.promote("support-bot", "v9", "ops")


def test_one_production_version_at_a_time():
    r = registry()
    r.approve("support-bot", "v1", "bob")
    r.approve("support-bot", "v2", "bob")
    r.promote("support-bot", "v1", "ops")
    r.promote("support-bot", "v2", "ops")
    assert r.production("support-bot").version == "v2"
    assert r.versions[("support-bot", "v1")].state == "retired"
    assert r.production("other") is None


def test_rollback_restores_the_previous_version():
    r = registry()
    r.approve("support-bot", "v1", "bob")
    r.approve("support-bot", "v2", "bob")
    with pytest.raises(RegistryError):
        r.rollback("support-bot", "ops")
    r.promote("support-bot", "v1", "ops")
    with pytest.raises(RegistryError):
        r.rollback("support-bot", "ops")
    r.promote("support-bot", "v2", "ops")
    r.rollback("support-bot", "ops")
    assert r.production("support-bot").version == "v1"
    assert r.versions[("support-bot", "v2")].state == "retired"
    r.rollback("support-bot", "ops")
    assert r.production("support-bot").version == "v2"


def test_everything_is_audited():
    r = registry()
    r.approve("support-bot", "v1", "bob")
    r.promote("support-bot", "v1", "ops")
    assert r.audit == [
        ("register", "support-bot", "v1", "ana"),
        ("register", "support-bot", "v2", "ana"),
        ("approve", "support-bot", "v1", "bob"),
        ("promote", "support-bot", "v1", "ops"),
    ]
