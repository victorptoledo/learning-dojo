import pytest

from api import fetch_user


def test_fetch_user_warns_and_still_works():
    with pytest.warns(DeprecationWarning, match="use get_user"):
        assert fetch_user(7)["id"] == 7
