import { responseKey, type Field, type GraphQLError, type JsonObject, type Result } from "./query.ts";
import type { Author, Book, Store } from "./store.ts";

const SCALARS = new Set(["ID", "String", "Int"]);
const FIELDS = new Map([
  ["Query", new Map([["books", "Book"], ["book", "Book"], ["author", "Author"]])],
  ["Book", new Map([["id", "ID"], ["title", "String"], ["year", "Int"], ["author", "Author"]])],
  ["Author", new Map([["id", "ID"], ["name", "String"], ["country", "String"], ["books", "Book"]])],
]);
/** The arguments of each field, and whether they are required. */
const ARGUMENTS = new Map([
  ["Query.books", new Map([["first", false]])],
  ["Query.book", new Map([["id", true]])],
  ["Query.author", new Map([["id", true]])],
]);

/** A field of a list of objects: its response key, and its value for each object. */
type Column = readonly [key: string, values: readonly unknown[]];

/** Validates and executes queries against the schema in the README, batching every level. */
export class Executor {
  readonly #store: Store;
  readonly #maxDepth: number;

  constructor(store: Store, maxDepth: number) {
    this.#store = store;
    this.#maxDepth = maxDepth;
  }

  /** The data and the field errors, or only errors when the query is not valid. */
  async execute(query: readonly Field[]): Promise<Result> {
    const errors = [...problems("Query", query, [])];
    const actual = depth(query);
    if (actual > this.#maxDepth) {
      errors.push({ message: `Query depth ${actual} exceeds the maximum of ${this.#maxDepth}.`, path: [] });
    }
    if (errors.length > 0) return { data: null, errors };
    const data: JsonObject = {};
    for (const field of query) data[responseKey(field)] = await this.#root(field, errors);
    return { data, errors };
  }

  async #root(field: Field, errors: GraphQLError[]): Promise<unknown> {
    const { name, args, selection } = field;
    if (name === "books") {
      const first = Number(args.first ?? 10);
      if (!(first >= 1 && first <= 50)) {
        errors.push({ message: 'Argument "first" must be between 1 and 50.', path: [responseKey(field)] });
        return null;
      }
      return this.#books(await this.#store.books(first), selection);
    }
    const id = String(args.id);
    if (!/^\d+$/.test(id)) return null;
    const ids = new Set([Number(id)]);
    const [output] =
      name === "book"
        ? await this.#books([...(await this.#store.booksByIds(ids)).values()], selection)
        : await this.#authors([...(await this.#store.authorsByIds(ids)).values()], selection);
    return output ?? null;
  }

  /** One output per book. */
  async #books(books: readonly Book[], selection: readonly Field[]): Promise<JsonObject[]> {
    const columns: Column[] = [];
    for (const field of selection) columns.push([responseKey(field), await this.#bookValues(books, field)]);
    return rows(books.length, columns);
  }

  async #bookValues(books: readonly Book[], field: Field): Promise<readonly unknown[]> {
    switch (field.name) {
      case "id":
        return books.map(({ id }) => String(id));
      case "title":
        return books.map(({ title }) => title);
      case "year":
        return books.map(({ year }) => year);
      default: {
        const ids = new Set(books.map(({ authorId }) => authorId));
        const found = ids.size > 0 ? [...(await this.#store.authorsByIds(ids)).values()] : [];
        const authors = await this.#authors(found, field.selection);
        const byId = new Map(found.map(({ id }, i) => [id, authors[i]]));
        return books.map(({ authorId }) => byId.get(authorId) ?? null);
      }
    }
  }

  /** One output per author. */
  async #authors(authors: readonly Author[], selection: readonly Field[]): Promise<JsonObject[]> {
    const columns: Column[] = [];
    for (const field of selection) columns.push([responseKey(field), await this.#authorValues(authors, field)]);
    return rows(authors.length, columns);
  }

  async #authorValues(authors: readonly Author[], field: Field): Promise<readonly unknown[]> {
    switch (field.name) {
      case "id":
        return authors.map(({ id }) => String(id));
      case "name":
        return authors.map(({ name }) => name);
      case "country":
        return authors.map(({ country }) => country);
      default: {
        const ids = new Set(authors.map(({ id }) => id));
        const found = ids.size > 0 ? [...(await this.#store.booksByAuthorIds(ids)).values()].flat() : [];
        const books = await this.#books(found, field.selection);
        const byAuthor = Map.groupBy(books.keys(), (i) => found[i]?.authorId);
        return authors.map(({ id }) => (byAuthor.get(id) ?? []).map((i) => books[i]));
      }
    }
  }
}

function rows(count: number, columns: readonly Column[]): JsonObject[] {
  return Array.from({ length: count }, (_, row) =>
    Object.fromEntries(columns.map(([key, values]) => [key, values[row]])),
  );
}

function* problems(type: string, selection: readonly Field[], parent: readonly string[]): Generator<GraphQLError> {
  for (const field of selection) {
    const { name, args } = field;
    const path = [...parent, responseKey(field)];
    const fieldType = FIELDS.get(type)?.get(name);
    if (fieldType === undefined) {
      yield { message: `Cannot query field "${name}" on type "${type}".`, path };
      continue;
    }
    const allowed = ARGUMENTS.get(`${type}.${name}`) ?? new Map<string, boolean>();
    for (const argument of Object.keys(args)) {
      if (!allowed.has(argument)) yield { message: `Unknown argument "${argument}" on field "${type}.${name}".`, path };
    }
    for (const [argument, required] of allowed) {
      if (required && !Object.hasOwn(args, argument)) {
        yield { message: `Field "${name}" argument "${argument}" is required.`, path };
      }
    }
    const isScalar = SCALARS.has(fieldType);
    const hasSelection = field.selection.length > 0;
    if (isScalar && hasSelection) {
      const message = `Field "${name}" must not have a selection since type "${fieldType}" has no subfields.`;
      yield { message, path };
    } else if (!isScalar && !hasSelection) {
      yield { message: `Field "${name}" of type "${fieldType}" must have a selection of subfields.`, path };
    } else {
      yield* problems(fieldType, field.selection, path);
    }
  }
}

function depth(selection: readonly Field[]): number {
  return Math.max(0, ...selection.map((field) => 1 + depth(field.selection)));
}
