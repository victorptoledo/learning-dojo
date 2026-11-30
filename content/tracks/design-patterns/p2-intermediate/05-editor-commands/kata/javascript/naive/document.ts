/** The receiver: the text the commands work on. It knows nothing about undo. */
export class Document {
  private content = "";

  insert(at: number, fragment: string): void {
    if (at < 0 || at > this.content.length) {
      throw new RangeError(`position ${at}`);
    }
    this.content = this.content.slice(0, at) + fragment + this.content.slice(at);
  }

  /** Removes `length` characters at `at` and returns them. */
  delete(at: number, length: number): string {
    if (at < 0 || length < 0 || at + length > this.content.length) {
      throw new RangeError(`range ${at}+${length}`);
    }
    const removed = this.content.slice(at, at + length);
    this.content = this.content.slice(0, at) + this.content.slice(at + length);
    return removed;
  }

  text(): string {
    return this.content;
  }

  replaceWith(newText: string): void {
    this.content = newText;
  }
}
