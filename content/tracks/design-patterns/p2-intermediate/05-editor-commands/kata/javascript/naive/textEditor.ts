import { Delete, Insert, ReplaceAll } from "./commands.ts";
import { Editor } from "./editor.ts";

/** The old API, kept for its callers: each method builds a command and hands it to the editor. */
export class TextEditor {
  private readonly editor = new Editor();

  insert(at: number, fragment: string): void {
    this.editor.run(new Insert(at, fragment));
  }

  delete(at: number, length: number): void {
    this.editor.run(new Delete(at, length));
  }

  replaceAll(target: string, replacement: string): void {
    this.editor.run(new ReplaceAll(target, replacement));
  }

  undo(): void {
    this.editor.undo();
  }

  redo(): void {
    this.editor.redo();
  }

  text(): string {
    return this.editor.text();
  }

  history(): string[] {
    return this.editor.history();
  }
}
