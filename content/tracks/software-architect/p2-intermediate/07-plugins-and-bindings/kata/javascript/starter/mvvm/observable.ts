/** A value a view can bind to. */
export class Observable<T> {
  #value: T;

  constructor(initial: T) {
    this.#value = initial;
  }

  get value(): T {
    return this.#value;
  }

  set value(newValue: T) {
    throw new Error("todo change the value and notify");
  }

  /** Calls the listener now and after every change; call the result to unsubscribe. */
  subscribe(listener: (value: T) => void): () => void {
    throw new Error("todo add the listener");
  }
}
