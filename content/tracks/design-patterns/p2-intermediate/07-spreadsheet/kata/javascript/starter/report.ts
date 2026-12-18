import type { Range } from "./range.ts";
import type { Sheet } from "./sheet.ts";

/** How a table is written: CSV, Markdown, or anything else. */
export interface Format {
  table(header: string[], rows: string[][]): string;
}

export class CsvFormat implements Format {
  table(header: string[], rows: string[][]): string {
    throw new Error(`todo: ${header.length} ${rows.length}`);
  }
}

export class MarkdownFormat implements Format {
  table(header: string[], rows: string[][]): string {
    throw new Error(`todo: ${header.length} ${rows.length}`);
  }
}

export class ValuesReport {
  constructor(format: Format) {
    throw new Error(`todo: ${String(format)}`);
  }

  render(sheet: Sheet, range: Range): string {
    throw new Error(`todo: ${String(sheet)} ${String(range)}`);
  }
}

export class FormulasReport {
  constructor(format: Format) {
    throw new Error(`todo: ${String(format)}`);
  }

  render(sheet: Sheet, range: Range): string {
    throw new Error(`todo: ${String(sheet)} ${String(range)}`);
  }
}
