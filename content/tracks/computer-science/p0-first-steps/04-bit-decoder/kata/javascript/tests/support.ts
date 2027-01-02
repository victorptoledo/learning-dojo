// Structure checks for the grading tests: a light reading of the learner's sources.
import { readFileSync } from "node:fs";

/** The source of a module of the kata (`dailyReport.ts`) as written. */
export function rawSource(file: string): string {
  try {
    return readFileSync(new URL(`../${file}`, import.meta.url), "utf8");
  } catch {
    throw new Error(`cannot read ${file}: keep the module where README.md says`);
  }
}

/**
 * The source of a module with comments blanked and the text inside string and template
 * literals removed, so a check never matches words in a message. The `${...}` parts of a
 * template literal are kept: they are code.
 */
export function code(file: string): string {
  return strip(rawSource(file));
}

/** The part of `source` from `class Name` to its closing brace. */
export function classBody(source: string, name: string): string {
  const start = source.search(new RegExp(`class\\s+${name}\\b`));
  if (start < 0) {
    throw new Error(`expected a class named ${name}`);
  }
  const open = source.indexOf("{", start);
  let depth = 0;
  for (let i = open; i < source.length; i++) {
    if (source[i] === "{") depth++;
    if (source[i] === "}" && --depth === 0) return source.slice(start, i + 1);
  }
  return source.slice(start);
}

/** How many times `pattern` matches `text`. */
export function count(text: string, pattern: RegExp): number {
  return [...text.matchAll(new RegExp(pattern.source, "g"))].length;
}

function strip(source: string): string {
  let out = "";
  let i = 0;
  while (i < source.length) {
    const c = source[i];
    const next = source[i + 1];
    if (c === "/" && next === "/") {
      while (i < source.length && source[i] !== "\n") i++;
    } else if (c === "/" && next === "*") {
      const end = source.indexOf("*/", i + 2);
      const stop = end < 0 ? source.length : end + 2;
      out += source.slice(i, stop).replace(/[^\n]/g, " ");
      i = stop;
    } else if (c === '"' || c === "'") {
      let j = i + 1;
      while (j < source.length && source[j] !== c) {
        if (source[j] === "\\") j++;
        j++;
      }
      out += c + c;
      i = j + 1;
    } else if (c === "`") {
      out += "`";
      i++;
      while (i < source.length && source[i] !== "`") {
        if (source[i] === "\\") {
          i += 2;
        } else if (source[i] === "$" && source[i + 1] === "{") {
          let depth = 0;
          do {
            if (source[i] === "{") depth++;
            if (source[i] === "}") depth--;
            out += source[i];
            i++;
          } while (i < source.length && depth > 0);
        } else {
          i++;
        }
      }
      out += "`";
      i++;
    } else {
      out += c;
      i++;
    }
  }
  return out;
}
