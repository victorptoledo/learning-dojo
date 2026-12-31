/** The parameters of a route: { albumId: string } for "/albums/:albumId". */
export type Params<R extends string> = Record<string, string>; // todo

export function buildUrl<R extends string>(route: R, params: Params<R>): string {
  throw new Error("todo buildUrl");
}

export function matchUrl<R extends string>(route: R, url: string): Params<R> | null {
  throw new Error("todo matchUrl");
}
