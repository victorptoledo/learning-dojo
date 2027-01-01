/**
 * Reads the source files of a folder, and the files each one imports. It plays the part
 * dependency-cruiser plays in a real project: `import`, `import type`, `export ... from` and
 * `import()` all count, and comments do not. One thing it cannot see, like every import checker:
 * a path that is built at run time.
 *
 * Every use of the console, the system clock or the environment (`console`, `new Date()`,
 * `Date.now()`, `process`) shows up as one extra name: `ambient`.
 *
 * The grading tests use this copy, whatever happens to the one in `fitness`.
 */
import { readdirSync, readFileSync } from "node:fs";
import { posix } from "node:path";
import { fileURLToPath } from "node:url";

/** Every scanned file, mapped to the files it imports. Paths start at the kata's folder. */
export type ImportGraph = ReadonlyMap<string, ReadonlySet<string>>;

const HERE = fileURLToPath(new URL("..", import.meta.url));

/** Every file under the folder `root`, mapped to what it imports. Packages such as `node:fs` keep their name. */
export function scan(root: string): ImportGraph {
  return new Map(files(root).map((file) => [file, uses(file)]));
}

/** The files under `root` that export only types and interfaces. */
export function abstractFiles(root: string): ReadonlySet<string> {
  return new Set(
    files(root).filter((file) => {
      const text = source(file);
      return /^export (interface|type) /m.test(text) && !/^export (?!interface |type )/m.test(text);
    }),
  );
}

/** The folder of a file: `shop/domain` for `shop/domain/order.ts`. */
export function folderOf(file: string): string {
  return posix.dirname(file);
}

/** Every scanned folder, mapped to the other scanned folders its files import. */
export function folderDependencies(graph: ImportGraph): Map<string, Set<string>> {
  const folders = new Map<string, Set<string>>();
  for (const [file, used] of graph) {
    const here = folderOf(file);
    const targets = folders.get(here) ?? new Set<string>();
    folders.set(here, targets);
    for (const target of used) {
      if (graph.has(target) && folderOf(target) !== here) targets.add(folderOf(target));
    }
  }
  return folders;
}

function files(root: string): string[] {
  return readdirSync(HERE + root, { recursive: true, encoding: "utf8" })
    .filter((name) => name.endsWith(".ts"))
    .map((name) => posix.join(root, name.replaceAll("\\", "/")))
    .sort();
}

/** The text of a file without its comments. */
function source(file: string): string {
  return readFileSync(HERE + file, "utf8").replace(
    /("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|\/\*[\s\S]*?\*\/|\/\/[^\n]*/g,
    (_, text: string | undefined) => text ?? "",
  );
}

function uses(file: string): ReadonlySet<string> {
  const text = source(file);
  const found = new Set<string>();
  for (const match of text.matchAll(/(?:^|[\s;}])(?:from|import)\s*\(?\s*["']([^"'\n]+)["']/g)) {
    const path = match[1] ?? "";
    found.add(path.startsWith(".") ? posix.join(folderOf(file), path) : path);
  }
  if (/\bconsole\.|\bprocess\.|\bDate\.now\b|\bnew Date\(\)|\bTemporal\.Now\b/.test(text)) {
    found.add("ambient");
  }
  found.delete(file);
  return found;
}
