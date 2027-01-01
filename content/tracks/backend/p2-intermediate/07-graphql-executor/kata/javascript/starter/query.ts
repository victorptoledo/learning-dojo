/** A parsed query and its result. Written for you. */

export type Args = Readonly<Record<string, number | string>>;

/** One field of a query: `alias: name(args) { selection }`. */
export interface Field {
  readonly name: string;
  readonly args: Args;
  readonly selection: readonly Field[];
  readonly alias: string | undefined;
}

/** `select("books", ["title"], { first: 2 })` is `books(first: 2) { title }`. */
export function select(
  name: string,
  selection: readonly (Field | string)[] = [],
  args: Args = {},
  alias?: string,
): Field {
  return { name, args, selection: selection.map((s) => (typeof s === "string" ? select(s) : s)), alias };
}

/** The key of a field in the response: its alias, or its name. */
export function responseKey({ alias, name }: Field): string {
  return alias ?? name;
}

/** A message and the response keys that lead to it. */
export interface GraphQLError {
  readonly message: string;
  readonly path: readonly string[];
}

export type JsonObject = Record<string, unknown>;

/** `data` is null when the query is invalid. */
export interface Result {
  readonly data: JsonObject | null;
  readonly errors: readonly GraphQLError[];
}
