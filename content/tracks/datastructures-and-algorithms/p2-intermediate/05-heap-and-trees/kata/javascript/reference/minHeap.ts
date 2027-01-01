/** Negative when a comes first, positive when b does, as for `sort`. */
export type Compare<T> = (a: T, b: T) => number;

/** A binary min-heap stored in an array. */
export class MinHeap<T> {
  private items: T[] = [];
  private readonly compare: Compare<T>;

  constructor(compare: Compare<T>) {
    this.compare = compare;
  }

  /** A heap of all the items, built bottom-up in O(n). */
  static heapify<T>(items: Iterable<T>, compare: Compare<T>): MinHeap<T> {
    const heap = new MinHeap(compare);
    heap.items = [...items];
    for (let i = Math.floor(heap.size / 2) - 1; i >= 0; i--) {
      heap.siftDown(i);
    }
    return heap;
  }

  get size(): number {
    return this.items.length;
  }

  add(item: T): void {
    const { items } = this;
    let i = items.length;
    items.push(item);
    while (i > 0) {
      const parent = (i - 1) >>> 1;
      if (this.compare(item, items[parent]!) >= 0) {
        break;
      }
      items[i] = items[parent]!;
      i = parent;
    }
    items[i] = item;
  }

  /** The smallest item, or undefined when the heap is empty. */
  peek(): T | undefined {
    return this.items[0];
  }

  /** Removes and returns the smallest item, or undefined when the heap is empty. */
  poll(): T | undefined {
    const top = this.items[0];
    const last = this.items.pop();
    if (this.items.length > 0) {
      this.items[0] = last!;
      this.siftDown(0);
    }
    return top;
  }

  private siftDown(i: number): void {
    const { items, compare } = this;
    const item = items[i]!;
    while (true) {
      let child = 2 * i + 1;
      if (child >= items.length) {
        break;
      }
      if (child + 1 < items.length && compare(items[child + 1]!, items[child]!) < 0) {
        child++;
      }
      if (compare(items[child]!, item) >= 0) {
        break;
      }
      items[i] = items[child]!;
      i = child;
    }
    items[i] = item;
  }
}
