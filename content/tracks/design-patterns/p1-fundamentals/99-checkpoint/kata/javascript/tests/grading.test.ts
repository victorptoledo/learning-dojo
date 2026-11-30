import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { test } from "node:test";
import type { Channel } from "../channel.ts";
import { DeduplicatingChannel } from "../deduplicatingChannel.ts";
import { EmailChannel } from "../emailChannel.ts";
import { LegacySmsGateway, type Mailer } from "../legacySmsGateway.ts";
import { DeliveryError, type Message } from "../messages.ts";
import { Notifier } from "../notifier.ts";
import { SmsChannel } from "../smsChannel.ts";
import { classBody, code } from "./support.ts";

const MINUTE = 60_000;

/** A clock the test moves by hand. */
class HandClock {
  private time = Date.parse("2026-05-01T09:00:00Z");
  advance(ms: number): void {
    this.time += ms;
  }
  now(): number {
    return this.time;
  }
}

class RecordingOperator extends LegacySmsGateway {
  readonly sent: string[] = [];
  up = true;
  override sendSms(digits: string, body: string): boolean {
    this.sent.push(`${digits}:${body}`);
    return this.up && super.sendSms(digits, body);
  }
}

const channelOf = (deliver: (message: Message) => void): Channel => ({ deliver });
const mailerOf = (record: (address: string, subject: string, body: string) => void): Mailer => ({ send: record });
const msg = (channel: string, to: string, text: string): Message => ({ channel, to, text });

test("SMS numbers are cleaned and long texts cut", () => {
  const operator = new RecordingOperator();
  const sms = new SmsChannel(operator);
  sms.deliver(msg("sms", "+44 20 7946 0000", "a".repeat(160)));
  sms.deliver(msg("sms", "351912345678", "b".repeat(161)));
  assert.deepEqual(operator.sent, [`442079460000:${"a".repeat(160)}`, `351912345678:${"b".repeat(157)}...`]);
});

test("a failed SMS becomes an exception", () => {
  const operator = new RecordingOperator();
  operator.up = false;
  assert.throws(() => new SmsChannel(operator).deliver(msg("sms", "+1 555", "hi")), {
    name: "DeliveryError",
    message: "sms to +1 555 failed",
  });
});

test("email splits subject and body", () => {
  const mails: string[] = [];
  const email = new EmailChannel(mailerOf((address, subject, body) => mails.push(`${address}|${subject}|${body}`)));
  email.deliver(msg("email", "a@x.org", "Only a subject"));
  email.deliver(msg("email", "b@x.org", "Subject\nline one\nline two"));
  assert.deepEqual(mails, ["a@x.org|Only a subject|", "b@x.org|Subject|line one\nline two"]);
});

test("duplicates are dropped only inside the window", () => {
  const clock = new HandClock();
  const delivered: Message[] = [];
  const channel = new DeduplicatingChannel(channelOf((message) => delivered.push(message)), clock, 10 * MINUTE);
  channel.deliver(msg("push", "dev-1", "hello"));
  clock.advance(9 * MINUTE);
  channel.deliver(msg("push", "dev-1", "hello"));
  channel.deliver(msg("push", "dev-2", "hello"));
  channel.deliver(msg("push", "dev-1", "hello again"));
  clock.advance(MINUTE);
  channel.deliver(msg("push", "dev-1", "hello"));
  assert.deepEqual(delivered.map((m) => `${m.to} ${m.text}`), ["dev-1 hello", "dev-2 hello", "dev-1 hello again", "dev-1 hello"]);
  assert.throws(() => new DeduplicatingChannel(channelOf(() => {}), clock, 0), RangeError);
});

test("a failed delivery is not remembered", () => {
  const clock = new HandClock();
  let attempts = 0;
  const channel = new DeduplicatingChannel(channelOf(() => {
    if (attempts++ === 0) throw new DeliveryError("down");
  }), clock, 10 * MINUTE);
  assert.throws(() => channel.deliver(msg("sms", "1", "x")), DeliveryError);
  channel.deliver(msg("sms", "1", "x"));
  channel.deliver(msg("sms", "1", "x"));
  assert.equal(attempts, 2, "the retry after a failure goes through, the duplicate after it does not");
});

test("new channels plug in without changing the notifier", () => {
  const pushed: Message[] = [];
  const notifier = new Notifier(new Map([["push", channelOf((message) => pushed.push(message))]]));
  notifier.send(msg("push", "dev", "hi"));
  assert.deepEqual(pushed, [msg("push", "dev", "hi")]);
  assert.deepEqual(notifier.channels(), ["push"]);
  assert.throws(() => notifier.send(msg("sms", "1", "x")), { name: "RangeError", message: "unknown channel: sms" });
});

test("the standard wiring behaves like the old notifier", () => {
  const clock = new HandClock();
  const operator = new RecordingOperator();
  const mails: string[] = [];
  const notifier = Notifier.standard(operator, mailerOf((address, subject) => mails.push(`${address}|${subject}`)), clock);
  assert.deepEqual(notifier.channels(), ["email", "sms"]);
  notifier.send(msg("sms", "+351 91", "code 1"));
  notifier.send(msg("sms", "+351 91", "code 1"));
  notifier.send(msg("email", "a@x.org", "code 1"));
  notifier.send(msg("email", "a@x.org", "code 1"));
  clock.advance(10 * MINUTE);
  notifier.send(msg("sms", "+351 91", "code 1"));
  assert.deepEqual(operator.sent, ["35191:code 1", "35191:code 1"]);
  assert.deepEqual(mails, ["a@x.org|code 1"]);
});

test("structure: routing, sending and suppressing live in separate classes", () => {
  assert.match(code("channel.ts"), /interface\s+Channel\b/, "Channel must be an interface");
  const implementers: [string, string][] = [["smsChannel.ts", "SmsChannel"], ["emailChannel.ts", "EmailChannel"], ["deduplicatingChannel.ts", "DeduplicatingChannel"]];
  for (const [file, name] of implementers) {
    assert.match(code(file), new RegExp(`class\\s+${name}\\s+implements\\s+Channel\\b`), `${name} must implement Channel`);
  }
  const held = Object.values(new Notifier(new Map()));
  assert.ok(held.length === 1 && held[0] instanceof Map, "Notifier should hold only its channels");
  const notifier = classBody(code("notifier.ts"), "Notifier");
  for (const forbidden of [/\bswitch\b/, /===?\s*["']/, /\binstanceof\b/, /\bnow\(/, /\bDate\b/, /sendSms\(/, /\.send\(/]) {
    assert.doesNotMatch(notifier, forbidden, `Notifier should only look the channel up; found ${forbidden.source}`);
  }
  const inner = channelOf(() => {});
  assert.ok(Object.values(new DeduplicatingChannel(inner, new HandClock(), MINUTE)).includes(inner), "DeduplicatingChannel should wrap another Channel");
  const modules = readdirSync(new URL("..", import.meta.url)).filter((file) => file.endsWith(".ts"));
  for (const file of modules) {
    if (file !== "smsChannel.ts" && file !== "legacySmsGateway.ts") {
      assert.ok(!code(file).includes("sendSms("), `only SmsChannel may call the operator library: ${file}`);
    }
  }
});
