import { compact, findFirst, groupBy, prop } from "../lookup.ts";
import type { Equal, Expect } from "./expect.ts";

type User = { name: string; age: number };
const users: User[] = [{ name: "Ada", age: 36 }];
const [ada = { name: "Ada", age: 36 }] = users;

// test: prop keeps the type of each property
const name = prop(ada, "name");
export type Name = Expect<Equal<typeof name, string>>;

// test: prop only accepts keys of the item
// @ts-expect-error: "email" is not a key of User
prop(ada, "email");

// test: compact removes null and undefined from the type
const names = compact(["Ada", null, undefined] as (string | null | undefined)[]);
export type Names = Expect<Equal<typeof names, string[]>>;

// test: groupBy keeps the key type and the item type
const byAge = groupBy(users, (user) => user.age);
export type ByAge = Expect<Equal<typeof byAge, Map<number, User[]>>>;

// test: findFirst with a plain test keeps the item type
const adult = findFirst(users, (user) => user.age >= 18);
export type Adult = Expect<Equal<typeof adult, User | undefined>>;

// test: findFirst with a type guard narrows the item
type Cat = { kind: "cat"; meows: boolean };
type Dog = { kind: "dog"; barks: boolean };
const pets: (Cat | Dog)[] = [];
const cat = findFirst(pets, (pet): pet is Cat => pet.kind === "cat");
export type FoundCat = Expect<Equal<typeof cat, Cat | undefined>>;
