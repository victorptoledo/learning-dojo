export interface Io {
  stdout(line: string): void;
  stderr(line: string): void;
}

export interface FileSize {
  file: string;
  size: number;
}

export const USAGE = "usage: big <folder> [count]";

export async function largest(root: string, count: number): Promise<FileSize[]> {
  throw new Error("todo: write largest()");
}

export function format(files: readonly FileSize[]): string[] {
  throw new Error("todo: write format()");
}

export async function main(argv: readonly string[], io: Io): Promise<number> {
  throw new Error("todo: write main()");
}
