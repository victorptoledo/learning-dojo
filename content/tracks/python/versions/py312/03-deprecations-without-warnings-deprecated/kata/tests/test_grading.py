import ast
import warnings
from pathlib import Path

import pytest

from api import Client, LegacyClient, fetch_user, get_user
from deprecation import deprecated


def test_function_warns_with_the_message_and_returns_the_result():
    with pytest.warns(DeprecationWarning, match="fetch_user is deprecated, use get_user"):
        assert fetch_user(3) == get_user(3)


def test_the_warning_points_at_the_caller():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fetch_user(1)
    assert len(caught) == 1
    assert caught[0].filename == __file__, "use stacklevel so the warning names the caller's line"


def test_metadata_is_kept():
    assert fetch_user.__name__ == "fetch_user"
    assert fetch_user.__doc__ == "Return the user with this id (old name)."
    assert fetch_user.__wrapped__.__name__ == "fetch_user"
    assert fetch_user.__deprecated__ == "fetch_user is deprecated, use get_user"


def test_arguments_pass_through():
    @deprecated("old")
    def join(*parts: str, sep: str = "-") -> str:
        return sep.join(parts)

    with pytest.warns(DeprecationWarning):
        assert join("a", "b", sep="+") == "a+b"


def test_class_warns_on_creation_and_stays_the_same_class():
    with pytest.warns(DeprecationWarning, match="use Client"):
        client = LegacyClient("https://example.test")
    assert client.base_url == "https://example.test"
    assert isinstance(client, LegacyClient)
    assert isinstance(client, Client)
    assert LegacyClient.__deprecated__ == "LegacyClient is deprecated, use Client"
    assert LegacyClient.__doc__ == "The old client, kept for compatibility."


def test_class_warning_points_at_the_caller():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        LegacyClient("x")
    assert len(caught) == 1
    assert caught[0].filename == __file__


def test_subclasses_warn_too():
    class Newer(LegacyClient):
        pass

    with pytest.warns(DeprecationWarning):
        Newer("x")


def test_category_can_be_changed_or_silenced():
    @deprecated("soon", category=FutureWarning)
    def soon() -> int:
        return 1

    @deprecated("quiet", category=None)
    def quiet() -> int:
        return 2

    with pytest.warns(FutureWarning, match="soon"):
        assert soon() == 1
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert quiet() == 2
    assert quiet.__deprecated__ == "quiet"


def test_structure_no_warnings_deprecated_and_pep695_paramspec():
    tree = ast.parse(Path("deprecation.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        uses_new_api = (
            (isinstance(node, ast.Attribute) and node.attr == "deprecated")
            or (isinstance(node, ast.ImportFrom) and node.module in ("warnings", "typing_extensions")
                and any(alias.name == "deprecated" for alias in node.names))
            or (isinstance(node, ast.Import) and any(alias.name == "typing_extensions" for alias in node.names))
        )
        assert not uses_new_api, "warnings.deprecated is Python 3.13: write the decorator yourself"
    assert any(
        isinstance(param, ast.ParamSpec)
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        for param in node.type_params
    ), "declare the ParamSpec with the 3.12 syntax: def decorate[**P, R](...)"
