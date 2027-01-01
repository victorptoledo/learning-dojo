import assert from "node:assert/strict";
import { test } from "node:test";
import { inspect } from "node:util";
import { Cidr } from "../cidr.ts";
import { resolve } from "../forwarding.ts";
import { ConfigError } from "../models.ts";
import { type Env, Settings } from "../settings.ts";

const DB = "postgres://shop:s3cret@db.internal:5432/shop";
const proxies = () => [Cidr.parse("10.0.0.0/8"), Cidr.parse("192.168.1.10")];

// Networks

test("a network contains its addresses", () => {
  const cases: [string, string, boolean][] = [
    ["10.1.0.0/16", "10.1.0.0", true],
    ["10.1.0.0/16", "10.1.255.254", true],
    ["10.1.0.0/16", "10.2.0.1", false],
    ["10.1.0.0/16", "9.1.0.1", false],
    ["172.16.0.9", "172.16.0.9", true],
    ["172.16.0.9", "172.16.0.10", false],
    ["8.8.8.8/32", "8.8.8.9", false],
  ];
  for (const [network, ip, expected] of cases) {
    assert.equal(Cidr.parse(network).contains(ip), expected, `${ip} in ${network}`);
  }
});

test("large addresses and short prefixes", () => {
  assert.equal(Cidr.parse("0.0.0.0/0").contains("255.255.255.255"), true);
  assert.equal(Cidr.parse("0.0.0.0/0").contains("1.2.3.4"), true);
  assert.equal(Cidr.parse("128.0.0.0/1").contains("200.1.1.1"), true);
  assert.equal(Cidr.parse("128.0.0.0/1").contains("127.255.255.255"), false);
  assert.equal(Cidr.parse("203.0.113.0/24").contains("203.0.113.200"), true);
});

test("host bits are cleared, and the network is an unsigned number", () => {
  assert.deepEqual(Cidr.parse("192.168.1.77/24"), Cidr.parse("192.168.1.0/24"));
  assert.equal(Cidr.parse("192.168.1.77/24").network, 0xc0a80100);
});

test("invalid networks are rejected", () => {
  for (const text of ["10.0.0.0/33", "10.0.0/8", "256.0.0.1", "10.0.0.0/", "fe80::1", "proxy", "10.0.0.0/8/1", ""]) {
    assert.throws(() => Cidr.parse(text), RangeError, `"${text}"`);
  }
});

test("contains is false for anything that is not an IPv4 address", () => {
  for (const ip of ["unknown", "::1", "1.2.3", "1.2.3.", ""]) {
    assert.equal(Cidr.parse("0.0.0.0/0").contains(ip), false, `"${ip}"`);
  }
});

// Settings

function problems(env: Env): readonly string[] {
  try {
    Settings.fromEnv(env);
  } catch (error) {
    if (error instanceof ConfigError) return error.problems;
    throw error;
  }
  return assert.fail("there is no ConfigError");
}

test("reads every setting", () => {
  const settings = Settings.fromEnv({
    DATABASE_URL: DB,
    PORT: "9090",
    LOG_LEVEL: "warn",
    TRUSTED_PROXIES: " 10.0.0.0/8 , ,192.168.0.1",
    SHUTDOWN_GRACE_SECONDS: "45",
  });
  const { port, databaseUrl, logLevel, trustedProxies, shutdownGraceSeconds } = settings;
  assert.deepEqual([port, databaseUrl, logLevel, shutdownGraceSeconds], [9090, DB, "WARN", 45]);
  assert.deepEqual(trustedProxies, [Cidr.parse("10.0.0.0/8"), Cidr.parse("192.168.0.1/32")]);
});

test("defaults and blank values", () => {
  const { port, logLevel, trustedProxies, shutdownGraceSeconds } = Settings.fromEnv({
    DATABASE_URL: DB,
    PORT: "",
    LOG_LEVEL: "  ",
  });
  assert.deepEqual([port, logLevel, trustedProxies, shutdownGraceSeconds], [8080, "INFO", [], 20]);
});

test("the database URL is required", () => {
  assert.deepEqual(problems({}), ["DATABASE_URL is required"]);
  const wrong = "DATABASE_URL must be a postgres:// or postgresql:// URL";
  assert.deepEqual(problems({ DATABASE_URL: "mysql://db/shop" }), [wrong]);
  const url = "postgresql://db/shop";
  assert.equal(Settings.fromEnv({ DATABASE_URL: url }).databaseUrl, url);
});

test("a bad port is a problem", () => {
  for (const PORT of ["0", "65536", "http", "80.5", "1e3", "0x50"]) {
    const problem = `PORT must be a number from 1 to 65535, got "${PORT}"`;
    assert.deepEqual(problems({ DATABASE_URL: DB, PORT }), [problem]);
  }
});

test("the limits are valid", () => {
  for (const port of [1, 65535]) assert.equal(Settings.fromEnv({ DATABASE_URL: DB, PORT: `${port}` }).port, port);
  const { shutdownGraceSeconds } = Settings.fromEnv({ DATABASE_URL: DB, SHUTDOWN_GRACE_SECONDS: "0" });
  assert.equal(shutdownGraceSeconds, 0);
});

test("every problem is reported at once, in order", () => {
  const env = {
    SHUTDOWN_GRACE_SECONDS: "600",
    TRUSTED_PROXIES: "10.0.0.0/8, lb, 300.1.1.1",
    LOG_LEVEL: "verbose",
    PORT: "-1",
  };
  assert.deepEqual(problems(env), [
    'PORT must be a number from 1 to 65535, got "-1"',
    "DATABASE_URL is required",
    'LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got "verbose"',
    'TRUSTED_PROXIES has an invalid entry "lb"',
    'TRUSTED_PROXIES has an invalid entry "300.1.1.1"',
    'SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got "600"',
  ]);
});

test("the description hides the password", () => {
  for (const password of ["s3cret", "s3@cret"]) {
    const settings = Settings.fromEnv({ DATABASE_URL: DB.replace("s3cret", password) });
    for (const text of [String(settings), inspect(settings)]) {
      assert.ok(text.includes("postgres://shop:***@db.internal:5432/shop"), text);
      assert.ok(!text.includes("cret"), text);
    }
  }
});

test("a URL without a password is shown as it is", () => {
  const url = "postgres://shop@db:5432/shop";
  const text = String(Settings.fromEnv({ DATABASE_URL: url }));
  assert.ok(text.includes(url), text);
});

// Forwarding

test("a direct client cannot fake its address", () => {
  const headers = new Headers({
    Host: "shop.example.com",
    "X-Forwarded-For": "1.2.3.4",
    "X-Forwarded-Proto": "https",
    "X-Forwarded-Host": "evil.example",
  });
  const client = resolve("198.51.100.4", headers, proxies());
  assert.deepEqual(client, { ip: "198.51.100.4", scheme: "http", host: "shop.example.com" });
});

test("the chain is walked from the right", () => {
  const cases = {
    "1.2.3.4, 203.0.113.9, 192.168.1.10, 10.4.4.4": "203.0.113.9", // several proxies
    "10.9.9.9, 203.0.113.9": "203.0.113.9", // a spoofed entry on the left
    "10.3.3.3, 192.168.1.10": "10.3.3.3", // all trusted
    "": "10.0.0.2",
  };
  for (const [forwarded, expected] of Object.entries(cases)) {
    const headers = new Headers({ "X-Forwarded-For": forwarded });
    assert.equal(resolve("10.0.0.2", headers, proxies()).ip, expected, `X-Forwarded-For: ${forwarded}`);
  }
  assert.equal(resolve("10.0.0.2", new Headers(), proxies()).ip, "10.0.0.2");
});

test("several header lines", () => {
  const headers = new Headers({ Host: "api.shop.example.com" });
  headers.append("X-Forwarded-For", "198.51.100.1");
  headers.append("X-Forwarded-For", " 10.1.1.1 ,");
  const client = resolve("10.0.0.2", headers, proxies());
  assert.deepEqual(client, { ip: "198.51.100.1", scheme: "http", host: "api.shop.example.com" });
});

test("the scheme and the host come from the nearest proxy", () => {
  const headers = new Headers({
    Host: "internal:8080",
    "X-Forwarded-For": "203.0.113.9",
    "X-Forwarded-Proto": "http, HTTPS",
    "X-Forwarded-Host": "old.example, shop.example.com",
  });
  const client = resolve("10.0.0.2", headers, proxies());
  assert.deepEqual(client, { ip: "203.0.113.9", scheme: "https", host: "shop.example.com" });
});

test("an odd scheme falls back to http, and no host is null", () => {
  const headers = new Headers({ "X-Forwarded-For": "203.0.113.9", "X-Forwarded-Proto": "gopher" });
  const client = resolve("10.0.0.2", headers, proxies());
  assert.deepEqual(client, { ip: "203.0.113.9", scheme: "http", host: null });
});

test("without trusted proxies, nothing is forwarded", () => {
  assert.equal(resolve("10.0.0.2", new Headers({ "X-Forwarded-For": "203.0.113.9" }), []).ip, "10.0.0.2");
});
