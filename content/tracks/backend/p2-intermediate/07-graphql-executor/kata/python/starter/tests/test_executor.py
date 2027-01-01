from executor import Executor
from library import library
from query import Result, field


def test_lists_book_titles():
    store = library()
    result = Executor(store, 5).execute([field("books", "title", first=2)])
    titles = [{"title": "A Wizard of Earthsea"}, {"title": "The Left Hand of Darkness"}]
    assert result == Result({"books": titles}, [])
    assert store.calls == ["books 2"]
