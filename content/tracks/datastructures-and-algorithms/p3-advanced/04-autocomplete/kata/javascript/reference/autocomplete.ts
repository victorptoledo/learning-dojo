interface Node {
  readonly children: Map<string, Node>;
  /** 0 when no word ends here. */
  frequency: number;
  /** The distinct words in this subtree. */
  words: number;
}

/** A trie of searched words with frequencies, prefix counts and suggestions. */
export class Autocomplete {
  private readonly root = newNode();
  private nodes = 0;

  /** The number of distinct words. */
  get size(): number {
    return this.root.words;
  }

  /** The number of nodes, not counting the root. */
  get nodeCount(): number {
    return this.nodes;
  }

  /** Adds searches of the word. */
  add(word: string, times = 1): void {
    requireWord(word);
    if (times < 1) {
      throw new RangeError("a word is searched at least once");
    }
    const added = this.contains(word) ? 0 : 1;
    let node = this.root;
    node.words += added;
    for (const character of word) {
      let child = node.children.get(character);
      if (!child) {
        child = newNode();
        node.children.set(character, child);
        this.nodes++;
      }
      node = child;
      node.words += added;
    }
    node.frequency += times;
  }

  /** How often the word was added, 0 if it is absent. */
  frequency(word: string): number {
    return this.walk(word)?.frequency ?? 0;
  }

  contains(word: string): boolean {
    return this.frequency(word) > 0;
  }

  /** The number of distinct words that start with the prefix. */
  countWithPrefix(prefix: string): number {
    return this.walk(prefix)?.words ?? 0;
  }

  /** At most k words with the prefix, the most frequent first, then alphabetical. */
  suggest(prefix: string, k: number): string[] {
    if (k < 0) {
      throw new RangeError("k cannot be negative");
    }
    const hits: { word: string; frequency: number }[] = [];
    const start = this.walk(prefix);
    const stack: [Node, string][] = start ? [[start, prefix]] : [];
    for (let entry = stack.pop(); entry; entry = stack.pop()) {
      const [{ children, frequency }, word] = entry;
      if (frequency > 0) {
        hits.push({ word, frequency });
      }
      for (const [character, child] of children) {
        stack.push([child, word + character]);
      }
    }
    return hits
      .sort((a, b) => b.frequency - a.frequency || (a.word < b.word ? -1 : 1))
      .slice(0, k)
      .map((hit) => hit.word);
  }

  /** Removes the word and the nodes that only it needed; false if it was absent. */
  remove(word: string): boolean {
    requireWord(word);
    if (!this.contains(word)) {
      return false;
    }
    let node = this.root;
    node.words--;
    let left = [...word].length;
    for (const character of word) {
      const child = node.children.get(character)!;
      child.words--;
      if (child.words === 0) { // from here on, the path led only to this word
        node.children.delete(character);
        this.nodes -= left;
        return true;
      }
      node = child;
      left--;
    }
    node.frequency = 0;
    return true;
  }

  private walk(text: string): Node | undefined {
    let node: Node | undefined = this.root;
    for (const character of text) {
      node = node.children.get(character);
      if (!node) {
        return undefined;
      }
    }
    return node;
  }
}

function newNode(): Node {
  return { children: new Map(), frequency: 0, words: 0 };
}

function requireWord(word: string): void {
  if (word === "") {
    throw new RangeError("a word is required");
  }
}
