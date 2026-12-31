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
  throw new Error("todo: write preview()");
}

/** What it costs to send. */
export function costInCents(notice: Notice): number {
  throw new Error("todo: write costInCents()");
}

/** A notice built from untrusted data, or null. */
export function parseNotice(input: unknown): Notice | null {
  throw new Error("todo: write parseNotice()");
}
