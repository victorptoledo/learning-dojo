import { MinHeap } from "./minHeap.ts";

/** The k largest values, largest first. */
export function largest(values: readonly number[], k: number): number[] {
  if (k <= 0) {
    return [];
  }
  const heap = new MinHeap<number>((a, b) => a - b); // the k largest so far
  for (const value of values) {
    if (heap.size < k) {
      heap.add(value);
    } else if (value > heap.peek()!) { // it beats the smallest of the k
      heap.poll();
      heap.add(value);
    }
  }
  return Array.from({ length: heap.size }, () => heap.poll()!).reverse();
}

/** All the values of the sorted arrays in one sorted array. */
export function mergeSorted(arrays: readonly (readonly number[])[]): number[] {
  const cursors = arrays
    .filter((array) => array.length > 0)
    .map((array) => ({ array, index: 0, value: array[0]! }));
  const heap = MinHeap.heapify(cursors, (a, b) => a.value - b.value);
  const merged: number[] = [];
  for (let cursor = heap.poll(); cursor; cursor = heap.poll()) {
    merged.push(cursor.value);
    const index = cursor.index + 1;
    if (index < cursor.array.length) {
      heap.add({ array: cursor.array, index, value: cursor.array[index]! });
    }
  }
  return merged;
}
