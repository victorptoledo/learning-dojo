import { createHmac, timingSafeEqual } from "node:crypto";
import type { Check, Permission } from "./check.ts";

/** The longest life of a key, in milliseconds. */
export const MAX_TTL = 60 * 60 * 1000;

const PREFIX = "/objects/";
const KEY = /^[A-Za-z0-9][A-Za-z0-9._/-]{0,255}$/;
const NUMBER = /^[0-9]+$/;

/** Issues and checks signed URLs that open one object, for a short time and up to a size. */
export class ValetKeys {
  private readonly secret: Uint8Array;
  private readonly now: () => number;

  constructor(secret: Uint8Array, now: () => number) {
    if (secret.length < 32) {
      throw new RangeError("the secret needs at least 32 bytes");
    }
    this.secret = Uint8Array.from(secret);
    this.now = now;
  }

  /** A signed URL for one object; `ttl` is in milliseconds. */
  issue(objectKey: string, permission: Permission, ttl: number, maxBytes: number): string {
    if (!validKey(objectKey)) {
      throw new RangeError(`invalid object key: ${objectKey}`);
    }
    if (ttl <= 0 || ttl > MAX_TTL) {
      throw new RangeError("ttl must be positive and at most one hour");
    }
    if (maxBytes <= 0) {
      throw new RangeError("maxBytes must be positive");
    }
    const exp = String(Math.floor((this.now() + ttl) / 1000));
    const max = String(maxBytes);
    const sig = this.sign(objectKey, permission, exp, max);
    return `${PREFIX}${objectKey}?perm=${permission}&exp=${exp}&max=${max}&sig=${sig}`;
  }

  /** The first check that fails, or "ok". */
  verify(url: string, needed: Permission, contentLength: number): Check {
    const question = url.indexOf("?");
    const objectKey = url.slice(PREFIX.length, question);
    const params = new URLSearchParams(url.slice(question + 1));
    const names = [...params.keys()].sort().join();
    const [perm, exp, max, sig] = ["perm", "exp", "max", "sig"].map((name) => params.get(name) ?? "") as Fields;
    if (
      question < 0 || !url.startsWith(PREFIX) || !validKey(objectKey) || names !== "exp,max,perm,sig" ||
      (perm !== "read" && perm !== "write") || !NUMBER.test(exp) || !NUMBER.test(max)
    ) {
      return "malformed";
    }
    if (!sameText(this.sign(objectKey, perm, exp, max), sig)) {
      return "bad-signature";
    }
    if (this.now() / 1000 >= Number(exp)) {
      return "expired";
    }
    if (perm !== needed) {
      return "wrong-permission";
    }
    return contentLength > Number(max) ? "too-large" : "ok";
  }

  private sign(...fields: string[]): string {
    return createHmac("sha256", this.secret).update(fields.join("\n")).digest("hex");
  }
}

type Fields = [perm: string, exp: string, max: string, sig: string];

function validKey(objectKey: string): boolean {
  return KEY.test(objectKey) && !objectKey.includes("..") && !objectKey.includes("//");
}

/** Compares in constant time, so a wrong signature does not tell how much of it was right. */
function sameText(expected: string, given: string): boolean {
  const [a, b] = [Buffer.from(expected), Buffer.from(given)];
  return a.length === b.length && timingSafeEqual(a, b);
}
