Players write `$C4M` and `fr33`. Fold look-alike characters, then hide what you find.

**Folding.** Before matching, every character of the words and of the text goes through the
same function: `A`-`Z` to lower case, then

| Character | `0` | `1` `!` | `3` | `4` `@` | `5` `$` | `7` |
| --- | --- | --- | --- | --- | --- | --- |
| Becomes | `o` | `i` | `e` | `a` | `s` | `t` |

Each character folds to exactly one, so positions in the folded text are positions in the
original. The words in matches are folded: `new WordFilter(List.of("b4d"))` reports `bad`.

| Method | Returns |
| --- | --- |
| `mask(text)` | the original text with every character that at least one match covers replaced by `*` |
| `coveredLength(text)` | how many characters at least one match covers (a `*` in the text that no match covers does not count) |

**Cost.** Linear in the text plus the matches. With the words `a`, `aa`, ... `aaaaa`, a text of
400,000 `a` has 2 million matches: marking each covered character for each match is
quadratic in the word length. Instead add `+1` at each match's start and `-1` after its end
in a **difference array**, and keep a running sum: a character is covered where it is above
zero.
