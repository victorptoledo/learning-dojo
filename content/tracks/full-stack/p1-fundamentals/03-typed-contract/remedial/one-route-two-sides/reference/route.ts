type Names<R extends string> = R extends `${infer Start}/${infer Rest}`
  ? Names<Start> | Names<Rest>
  : R extends `:${infer Name}`
    ? Name
    : never;

/** The parameters of a route: { albumId: string } for "/albums/:albumId". */
export type Params<R extends string> = { [Name in Names<R>]: string };

export function buildUrl<R extends string>(route: R, params: Params<R>): string {
  const values = new Map(Object.entries<string>(params));
  return route
    .split("/")
    .map((part) => {
      if (!part.startsWith(":")) {
        return part;
      }
      const value = values.get(part.slice(1)) ?? "";
      if (["", ".", ".."].includes(value)) {
        throw new RangeError(`${part} cannot be ${JSON.stringify(value)}`);
      }
      return encodeURIComponent(value);
    })
    .join("/");
}

function decode(text: string): string {
  try {
    return decodeURIComponent(text);
  } catch {
    return "";
  }
}

export function matchUrl<R extends string>(route: R, url: string): Params<R> | null {
  const parts = route.split("/");
  const given = (url.split("?")[0] ?? "").split("/");
  if (parts.length !== given.length) {
    return null;
  }
  const params: [string, string][] = [];
  for (const [i, part] of parts.entries()) {
    const text = given[i] ?? "";
    if (part.startsWith(":")) {
      const value = decode(text);
      if (value === "") {
        return null;
      }
      params.push([part.slice(1), value]);
    } else if (part !== text) {
      return null;
    }
  }
  return Object.fromEntries(params) as Params<R>;
}
