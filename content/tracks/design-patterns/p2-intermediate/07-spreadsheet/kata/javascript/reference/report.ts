import { formatNumber } from "./numbers.ts";
import type { Range } from "./range.ts";
import type { Sheet } from "./sheet.ts";

/** The implementation side of the bridge: how a table is written. */
export interface Format {
  table(header: string[], rows: string[][]): string;
}

export class CsvFormat implements Format {
  table(header: string[], rows: string[][]): string {
    const quote = (cell: string) =>
      cell.includes(",") || cell.includes('"') || cell.includes("\n") ? `"${cell.replaceAll('"', '""')}"` : cell;
    return [header, ...rows].map((cells) => `${cells.map(quote).join(",")}\n`).join("");
  }
}

export class MarkdownFormat implements Format {
  table(header: string[], rows: string[][]): string {
    const lines = [header, header.map(() => "---"), ...rows];
    return lines.map((cells) => `|${cells.map((cell) => ` ${cell.replaceAll("|", "\\|")} |`).join("")}\n`).join("");
  }
}

/** The abstraction side of the bridge: what a report shows, written through any Format. */
export abstract class Report {
  readonly #format: Format;

  constructor(format: Format) {
    this.#format = format;
  }

  render(sheet: Sheet, range: Range): string {
    const header = ["#"];
    const rows: string[][] = [];
    let current = "";
    for (const name of range) {
      const number = name.slice(1);
      if (number !== current) {
        current = number;
        rows.push([number]);
      }
      if (rows.length === 1) header.push(name.slice(0, 1));
      rows.at(-1)?.push(this.cell(sheet, name));
    }
    return this.#format.table(header, rows);
  }

  protected abstract cell(sheet: Sheet, name: string): string;
}

export class ValuesReport extends Report {
  protected override cell(sheet: Sheet, name: string): string {
    return formatNumber(sheet.value(name));
  }
}

export class FormulasReport extends Report {
  protected override cell(sheet: Sheet, name: string): string {
    return sheet.input(name);
  }
}
