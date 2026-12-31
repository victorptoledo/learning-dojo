// Orders for the coffee machine of the dojo.

export type CoffeeOptions = { milk?: boolean };

/** The sentence that orders one coffee. */
export function coffee(size?: string, options: CoffeeOptions = {}): string {
  throw new Error("todo: write coffee()");
}

/** Prints one order per size in argv; "--milk" adds milk to all of them. */
export function main(argv: readonly string[], log: (line: string) => void = console.log): number {
  throw new Error("todo: write main()");
}
