Write the `DFA` class. `delta` is a dict from `(state, symbol)` to the next state; states can be
anything hashable, symbols are one-character strings.

| Method | Does |
| --- | --- |
| `DFA(states, alphabet, delta, start, accepting)` | stores sets and checks: `start` is a state, `accepting` are states, and there is a transition for every state and symbol (else `ValueError("no transition from 'b' on '1'")`, with `repr` of each) |
| `accepts(word)` | runs the word from `start`; a symbol outside the alphabet is a `ValueError` |
| `reachable()` | the set of states reachable from `start` |
| `product(other, mode)` | the automaton running both at once over pairs `(a, b)`, built from `(start, other.start)` with only the reachable pairs; a pair accepts for `"and"` when both do, `"or"` when either does, `"diff"` when `self` does and `other` does not; different alphabets are a `ValueError` |
| `shortest_accepted()` | the shortest accepted word, breadth first trying symbols in sorted order (so the first in that order among the shortest), or `None` |
| `is_empty()` | no word is accepted |
| `equivalent(other)` | same language: both differences are empty |
| `minimize()` | the minimal equivalent DFA: drop unreachable states, then split blocks (accepting or not) until every state of a block goes to the same blocks on every symbol (Moore's algorithm); name the blocks 0, 1, 2... in breadth-first order from the start, symbols in sorted order |

> [!TIP]
> Products give you everything else: L1 ⊆ L2 exactly when `L1 − L2` is empty, and two
> automata are equivalent when both differences are.
