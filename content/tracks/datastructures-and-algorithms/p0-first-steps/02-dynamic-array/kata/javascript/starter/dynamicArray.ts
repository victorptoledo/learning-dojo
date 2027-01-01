/** A growable array over a block of slots: doubles when full, halves at a quarter full. */
export class DynamicArray<T> implements Iterable<T> {
  /** The number of elements. */
  get size(): number {
    throw new Error("todo size");
  }

  /** The number of slots, used or not. */
  get capacity(): number {
    throw new Error("todo capacity");
  }

  [Symbol.iterator](): Iterator<T> {
    throw new Error("todo iteration");
  }

  get(index: number): T {
    throw new Error("todo get");
  }

  /** Replaces an element and returns the old value. */
  set(index: number, value: T): T {
    throw new Error("todo set");
  }

  /** Adds a value at the end. */
  add(value: T): void {
    throw new Error("todo add");
  }

  /** Adds a value before the element at index, and shifts the rest right. */
  insert(index: number, value: T): void {
    throw new Error("todo insert");
  }

  /** Removes and returns the element at index, and shifts the rest left. */
  removeAt(index: number): T {
    throw new Error("todo remove at");
  }

  /** Removes and returns the last element. */
  removeLast(): T {
    throw new Error("todo remove last");
  }
}
