// These tests describe the design you are refactoring towards, so they do not type-check
// until Channel and its implementations exist (see README.md).
import assert from "node:assert/strict";
import { test } from "node:test";
import { DeduplicatingChannel } from "../deduplicatingChannel.ts";
import { EmailChannel } from "../emailChannel.ts";
import { LegacySmsGateway } from "../legacySmsGateway.ts";
import type { Message } from "../messages.ts";
import { Notifier } from "../notifier.ts";
import { SmsChannel } from "../smsChannel.ts";

const clock = { now: () => Date.parse("2026-05-01T09:00:00Z") };

test("the SMS channel adapts the operator library", () => {
  const sent: string[] = [];
  class Operator extends LegacySmsGateway {
    override sendSms(digits: string, body: string): boolean {
      sent.push(`${digits}:${body}`);
      return true;
    }
  }
  new SmsChannel(new Operator()).deliver({ channel: "sms", to: "+351 912 345 678", text: "Your code is 1234" });
  assert.deepEqual(sent, ["351912345678:Your code is 1234"]);
});

test("the notifier routes by channel", () => {
  const mails: string[] = [];
  const mailer = { send: (address: string, subject: string, body: string) => void mails.push(`${address}|${subject}|${body}`) };
  const notifier = new Notifier(new Map([["email", new EmailChannel(mailer)]]));

  notifier.send({ channel: "email", to: "ana@example.com", text: "Order shipped\nIt arrives Friday." });
  assert.deepEqual(mails, ["ana@example.com|Order shipped|It arrives Friday."]);
  assert.throws(() => notifier.send({ channel: "fax", to: "x", text: "y" }), RangeError);
});

test("duplicates are dropped by a decorator", () => {
  const delivered: Message[] = [];
  const channel = new DeduplicatingChannel({ deliver: (message) => void delivered.push(message) }, clock, 10 * 60_000);
  const message: Message = { channel: "push", to: "device-1", text: "Hello" };
  channel.deliver(message);
  channel.deliver({ ...message });
  assert.deepEqual(delivered, [message]);
});
