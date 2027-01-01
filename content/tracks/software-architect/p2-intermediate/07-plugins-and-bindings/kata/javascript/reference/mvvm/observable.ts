/** A value a view can bind to. */
export class Observable<T> {
  #value: T;
  readonly #listeners = new Set<{ readonly notify: (value: T) => void }>();

  constructor(initial: T) {
    this.#value = initial;
  }

  get value(): T {
    return this.#value;
  }

  set value(newValue: T) {
    if (Object.is(newValue, this.#value)) return;
    this.#value = newValue;
    for (const { notify } of [...this.#listeners]) notify(newValue);
  }

  /** Calls the listener now and after every change; call the result to unsubscribe. */
  subscribe(listener: (value: T) => void): () => void {
    const subscription = { notify: listener };
    this.#listeners.add(subscription);
    listener(this.#value);
    return () => {
      this.#listeners.delete(subscription);
    };
  }
}
