import type { Shape, Sink, Source } from "@dojo/sound";
import { assertNever, at, collect, fromArray, parseJson } from "@dojo/sound";
import type { Equal, Expect } from "./expect.ts";

type Animal = { name: string };
type Dog = { name: string; bark(): void };

declare const dogs: Source<Dog>;
declare const animals: Source<Animal>;
declare const animalSink: Sink<Animal>;
declare const dogSink: Sink<Dog>;

// test: a source of dogs is a source of animals, not the reverse
export const widened: Source<Animal> = dogs;
// @ts-expect-error: an animal source may produce something that cannot bark
export const narrowed: Source<Dog> = animals;

// test: a sink of animals takes dogs, but a sink of dogs cannot take every animal
export const dogsGoAnywhere: Sink<Dog> = animalSink;
// @ts-expect-error: a dog sink would call bark() on any animal you put in it
export const animalsIntoDogs: Sink<Animal> = dogSink;

// test: fromArray accepts read-only arrays
const frozen: readonly number[] = [1, 2, 3];
export const fromFrozen = fromArray(frozen);

// test: what collect gathered cannot be changed from outside
const gathered = collect<number>();
// @ts-expect-error: items is read-only
gathered.items.push(4);

// test: parseJson needs a guard and returns exactly what it guards
type User = { name: string; age: number };
declare function isUser(value: unknown): value is User;
const user = parseJson("{}", isUser);
export type ParsedIsUser = Expect<Equal<typeof user, User>>;
// @ts-expect-error: without a guard nothing proves the shape
parseJson<User>("{}");

// test: assertNever only accepts what cannot happen
declare const shape: Shape;
if (shape.kind !== "circle" && shape.kind !== "square" && shape.kind !== "rect") {
  assertNever(shape);
}
// @ts-expect-error: a string can happen
assertNever("triangle");

// test: at admits the element may be missing
const maybe = at(["a"], 3);
export type AtIsOptional = Expect<Equal<typeof maybe, string | undefined>>;
