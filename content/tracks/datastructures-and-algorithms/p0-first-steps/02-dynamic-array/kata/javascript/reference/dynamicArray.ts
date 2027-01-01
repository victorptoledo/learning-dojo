const MIN_CAPACITY = 4;

/** A growable array over a block of slots: doubles when full, halves at a quarter full. */
export class DynamicArray<T> implements Iterable<T> {
  private slots = new Array<T | undefined>(MIN_CAPACITY);
  private used = 0;

  /** The number of elements. */
  get size(): number {
    return this.used;
  }

  /** The number of slots, used or not. */
  get capacity(): number {
    return this.slots.length;
  }

  *[Symbol.iterator](): Iterator<T> {
    for (let i = 0; i < this.used; i++) {
      yield this.slots[i] as T;
    }
  }

  get(index: number): T {
    checkIndex(index, this.used);
    return this.slots[index] as T;
  }

  /** Replaces an element and returns the old value. */
  set(index: number, value: T): T {
    const old = this.get(index);
    this.slots[index] = value;
    return old;
  }

  /** Adds a value at the end. */
  add(value: T): void {
    this.insert(this.used, value);
  }

  /** Adds a value before the element at index, and shifts the rest right. */
  insert(index: number, value: T): void {
    checkIndex(index, this.used + 1);
    if (this.used === this.slots.length) {
      this.resize(this.used * 2);
    }
    if (index < this.used) {
      this.slots.copyWithin(index + 1, index, this.used);
    }
    this.slots[index] = value;
    this.used++;
  }

  /** Removes and returns the element at index, and shifts the rest left. */
  removeAt(index: number): T {
    const old = this.get(index);
    this.used--;
    if (index < this.used) {
      this.slots.copyWithin(index, index + 1, this.used + 1);
    }
    this.slots[this.used] = undefined; // do not keep the object alive
    if (this.slots.length > MIN_CAPACITY && this.used <= this.slots.length / 4) {
      this.resize(this.slots.length / 2);
    }
    return old;
  }

  /** Removes and returns the last element. */
  removeLast(): T {
    return this.removeAt(this.used - 1);
  }

  private resize(capacity: number): void {
    const slots = new Array<T | undefined>(capacity);
    for (let i = 0; i < this.used; i++) {
      slots[i] = this.slots[i];
    }
    this.slots = slots;
  }
}

function checkIndex(index: number, end: number): void {
  if (!Number.isInteger(index) || index < 0 || index >= end) {
    throw new RangeError(`index ${index} is not in 0..${end - 1}`);
  }
}
