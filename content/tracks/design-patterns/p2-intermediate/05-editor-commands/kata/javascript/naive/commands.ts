import type { Command } from "./command.ts";
import type { Document } from "./document.ts";

export class Insert implements Command {
  private readonly at: number;
  private readonly fragment: string;

  constructor(at: number, fragment: string) {
    this.at = at;
    this.fragment = fragment;
  }

  execute(document: Document): void {
    document.insert(this.at, this.fragment);
  }

  undo(document: Document): void {
    document.delete(this.at, this.fragment.length);
  }

  describe(): string {
    return `insert ${this.fragment.length}`;
  }
}

/** Remembers what it removed, so undo can put exactly that back. */
export class Delete implements Command {
  private readonly at: number;
  private readonly length: number;
  private removed = "";

  constructor(at: number, length: number) {
    this.at = at;
    this.length = length;
  }

  execute(document: Document): void {
    this.removed = document.delete(this.at, this.length);
  }

  undo(document: Document): void {
    document.insert(this.at, this.removed);
  }

  describe(): string {
    return `delete ${this.length}`;
  }
}

/** Remembers the text before the replacement: replacing is not reversible in general. */
export class ReplaceAll implements Command {
  private readonly target: string;
  private readonly replacement: string;
  private before = "";

  constructor(target: string, replacement: string) {
    this.target = target;
    this.replacement = replacement;
  }

  execute(document: Document): void {
    this.before = document.text();
    document.replaceWith(this.before.replaceAll(this.target, this.replacement));
  }

  undo(document: Document): void {
    document.replaceWith(this.before);
  }

  describe(): string {
    return `replace ${this.target}->${this.replacement}`;
  }
}

/** Composite: several commands that run, and undo, as one. */
export class Macro implements Command {
  private readonly name: string;
  private readonly steps: readonly Command[];

  constructor(name: string, steps: readonly Command[]) {
    this.name = name;
    this.steps = [...steps];
  }

  execute(document: Document): void {
    const done: Command[] = [];
    try {
      for (const step of this.steps) {
        step.execute(document);
        done.push(step);
      }
    } catch (error) {
      for (const step of done.reverse()) {
        step.undo(document);
      }
      throw error;
    }
  }

  undo(document: Document): void {
    for (const step of [...this.steps].reverse()) {
      step.undo(document);
    }
  }

  describe(): string {
    return this.name;
  }
}
