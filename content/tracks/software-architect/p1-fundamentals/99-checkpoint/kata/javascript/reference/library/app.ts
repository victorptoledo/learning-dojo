import { InMemoryBooks } from "./adapters/inMemoryBooks.ts";
import { InMemoryLoans } from "./adapters/inMemoryLoans.ts";
import { BorrowBook } from "./application/borrowBook.ts";
import { ReturnBook } from "./application/returnBook.ts";
import type { Today } from "./domain/dates.ts";
import type { Notifier } from "./domain/ports.ts";

/** The wired library. Do not change it. */
export interface Library {
  readonly borrowBook: BorrowBook;
  readonly returnBook: ReturnBook;
  readonly books: InMemoryBooks;
}

/** The composition root: the one place that knows the adapters. */
export function createLibrary(today: Today, notifier: Notifier): Library {
  const books = new InMemoryBooks();
  const loans = new InMemoryLoans();
  return {
    borrowBook: new BorrowBook(books, loans, notifier, today),
    returnBook: new ReturnBook(loans, notifier, today),
    books,
  };
}
