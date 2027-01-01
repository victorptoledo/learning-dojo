/** A trie of searched words with frequencies, prefix counts and suggestions. */
export class Autocomplete {
  /** The number of distinct words. */
  get size(): number {
    throw new Error("todo size");
  }

  /** The number of nodes, not counting the root. */
  get nodeCount(): number {
    throw new Error("todo node count");
  }

  /** Adds searches of the word. */
  add(word: string, times = 1): void {
    throw new Error("todo add");
  }

  /** How often the word was added, 0 if it is absent. */
  frequency(word: string): number {
    throw new Error("todo frequency");
  }

  contains(word: string): boolean {
    throw new Error("todo contains");
  }

  /** The number of distinct words that start with the prefix. */
  countWithPrefix(prefix: string): number {
    throw new Error("todo count with prefix");
  }

  /** At most k words with the prefix, the most frequent first, then alphabetical. */
  suggest(prefix: string, k: number): string[] {
    throw new Error("todo suggest");
  }

  /** Removes the word and the nodes that only it needed; false if it was absent. */
  remove(word: string): boolean {
    throw new Error("todo remove");
  }
}
