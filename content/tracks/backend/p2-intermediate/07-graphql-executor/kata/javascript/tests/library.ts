import { InMemoryStore } from "../store.ts";

/** The library the tests query. */
export function library(): InMemoryStore {
  return new InMemoryStore(
    [
      { id: 10, title: "A Wizard of Earthsea", year: 1968, authorId: 1 },
      { id: 11, title: "The Left Hand of Darkness", year: 1969, authorId: 1 },
      { id: 12, title: "Solaris", year: 1961, authorId: 2 },
      { id: 13, title: "The Cyberiad", year: 1965, authorId: 2 },
      { id: 14, title: "A Lost Book", year: 1900, authorId: 9 },
    ],
    [
      { id: 1, name: "Ursula K. Le Guin", country: "US" },
      { id: 2, name: "Stanisław Lem", country: "PL" },
      { id: 3, name: "Anonymous", country: null },
    ],
  );
}
