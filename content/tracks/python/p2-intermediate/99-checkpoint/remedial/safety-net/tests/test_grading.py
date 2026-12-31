import pytest
from safety import SettingsError, fallback, override, read_port


def test_only_the_chosen_errors_are_replaced():
    @fallback(None, on=(ValueError, KeyError))
    def fail(error):
        raise error

    assert fail(ValueError()) is None
    assert fail(KeyError()) is None
    with pytest.raises(ZeroDivisionError):
        fail(ZeroDivisionError())


def test_every_argument_reaches_the_function():
    @fallback(0)
    def area(width, *, height=1):
        return width * height

    assert area(3, height=4) == 12


def test_a_falsy_result_is_not_an_error():
    @fallback("default")
    def nothing():
        return None

    assert nothing() is None


def test_the_function_keeps_its_name_and_docstring():
    @fallback(0)
    def parse():
        """Parse it."""

    assert parse.__name__ == "parse"
    assert parse.__doc__ == "Parse it."


def test_override_sets_and_restores():
    settings = {"debug": False}
    with override(settings, "debug", True) as inside:
        assert inside is settings
        assert settings == {"debug": True}
    assert settings == {"debug": False}


def test_override_removes_a_key_that_was_not_there():
    settings = {}
    with override(settings, "debug", True):
        assert settings == {"debug": True}
    assert settings == {}


def test_override_restores_a_value_of_none():
    settings = {"user": None}
    with override(settings, "user", "ada"):
        pass
    assert settings == {"user": None}


def test_override_restores_after_an_error_and_lets_it_through():
    settings = {"debug": False}
    with pytest.raises(RuntimeError), override(settings, "debug", True):
        raise RuntimeError
    assert settings == {"debug": False}


def test_a_good_port():
    assert read_port({"port": "8080"}) == 8080


@pytest.mark.parametrize(("settings", "cause"), [({}, KeyError), ({"port": "http"}, ValueError)])
def test_a_bad_port_is_chained_to_its_cause(settings, cause):
    with pytest.raises(SettingsError) as caught:
        read_port(settings)
    assert isinstance(caught.value.__cause__, cause)
