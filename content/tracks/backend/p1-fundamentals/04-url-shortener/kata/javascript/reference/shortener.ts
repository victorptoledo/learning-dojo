import { randomInt } from "node:crypto";
import { CodeTaken, InvalidCode, InvalidUrl, LinkNotFound, type Link, type NewLink } from "./links.ts";

const ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";

/** The rules of short links, with the links in memory. */
export class Shortener {
  readonly #links = new Map<string, Link>();

  /** Stores a new link, with a random code when none is given. */
  create(request: NewLink): Link {
    const url = validUrl(request.url);
    const code = request.code?.trim() ?? this.#freeCode();
    if (!/^[A-Za-z0-9-]{3,20}$/.test(code)) throw new InvalidCode(code);
    if (this.#links.has(code)) throw new CodeTaken(code);
    const link = { code, url, clicks: 0 };
    this.#links.set(code, link);
    return link;
  }

  /** Counts one click and returns the target url. */
  follow(code: string): string {
    const link = this.find(code);
    this.#links.set(code, { ...link, clicks: link.clicks + 1 });
    return link.url;
  }

  find(code: string): Link {
    const link = this.#links.get(code);
    if (!link) throw new LinkNotFound(code);
    return link;
  }

  /** The most clicked links first; ties by code. */
  top(limit: number): Link[] {
    return [...this.#links.values()]
      .sort((a, b) => b.clicks - a.clicks || (a.code < b.code ? -1 : 1))
      .slice(0, limit);
  }

  #freeCode(): string {
    while (true) {
      const code = Array.from({ length: 7 }, () => ALPHABET[randomInt(ALPHABET.length)]).join("");
      if (!this.#links.has(code)) return code;
    }
  }
}

function validUrl(text: string | undefined): string {
  const url = URL.parse(text ?? "");
  if (!url || !["http:", "https:"].includes(url.protocol)) throw new InvalidUrl(text);
  return url.href;
}
