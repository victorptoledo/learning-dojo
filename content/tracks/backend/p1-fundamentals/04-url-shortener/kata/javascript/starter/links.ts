import { HttpError } from "./http.ts";

/** POST /links: the target url, and an optional custom code. */
export interface NewLink {
  readonly url?: string | undefined;
  readonly code?: string | undefined;
}

/** A short link: `/code` redirects to `url`. */
export interface Link {
  readonly code: string;
  readonly url: string;
  readonly clicks: number;
}

/** Checks the JSON of a new link: the fields that are there must be texts. */
export function parseNewLink(value: unknown): NewLink {
  const { url, code } = (value ?? {}) as Partial<Record<keyof NewLink, unknown>>;
  const text = (field: unknown) => {
    if (field === undefined || field === null) return undefined;
    if (typeof field !== "string") throw new HttpError(400, "url and code must be texts");
    return field;
  };
  return { url: text(url), code: text(code) };
}

export class InvalidUrl extends HttpError {
  constructor(url: string | undefined) {
    super(400, `not an http(s) url: ${url}`);
  }
}

export class InvalidCode extends HttpError {
  constructor(code: string) {
    super(400, `codes are 3 to 20 letters, digits or dashes: ${code}`);
  }
}

export class CodeTaken extends HttpError {
  constructor(code: string) {
    super(409, `code ${code} is taken`);
  }
}

export class LinkNotFound extends HttpError {
  constructor(code: string) {
    super(404, `no link ${code}`);
  }
}
