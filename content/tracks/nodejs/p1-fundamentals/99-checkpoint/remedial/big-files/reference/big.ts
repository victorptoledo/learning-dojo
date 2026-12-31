import { readdir, stat } from "node:fs/promises";
import path from "node:path";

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
  const entries = await readdir(root, { recursive: true, withFileTypes: true });
  const files: FileSize[] = [];
  for (const entry of entries) {
    if (!entry.isFile()) continue;
    const full = path.join(entry.parentPath, entry.name);
    const file = path.relative(root, full).split(path.sep).join("/");
    files.push({ file, size: (await stat(full)).size });
  }
  files.sort((a, b) => b.size - a.size || (a.file < b.file ? -1 : 1));
  return files.slice(0, count);
}

export function format(files: readonly FileSize[]): string[] {
  const width = Math.max(6, ...files.map(({ size }) => String(size).length));
  return files.map(({ file, size }) => `${String(size).padStart(width)}  ${file}`);
}

export async function main(argv: readonly string[], io: Io): Promise<number> {
  const [folder, countText = "5", ...rest] = argv;
  const count = Number(countText);
  if (folder === undefined || rest.length > 0 || !Number.isInteger(count) || count < 1) {
    io.stderr(USAGE);
    return 2;
  }
  try {
    for (const line of format(await largest(folder, count))) io.stdout(line);
    return 0;
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    io.stderr(`error: no such folder: ${folder}`);
    return 2;
  }
}
