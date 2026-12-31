/** A clock the tests move by hand. */
export class FakeClock {
  private ms = Date.parse("2026-11-14T10:00:00Z");

  readonly now = (): number => this.ms;

  advance(ms: number): void {
    this.ms += ms;
  }
}
