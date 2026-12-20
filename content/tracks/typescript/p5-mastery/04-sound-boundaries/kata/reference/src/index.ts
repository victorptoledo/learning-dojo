// Sound boundaries: types that keep their promises where the checker alone would not.

/** Produces values. Covariant: a Source<Dog> is a Source<Animal>. */
export interface Source<out T> {
  next(): T | undefined;
}

/** Consumes values. Contravariant: a Sink<Animal> can stand in for a Sink<Dog>, never the reverse. */
export interface Sink<in T> {
  put: (value: T) => void;
}

export function fromArray<T>(items: readonly T[]): Source<T> {
  let index = 0;
  return {
    next: () => (index < items.length ? items[index++] : undefined),
  };
}

export function collect<T>(): Sink<T> & { readonly items: readonly T[] } {
  const items: T[] = [];
  return {
    items,
    put: (value: T) => {
      items.push(value);
    },
  };
}

/** Moves every value from `from` to `to` and returns how many it moved. */
export function drain<T>(from: Source<T>, to: Sink<T>): number {
  let moved = 0;
  for (let value = from.next(); value !== undefined; value = from.next()) {
    to.put(value);
    moved++;
  }
  return moved;
}

/** Parses JSON and lets a value out only once the guard accepted it. */
export function parseJson<T>(text: string, guard: (value: unknown) => value is T): T {
  let value: unknown;
  try {
    value = JSON.parse(text);
  } catch {
    throw new TypeError("invalid JSON");
  }
  if (!guard(value)) {
    throw new TypeError("unexpected shape");
  }
  return value;
}

/** A guard for arrays whose every element passes `element`. */
export function isArrayOf<T>(element: (value: unknown) => value is T): (value: unknown) => value is T[] {
  return (value: unknown): value is T[] => Array.isArray(value) && value.every((item) => element(item));
}

export type Shape =
  | { readonly kind: "circle"; readonly radius: number }
  | { readonly kind: "square"; readonly side: number }
  | { readonly kind: "rect"; readonly width: number; readonly height: number };

/** Fails to compile when a case is missing, and fails loudly at run time on data from outside. */
export function assertNever(value: never): never {
  throw new Error(`unexpected value: ${JSON.stringify(value)}`);
}

export function area(shape: Shape): number {
  switch (shape.kind) {
    case "circle":
      return Math.PI * shape.radius ** 2;
    case "square":
      return shape.side ** 2;
    case "rect":
      return shape.width * shape.height;
    default:
      return assertNever(shape);
  }
}

/** The element at `index` (negative counts from the end), or undefined: never a lie. */
export function at<T>(items: readonly T[], index: number): T | undefined {
  const position = index < 0 ? items.length + index : index;
  return Number.isInteger(position) && position >= 0 && position < items.length ? items[position] : undefined;
}
