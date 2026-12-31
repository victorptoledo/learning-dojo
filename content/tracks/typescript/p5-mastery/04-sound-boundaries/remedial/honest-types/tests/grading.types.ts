import { type Formatter, lastOf, total } from "@dojo/sound";
import type { Equal, Expect } from "./expect.ts";

type Animal = { name: string };
type Dog = { name: string; barks: boolean };

declare const forDogs: Formatter<Dog>;
declare const forAnimals: Formatter<Animal>;

// test: a formatter of dogs cannot format every animal
// @ts-expect-error: it would be given animals that are not dogs
export const wrong: Formatter<Animal> = forDogs;

// test: a formatter of animals can format dogs
export const right: Formatter<Dog> = forAnimals;

// test: lastOf may be undefined
const last = lastOf(["a"]);
export type Last = Expect<Equal<typeof last, string | undefined>>;

// test: total accepts a readonly list
const fixed: readonly number[] = [1, 2];
export const result = total(fixed);
