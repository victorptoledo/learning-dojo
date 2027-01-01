/** The data behind the schema. Written for you. */

export interface Author {
  readonly id: number;
  readonly name: string;
  readonly country: string | null;
}

export interface Book {
  readonly id: number;
  readonly title: string;
  readonly year: number;
  readonly authorId: number;
}

/**
 * Every method is one round trip to the database. Ids that do not exist, and authors without
 * books, are not in the answer.
 */
export interface Store {
  books(first: number): Promise<Book[]>;
  booksByIds(ids: ReadonlySet<number>): Promise<Map<number, Book>>;
  authorsByIds(ids: ReadonlySet<number>): Promise<Map<number, Author>>;
  booksByAuthorIds(ids: ReadonlySet<number>): Promise<Map<number, Book[]>>;
}

/** Records every call in `calls`, such as "authorsByIds 1,2". */
export class InMemoryStore implements Store {
  readonly calls: string[] = [];
  readonly #books: readonly Book[];
  readonly #authors: readonly Author[];

  constructor(books: readonly Book[], authors: readonly Author[]) {
    this.#books = books.toSorted((a, b) => a.id - b.id);
    this.#authors = authors;
  }

  async books(first: number): Promise<Book[]> {
    this.calls.push(`books ${first}`);
    return this.#books.slice(0, first);
  }

  async booksByIds(ids: ReadonlySet<number>): Promise<Map<number, Book>> {
    this.#record("booksByIds", ids);
    return new Map(this.#books.filter(({ id }) => ids.has(id)).map((book) => [book.id, book]));
  }

  async authorsByIds(ids: ReadonlySet<number>): Promise<Map<number, Author>> {
    this.#record("authorsByIds", ids);
    return new Map(this.#authors.filter(({ id }) => ids.has(id)).map((author) => [author.id, author]));
  }

  async booksByAuthorIds(ids: ReadonlySet<number>): Promise<Map<number, Book[]>> {
    this.#record("booksByAuthorIds", ids);
    return Map.groupBy(
      this.#books.filter(({ authorId }) => ids.has(authorId)),
      ({ authorId }) => authorId,
    );
  }

  #record(method: string, ids: ReadonlySet<number>): void {
    this.calls.push(`${method} ${[...ids].sort((a, b) => a - b)}`);
  }
}
