import pytest
from executor import Executor
from library import library
from query import GraphQLError, Result, field
from store import InMemoryStore


@pytest.fixture
def store():
    return library()


@pytest.fixture
def run(store):
    return lambda *query, max_depth=10: Executor(store, max_depth).execute(query)


# Fields, arguments and aliases


def test_books_default_to_the_first_ten(run, store):
    books = run(field("books", "title", "year")).data["books"]
    assert len(books) == 5
    assert books[2] == {"title": "Solaris", "year": 1961}
    assert store.calls == ["books 10"]


def test_ids_are_strings_and_keys_follow_the_selection(run):
    [book] = run(field("books", "year", "id", "title", first=1)).data["books"]
    assert list(book.items()) == [("year", 1968), ("id", "10"), ("title", "A Wizard of Earthsea")]


def test_aliases_rename_the_keys(run):
    result = run(field("books", field("title").aliased("name"), first=1).aliased("top"))
    assert result.data == {"top": [{"name": "A Wizard of Earthsea"}]}


def test_root_fields_run_in_order(run, store):
    result = run(field("author", "name", id="2"), field("books", "id", first=1))
    assert list(result.data) == ["author", "books"]
    assert store.calls == ["authors_by_ids [2]", "books 1"]


# Batching


def test_the_authors_of_a_list_load_in_one_call(run, store):
    books = run(field("books", "title", field("author", "name"))).data["books"]
    assert books[2] == {"title": "Solaris", "author": {"name": "Stanisław Lem"}}
    assert store.calls == ["books 10", "authors_by_ids [1, 2, 9]"]


def test_a_missing_author_is_none_without_an_error(run):
    result = run(field("books", "title", field("author", "name")))
    assert result.data["books"][4] == {"title": "A Lost Book", "author": None}
    assert result.errors == []


def test_every_level_is_one_call(run, store):
    author = field("author", field("books", "title", field("author", "country")))
    books = run(field("books", author, first=3)).data["books"]
    lem = {"country": "PL"}
    solaris, cyberiad = (
        {"title": "Solaris", "author": lem},
        {"title": "The Cyberiad", "author": lem},
    )
    assert books[2] == {"author": {"books": [solaris, cyberiad]}}
    assert [book["title"] for book in books[0]["author"]["books"]] == [
        "A Wizard of Earthsea",
        "The Left Hand of Darkness",
    ]
    assert store.calls == [
        "books 3",
        "authors_by_ids [1, 2]",
        "books_by_author_ids [1, 2]",
        "authors_by_ids [1, 2]",
    ]


def test_an_empty_level_makes_no_call():
    empty = InMemoryStore([], [])
    result = Executor(empty, 5).execute([field("books", field("author", "name"))])
    assert result.data == {"books": []}
    assert empty.calls == ["books 10"]


# Single objects


def test_a_book_by_id_with_its_author(run, store):
    result = run(field("book", "title", field("author", "name", "country"), id="12"))
    author = {"name": "Stanisław Lem", "country": "PL"}
    assert result.data == {"book": {"title": "Solaris", "author": author}}
    assert store.calls == ["books_by_ids [12]", "authors_by_ids [2]"]


def test_an_unknown_id_is_none(run):
    assert run(field("book", "title", id="99")) == Result({"book": None}, [])


def test_an_id_that_is_not_a_number_finds_nothing_without_a_call(run, store):
    assert run(field("author", "name", id="lem")).data == {"author": None}
    assert store.calls == []


def test_an_author_with_no_books_and_no_country(run):
    result = run(field("author", "name", "country", field("books", "title"), id="3"))
    assert result.data == {"author": {"name": "Anonymous", "country": None, "books": []}}


# Field errors


@pytest.mark.parametrize("first", [0, 51])
def test_first_out_of_range_is_a_field_error(run, store, first):
    result = run(
        field("books", "title", first=first).aliased("page"), field("book", "title", id="10")
    )
    assert result.data == {"page": None, "book": {"title": "A Wizard of Earthsea"}}
    assert result.errors == [
        GraphQLError('Argument "first" must be between 1 and 50.', ("page",)),
    ]
    assert store.calls == ["books_by_ids [10]"]


@pytest.mark.parametrize("first", [1, 50])
def test_first_at_the_limits_is_fine(run, first):
    assert run(field("books", "id", first=first)).errors == []


# Validation


def test_an_unknown_field_rejects_the_whole_query(run, store):
    result = run(field("books", "title"), field("books", field("author", "age")).aliased("more"))
    path = ("more", "author", "age")
    assert result == Result(
        None, [GraphQLError('Cannot query field "age" on type "Author".', path)]
    )
    assert store.calls == []


def test_an_unknown_root_field(run):
    message = 'Cannot query field "publishers" on type "Query".'
    assert run(field("publishers", "name")).errors == [GraphQLError(message, ("publishers",))]


def test_objects_need_a_selection_and_scalars_must_not_have_one(run):
    author = 'Field "author" of type "Author" must have a selection of subfields.'
    title = 'Field "title" must not have a selection since type "String" has no subfields.'
    assert run(field("books", "author", field("title", "length"))) == Result(
        None,
        [GraphQLError(author, ("books", "author")), GraphQLError(title, ("books", "title"))],
    )


def test_arguments_are_checked(run):
    assert run(field("book", "title"), field("books", "title", limit=5)) == Result(
        None,
        [
            GraphQLError('Field "book" argument "id" is required.', ("book",)),
            GraphQLError('Unknown argument "limit" on field "Query.books".', ("books",)),
        ],
    )


def test_a_query_deeper_than_the_limit_is_rejected(run, store):
    query = field("books", field("author", field("books", "title")))
    message = "Query depth 4 exceeds the maximum of 3."
    assert run(query, max_depth=3) == Result(None, [GraphQLError(message, ())])
    assert store.calls == []
    assert run(query, max_depth=4).errors == []


def test_every_problem_is_reported_with_the_depth_last(run):
    query = field("books", field("author", field("books", "pages")))
    path = ("books", "author", "books", "pages")
    assert run(query, field("book", "id"), max_depth=2).errors == [
        GraphQLError('Cannot query field "pages" on type "Book".', path),
        GraphQLError('Field "book" argument "id" is required.', ("book",)),
        GraphQLError("Query depth 4 exceeds the maximum of 2.", ()),
    ]
