import { EditorError } from "./errors.ts";

/**
 * A tiny text editor with undo. Every edit copies the whole text first so that undo can put it
 * back, the history is a list of strings kept in step by hand, and there is no redo. A new kind
 * of edit means another method that remembers to do all three.
 */
export class TextEditor {
  private currentText = "";
  private readonly snapshots: string[] = [];
  private readonly log: string[] = [];

  insert(at: number, fragment: string): void {
    if (at < 0 || at > this.currentText.length) {
      throw new RangeError(`position ${at}`);
    }
    this.snapshots.push(this.currentText);
    this.currentText = this.currentText.slice(0, at) + fragment + this.currentText.slice(at);
    this.log.push(`insert ${fragment.length}`);
  }

  delete(at: number, length: number): void {
    if (at < 0 || length < 0 || at + length > this.currentText.length) {
      throw new RangeError(`range ${at}+${length}`);
    }
    this.snapshots.push(this.currentText);
    this.currentText = this.currentText.slice(0, at) + this.currentText.slice(at + length);
    this.log.push(`delete ${length}`);
  }

  replaceAll(target: string, replacement: string): void {
    this.snapshots.push(this.currentText);
    this.currentText = this.currentText.replaceAll(target, replacement);
    this.log.push(`replace ${target}->${replacement}`);
  }

  undo(): void {
    const previous = this.snapshots.pop();
    if (previous === undefined) {
      throw new EditorError("nothing to undo");
    }
    this.currentText = previous;
    this.log.pop();
  }

  text(): string {
    return this.currentText;
  }

  history(): string[] {
    return [...this.log];
  }
}
