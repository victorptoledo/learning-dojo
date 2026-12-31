import type { Equal, Expect } from "./expect.ts";
import { buildUrl, matchUrl, type Params } from "../route.ts";

export type Tests = [
  Expect<Equal<Params<"/albums/:albumId/songs/:songId">, { albumId: string; songId: string }>>,
  Expect<Equal<Params<"/albums/:albumId/edit">, { albumId: string }>>,
  Expect<Equal<keyof Params<"/albums">, never>>,
  Expect<Equal<Params<"/:a">, { a: string }>>,
];

export function onlyForTheCompiler(): string {
  buildUrl("/albums/:albumId", { albumId: "7" });
  // @ts-expect-error: the name is albumId
  buildUrl("/albums/:albumId", { id: "7" });
  // @ts-expect-error: songId is missing
  buildUrl("/albums/:albumId/songs/:songId", { albumId: "7" });
  // @ts-expect-error: a value is a string
  buildUrl("/albums/:albumId", { albumId: 7 });
  const match = matchUrl("/albums/:albumId", "/albums/7");
  // @ts-expect-error: it can be null
  match.albumId;
  return match?.albumId ?? "";
}
