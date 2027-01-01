import { createHmac, timingSafeEqual } from "node:crypto";
import { InvalidToken, type Claims } from "./claims.ts";

/** Issues and verifies HS256 JSON Web Tokens. */
export class JwtService {
  readonly #secret: Uint8Array;
  readonly #now: () => Date;

  constructor(secret: Uint8Array, now: () => Date) {
    this.#secret = secret;
    this.#now = now;
  }

  issue(subject: string, roles: readonly string[], lifetimeSeconds: number): string {
    const exp = Math.floor(this.#now().getTime() / 1000) + lifetimeSeconds;
    const signed = `${encodeJson({ alg: "HS256", typ: "JWT" })}.${encodeJson({ sub: subject, exp, roles })}`;
    return `${signed}.${this.#sign(signed).toString("base64url")}`;
  }

  verify(token: string | undefined): Claims {
    const [header, payload, signature, ...rest] = (token ?? "").split(".");
    if (header === undefined || payload === undefined || signature === undefined || rest.length > 0) {
      throw new InvalidToken("malformed");
    }
    if (decodeJson(header)["alg"] !== "HS256") throw new InvalidToken("unsupported algorithm");
    const expected = this.#sign(`${header}.${payload}`);
    const received = decode(signature);
    if (received.length !== expected.length || !timingSafeEqual(received, expected)) {
      throw new InvalidToken("bad signature");
    }
    const { sub, exp, roles } = decodeJson(payload);
    if (typeof sub !== "string" || typeof exp !== "number") throw new InvalidToken("malformed");
    const expiresAt = new Date(exp * 1000);
    if (this.#now() >= expiresAt) throw new InvalidToken("expired");
    return { subject: sub, expiresAt, roles: Array.isArray(roles) ? roles : [] };
  }

  #sign(text: string): Buffer {
    return createHmac("sha256", this.#secret).update(text).digest();
  }
}

const encodeJson = (value: object) => Buffer.from(JSON.stringify(value)).toString("base64url");

function decode(part: string): Buffer {
  if (!/^[\w-]*$/.test(part)) throw new InvalidToken("malformed");
  return Buffer.from(part, "base64url");
}

function decodeJson(part: string): Record<string, unknown> {
  let value: unknown;
  try {
    value = JSON.parse(decode(part).toString());
  } catch {
    throw new InvalidToken("malformed");
  }
  if (typeof value !== "object" || value === null || Array.isArray(value)) throw new InvalidToken("malformed");
  return value as Record<string, unknown>;
}
