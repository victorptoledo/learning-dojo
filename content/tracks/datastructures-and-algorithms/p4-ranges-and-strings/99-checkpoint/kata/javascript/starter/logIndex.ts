/** An editable log that answers range questions about the patterns it watches. */
export class LogIndex {
  /** Starts counting a pattern, in the lines already there too. */
  watch(pattern: string): void {
    throw new Error("todo watch");
  }

  /** Adds a line at the end and returns its number, counting from 0. */
  append(line: string): number {
    throw new Error("todo append");
  }

  /** Replaces the text of a line. */
  replace(number: number, line: string): void {
    throw new Error("todo replace");
  }

  /** The number of lines. */
  get length(): number {
    throw new Error("todo length");
  }

  /** The text of a line. */
  line(number: number): string {
    throw new Error("todo line");
  }

  /** The occurrences of a watched pattern in the lines [from, to). */
  count(pattern: string, from: number, to: number): number {
    throw new Error("todo count");
  }

  /** The first line at or after from that contains the pattern, or -1. */
  firstLineWith(pattern: string, from: number): number {
    throw new Error("todo first line with");
  }

  /** The line of [from, to) with the most occurrences, the first one on ties. */
  busiestLine(pattern: string, from: number, to: number): number {
    throw new Error("todo busiest line");
  }
}
