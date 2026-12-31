# Needle in the Haystack

Practice for *Context Packer*. "Fits into the context" is not "will be found". So test it with your own model: hide one sentence, the **needle**, in a long text, and ask for it. Do this at many places and lengths. Write `haystack.py`. A size is the number of **words**.

**`build(filler, needle, words, depth) -> str`** makes a text with exactly `words` words, the needle included. `filler` is a list of sentences. Use them again from the start when they are over, and cut the last one when it is too long. `depth` says where the needle goes: 0.0 is the very beginning, 1.0 is the very end, and 0.5 is after half of the
filler words, rounded with `round`. But never in the middle of a sentence: go **back** to the start of the sentence that the place is in. (At depth 1.0 it is at the end, also when the last sentence was cut.) Everything is joined with one space. A needle that does not fit: `ValueError`.

**`run(model, filler, needle, question, answer, sizes, depths) -> dict[tuple[int, float], bool]`** asks the model for each size and depth: the prompt is the text, an empty line and the question. It is found when `answer` is in the reply, without case. An exception of the model counts as not found.

**`table(results) -> str`** shows it:

```text
words  0%  50%  100%
 1000  ok   ok    ok
 8000  ok    -    ok
```

The sizes go down and the depths go right, both sorted. Every column is as wide as its longest entry, right-aligned, with two spaces between. A pair without a result is `?`.

**`weak_depths(results) -> list[float]`** returns the depths, sorted, where fewer than **half** of the sizes were found. There, never put anything important.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
