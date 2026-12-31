/** A piece of HTML that is safe already. */
export class Html {
  readonly text: string;

  constructor(text: string) {
    this.text = text;
  }
}

export type Value = string | number | boolean | null | undefined | Html | readonly Value[];

export function html(pieces: TemplateStringsArray, ...values: Value[]): Html {
  throw new Error("todo html");
}

export function safeLink(url: string): string {
  throw new Error("todo safeLink");
}
