// Orders for the coffee machine of the dojo.

export type CoffeeOptions = { milk?: boolean };

/** The sentence that orders one coffee. */
export function coffee(size = "", options: CoffeeOptions = {}): string {
  const name = size.trim().toLowerCase() || "medium";
  const extra = options.milk ? " with milk" : "";
  return `One ${name} coffee${extra}, please.`;
}

/** Prints one order per size in argv; "--milk" adds milk to all of them. */
export function main(argv: readonly string[], log: (line: string) => void = console.log): number {
  const milk = argv.includes("--milk");
  const sizes = argv.filter((word) => word !== "--milk");
  for (const size of sizes) {
    log(coffee(size, { milk }));
  }
  return sizes.length > 0 ? 0 : 1;
}
