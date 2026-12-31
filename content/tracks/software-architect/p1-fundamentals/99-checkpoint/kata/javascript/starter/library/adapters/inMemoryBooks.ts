import type { Book } from "../domain/loan.ts";

/** Driven adapter: the catalogue, in memory. */
export class InMemoryBooks {
  readonly #books = new Map<string, Book>();

  add(book: Book): void {
    this.#books.set(book.isbn, book);
  }

  find(isbn: string): Book | undefined {
    return this.#books.get(isbn);
  }
}
