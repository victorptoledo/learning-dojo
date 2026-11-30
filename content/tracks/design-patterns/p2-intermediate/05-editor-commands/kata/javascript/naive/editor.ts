import type { Command } from "./command.ts";
import { Document } from "./document.ts";
import { EditorError } from "./errors.ts";

/**
 * Naive: edits are commands now, but the editor still photographs the whole text before each
 * one and undoes by putting the photo back. The structure tests must catch it.
 */
export class Editor {
  private readonly document = new Document();
  private readonly done: Command[] = [];
  private readonly snapshots: string[] = [];
  private readonly undone: Command[] = [];

  run(command: Command): void {
    const before = this.document.text();
    command.execute(this.document);
    this.snapshots.push(before);
    this.done.push(command);
    this.undone.length = 0;
  }

  undo(): void {
    const command = this.done.pop();
    const snapshot = this.snapshots.pop();
    if (command === undefined || snapshot === undefined) {
      throw new EditorError("nothing to undo");
    }
    this.document.replaceWith(snapshot);
    this.undone.push(command);
  }

  redo(): void {
    const command = this.undone.pop();
    if (command === undefined) {
      throw new EditorError("nothing to redo");
    }
    const before = this.document.text();
    command.execute(this.document);
    this.snapshots.push(before);
    this.done.push(command);
  }

  text(): string {
    return this.document.text();
  }

  history(): string[] {
    return this.done.map((command) => command.describe());
  }
}
