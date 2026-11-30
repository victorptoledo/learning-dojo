import type { Command } from "./command.ts";
import { Document } from "./document.ts";
import { EditorError } from "./errors.ts";

/** The invoker: runs commands and keeps the undo and redo stacks. It never copies the text. */
export class Editor {
  private readonly document = new Document();
  private readonly done: Command[] = [];
  private readonly undone: Command[] = [];

  run(command: Command): void {
    command.execute(this.document);
    this.done.push(command);
    this.undone.length = 0;
  }

  undo(): void {
    const command = this.done.pop();
    if (command === undefined) {
      throw new EditorError("nothing to undo");
    }
    command.undo(this.document);
    this.undone.push(command);
  }

  redo(): void {
    const command = this.undone.pop();
    if (command === undefined) {
      throw new EditorError("nothing to redo");
    }
    command.execute(this.document);
    this.done.push(command);
  }

  text(): string {
    return this.document.text();
  }

  /** Descriptions of the commands in effect, oldest first. */
  history(): string[] {
    return this.done.map((command) => command.describe());
  }
}
