// The messages an app can send, as a discriminated union.

export type Email = { kind: "email"; to: string; subject: string };
export type Sms = { kind: "sms"; phone: string; text: string };
export type Push = { kind: "push"; text: string; badge: number };

export type Notice = Email | Sms | Push;

/** Only compiles where every case was handled. */
export function assertNever(value: never): never {
  throw new Error(`unexpected value: ${JSON.stringify(value)}`);
}

/** One line that describes the notice. */
export function preview(notice: Notice): string {
  switch (notice.kind) {
    case "email":
      return `Email to ${notice.to}: ${notice.subject}`;
    case "sms":
      return `SMS to ${notice.phone}: ${notice.text}`;
    case "push":
      return `Push: ${notice.text} (${notice.badge})`;
    default:
      return assertNever(notice);
  }
}

/** What it costs to send. */
export function costInCents(notice: Notice): number {
  switch (notice.kind) {
    case "email":
      return 1;
    case "sms":
      return 5 * Math.max(1, Math.ceil(notice.text.length / 160));
    case "push":
      return 0;
    default:
      return assertNever(notice);
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isText(value: unknown): value is string {
  return typeof value === "string" && value !== "";
}

function isCount(value: unknown): value is number {
  return typeof value === "number" && Number.isInteger(value) && value >= 0;
}

/** A notice built from untrusted data, or null. */
export function parseNotice(input: unknown): Notice | null {
  if (!isRecord(input)) {
    return null;
  }
  const { kind, to, subject, phone, text, badge } = input;
  if (kind === "email" && isText(to) && isText(subject)) {
    return { kind, to, subject };
  }
  if (kind === "sms" && isText(phone) && isText(text)) {
    return { kind, phone, text };
  }
  if (kind === "push" && isText(text) && isCount(badge)) {
    return { kind, text, badge };
  }
  return null;
}
