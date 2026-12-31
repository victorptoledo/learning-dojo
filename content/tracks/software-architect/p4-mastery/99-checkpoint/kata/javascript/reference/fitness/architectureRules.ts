import type { ImportGraph } from "./importGraph.ts";

/** Every violation of the shop's three rules (see the README) in a graph from `scan`, sorted. */
export function violations(graph: ImportGraph): string[] {
  return [...graph].flatMap(([file, used]) => [...used].flatMap((target) => broken(file, target))).sort();
}

function broken(file: string, target: string): string[] {
  const isRoot = file === "shop/app.ts";
  const rules = {
    legacy: !isRoot && !isIn(file, "shop/pricing/legacy") && target.startsWith("legacy/"),
    modern:
      isIn(file, "shop/pricing/modern") &&
      (isIn(target, "shop/pricing/legacy") || isIn(target, "shop/pricing/strangler")),
    api: !isRoot && !isIn(file, "shop/pricing") && isIn(target, "shop/pricing") && !isIn(target, "shop/pricing/api"),
  };
  return Object.entries(rules).flatMap(([rule, isBroken]) => (isBroken ? [`${rule}: ${file} -> ${target}`] : []));
}

function isIn(file: string, part: string): boolean {
  return file === `${part}.ts` || file.startsWith(`${part}/`);
}
