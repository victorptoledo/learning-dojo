/** A business rule that can be named, tested alone and combined with others. */
export interface Specification<T> {
  isSatisfiedBy(candidate: T): boolean;
  and(other: Specification<T>): Specification<T>;
  or(other: Specification<T>): Specification<T>;
  not(): Specification<T>;
}

class Predicate<T> implements Specification<T> {
  readonly #test: (candidate: T) => boolean;

  constructor(test: (candidate: T) => boolean) {
    this.#test = test;
  }

  isSatisfiedBy(candidate: T): boolean {
    return this.#test(candidate);
  }

  and(other: Specification<T>): Specification<T> {
    return spec((candidate) => this.isSatisfiedBy(candidate) && other.isSatisfiedBy(candidate));
  }

  or(other: Specification<T>): Specification<T> {
    return spec((candidate) => this.isSatisfiedBy(candidate) || other.isSatisfiedBy(candidate));
  }

  not(): Specification<T> {
    return spec((candidate) => !this.isSatisfiedBy(candidate));
  }
}

/** A specification from a plain predicate. */
export function spec<T>(test: (candidate: T) => boolean): Specification<T> {
  return new Predicate(test);
}
