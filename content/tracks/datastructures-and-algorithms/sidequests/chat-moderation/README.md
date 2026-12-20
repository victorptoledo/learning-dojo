# Sidequest: Chat moderation

A game's chat receives thousands of messages a second. Moderation must find any of 5,000
banned words in each message, see through `fr33 $tuff`, hide what it finds, notice the same
spam pasted with small changes, and count strikes per player in ranges of ids. Searching each
word in turn, or keeping one counter per player in a loop, is far too slow.

Four structures, in the package `dojo.moderation`: an Aho-Corasick automaton, a difference
array, a suffix array with its LCP array, and a segment tree with lazy propagation. The KMP
and Fenwick katas of this phase are the warm-up: these go one step further.

- Ranges are half-open, `[lo, hi)`, as in the rest of the track.
- The hidden tests compare you with brute force on hundreds of random inputs, then time
  large ones: the costs in each statement matter.
- `mvn test` runs your own tests in `src/test/java`.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
