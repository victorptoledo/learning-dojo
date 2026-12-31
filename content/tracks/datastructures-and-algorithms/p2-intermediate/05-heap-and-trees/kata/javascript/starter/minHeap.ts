/** Negative when a comes first, positive when b does, as for `sort`. */
export type Compare<T> = (a: T, b: T) => number;

/** A binary min-heap stored in an array. */
export class MinHeap<T> {
  constructor(compare: Compare<T>) {
    throw new Error("todo min heap");
  }

  /** A heap of all the items, built bottom-up in O(n). */
  static heapify<T>(items: Iterable<T>, compare: Compare<T>): MinHeap<T> {
    throw new Error("todo heapify");
  }

  get size(): number {
    throw new Error("todo size");
  }

  add(item: T): void {
    throw new Error("todo add");
  }

  /** The smallest item, or undefined when the heap is empty. */
  peek(): T | undefined {
    throw new Error("todo peek");
  }

  /** Removes and returns the smallest item, or undefined when the heap is empty. */
  poll(): T | undefined {
    throw new Error("todo poll");
  }
}
