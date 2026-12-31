import { InMemoryBooks } from "./adapters/inMemoryBooks.ts";
import { BorrowBook } from "./application/borrowBook.ts";
import { ReturnBook } from "./application/returnBook.ts";

/** The wired library. Do not change it. */
export interface Library {
  readonly borrowBook: BorrowBook;
  readonly returnBook: ReturnBook;
  readonly books: InMemoryBooks;
}

/** The composition root: the one place that knows the adapters. */
export function createLibrary(): Library {
  const books = new InMemoryBooks();
  return { borrowBook: new BorrowBook(books), returnBook: new ReturnBook(), books };
}
