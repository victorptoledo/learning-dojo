"""Fixtures shared by every stage: a replica in a temporary folder and a reader that sees only committed rows."""

import sqlite3

import pytest

from cdc import Replica


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "replica.db"


@pytest.fixture
def replica(db_path):
    opened = Replica(str(db_path))
    yield opened
    opened.close()


@pytest.fixture
def rows(db_path):
    """The replica's customers as another connection sees them: (id, name, email, city), by id."""

    def read(columns=("name", "email", "city")):
        select = ", ".join(["id", *columns])
        with sqlite3.connect(db_path) as reader:
            return [tuple(row) for row in reader.execute(f"SELECT {select} FROM customers ORDER BY id")]

    return read
