/** A piece of HTML that is safe already. */
export class Html {
  readonly text: string;

  constructor(text: string) {
    this.text = text;
  }
}

export type Value = string | number | boolean | null | undefined | Html | readonly Value[];

const SPECIAL: Record<string, string> = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

function escape(text: string): string {
  return text.replace(/[&<>"']/g, (char) => SPECIAL[char] ?? char);
}

function show(value: Value): string {
  if (value === null || value === undefined || typeof value === "boolean") {
    return "";
  }
  if (value instanceof Html) {
    return value.text;
  }
  if (typeof value === "string" || typeof value === "number") {
    return escape(String(value));
  }
  return value.map(show).join("");
}

export function html(pieces: TemplateStringsArray, ...values: Value[]): Html {
  return new Html(pieces.map((piece, i) => piece + show(values[i])).join(""));
}

export function safeLink(url: string): string {
  const clean = url.replace(/[\t\n\r]/g, "").replace(/^[\0-\x20]+|[\0-\x20]+$/g, "");
  if (/^(https?:\/\/|mailto:)/i.test(clean)) {
    return clean;
  }
  return /^(\/(?!\/)|#|\?)/.test(clean) && !clean.includes("\\") ? clean : "#";
}
