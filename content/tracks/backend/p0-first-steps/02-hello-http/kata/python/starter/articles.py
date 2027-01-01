"""Two articles to start with, kept in memory. Written for you."""

from pydantic import BaseModel, ConfigDict


class ArticleUpdate(BaseModel):
    """What a client sends to change an article."""

    title: str
    body: str


class Article(BaseModel):
    """An article; `version` grows by one on every change."""

    model_config = ConfigDict(frozen=True)

    id: int
    title: str
    body: str
    version: int


class ArticleStore:
    def __init__(self) -> None:
        first = Article(
            id=1, title="Hello, HTTP", body="Methods, status codes and headers.", version=1
        )
        second = Article(id=2, title="Caching", body="ETag and Cache-Control.", version=1)
        self._articles = {1: first, 2: second}

    def find(self, id: int) -> Article | None:
        return self._articles.get(id)

    def update(self, current: Article, update: ArticleUpdate) -> Article:
        """Saves a new version of the article and returns it."""
        changed = Article(
            id=current.id, title=update.title, body=update.body, version=current.version + 1
        )
        self._articles[current.id] = changed
        return changed
