/** Records every quote for the auditors. */
export class AuditLog {
  private readonly lines: string[] = [];

  record(entry: string): void {
    this.lines.push(entry);
  }

  entries(): string[] {
    return [...this.lines];
  }
}

/** Tells the sales team about big quotes. */
export class SalesTeamMail {
  private readonly sent: string[] = [];

  send(text: string): void {
    this.sent.push(text);
  }

  outbox(): string[] {
    return [...this.sent];
  }
}
