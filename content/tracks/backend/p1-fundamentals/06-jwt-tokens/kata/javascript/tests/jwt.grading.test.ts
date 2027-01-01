import assert from "node:assert/strict";
import { test } from "node:test";
import { createHmac } from "node:crypto";
import { InvalidToken } from "../claims.ts";
import { JwtService } from "../jwtService.ts";

const SECRET = Buffer.from("dojo-test-secret-with-at-least-32-bytes!");
const NOW = new Date("2026-11-14T10:00:00Z");
const EPOCH = NOW.getTime() / 1000;
const QUARTER = 900;

/** The service, some seconds after NOW. */
const after = (seconds: number, secret: Buffer = SECRET) =>
  new JwtService(secret, () => new Date(NOW.getTime() + seconds * 1000));

const encode = (data: unknown) =>
  (Buffer.isBuffer(data) ? data : Buffer.from(JSON.stringify(data))).toString("base64url");
const decode = (part = "") => Buffer.from(part, "base64url");
const hmac = (text: string) => createHmac("sha256", SECRET).update(text).digest();

/** A token with a correct signature, whatever it says. */
function signed(header: unknown, payload: unknown): string {
  const text = `${encode(header)}.${encode(payload)}`;
  return `${text}.${encode(hmac(text))}`;
}

function assertRefused(reason: string, token: string | undefined, service = after(0)) {
  assert.throws(
    () => service.verify(token),
    (error) => error instanceof InvalidToken && error.reason === reason,
    `${token} must be refused: ${reason}`,
  );
}

test("a token has three base64url parts with the standard header", () => {
  const parts = after(0).issue("ada", ["USER"], QUARTER).split(".");
  assert.equal(parts.length, 3);
  assert.deepEqual(JSON.parse(decode(parts[0]).toString()), { alg: "HS256", typ: "JWT" });
  for (const part of parts) assert.match(part, /^[\w-]+$/, "base64url without padding");
});

test("the payload is readable by anyone", () => {
  const payload = after(0).issue("ada", ["USER", "ADMIN"], QUARTER).split(".")[1];
  const claims = { sub: "ada", exp: EPOCH + QUARTER, roles: ["USER", "ADMIN"] };
  assert.deepEqual(JSON.parse(decode(payload).toString()), claims);
});

test("the signature is HMAC-SHA256 of header dot payload", () => {
  const token = after(0).issue("ada", [], 60);
  const dot = token.lastIndexOf(".");
  assert.deepEqual(decode(token.slice(dot + 1)), hmac(token.slice(0, dot)));
});

test("a valid token gives back its claims", () => {
  const token = after(0).issue("linus", ["USER"], QUARTER);
  const expiresAt = new Date(NOW.getTime() + QUARTER * 1000);
  assert.deepEqual(after(60).verify(token), { subject: "linus", expiresAt, roles: ["USER"] });
});

test("a token without roles has none", () => {
  assert.deepEqual(after(0).verify(signed({ alg: "HS256" }, { sub: "ada", exp: EPOCH + 60 })).roles, []);
});

test("an expired token is refused", () => {
  const token = after(0).issue("ada", [], QUARTER);
  assertRefused("expired", token, after(900));
  assertRefused("expired", token, after(3600));
  after(899).verify(token);
});

test("a tampered payload is refused", () => {
  const [header, , signature] = after(0).issue("ada", ["USER"], QUARTER).split(".");
  const forged = encode({ sub: "ada", exp: EPOCH + QUARTER, roles: ["ADMIN"] });
  assertRefused("bad signature", `${header}.${forged}.${signature}`);
});

test("a missing or short signature is refused", () => {
  const token = after(0).issue("ada", ["USER"], QUARTER);
  const dot = token.lastIndexOf(".");
  assertRefused("bad signature", token.slice(0, dot + 1));
  assertRefused("bad signature", token.slice(0, dot + 21));
});

test("a token signed with another key is refused", () => {
  const other = after(0, Buffer.from("another-secret-that-is-also-long-enough"));
  assertRefused("bad signature", other.issue("ada", [], 300));
});

test("the none algorithm is refused", () => {
  const payload = { sub: "root", exp: EPOCH + 600 };
  assertRefused("unsupported algorithm", `${encode({ alg: "none", typ: "JWT" })}.${encode(payload)}.`);
  assertRefused("unsupported algorithm", signed({ alg: "HS512" }, payload));
});

test("malformed tokens are refused", () => {
  const notAnObject = `${encode([])}.${encode({})}.x`;
  for (const token of ["not-a-token", "a.b", "a.b.c.d", "!!!.???.***", "", undefined, notAnObject]) {
    assertRefused("malformed", token);
  }
});

test("signed tokens without sub or exp are malformed", () => {
  for (const payload of [{ sub: "ada" }, { exp: EPOCH + 60 }, [], Buffer.from("not json")]) {
    assertRefused("malformed", signed({ alg: "HS256" }, payload));
  }
});
