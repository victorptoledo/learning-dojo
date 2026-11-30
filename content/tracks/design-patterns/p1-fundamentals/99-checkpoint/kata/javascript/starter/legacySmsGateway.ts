/**
 * The telecom operator's client library. You cannot change it. Numbers are digits only
 * ("351912345678", no "+" or spaces), bodies are at most 160 characters, and a failed send
 * returns false instead of throwing.
 */
export class LegacySmsGateway {
  sendSms(digits: string, body: string): boolean {
    return /^\d+$/.test(digits) && body.length <= 160;
  }
}

/** The mail library's interface. You cannot change it. */
export interface Mailer {
  send(address: string, subject: string, body: string): void;
}
