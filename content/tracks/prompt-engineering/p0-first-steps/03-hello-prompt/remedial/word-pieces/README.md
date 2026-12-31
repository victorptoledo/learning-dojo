# Word Pieces

Practice for *Hello, Prompt*. Why is a model bad at counting the letters in "strawberry"? Because it does not get letters. It gets **tokens**: pieces of words. Which pieces? Those that were often together in the training text. This is called *byte pair encoding*, and the idea is small. Write `pieces.py`.

**`learn(text, merges) -> list[tuple[str, str]]`** finds the pieces:

1. Cut the text into words at spaces and line breaks, and each word into single characters.
2. Count all pairs of neighbours, in all words. Count every place, so `a a a` has the pair `(a, a)` twice.
3. Take the most frequent pair (the same number: the smaller pair, as Python compares tuples). Join it **everywhere** to one piece, from left to right: `a a a` becomes `aa a`. Write the pair down.
4. Again, until there are `merges` pairs, or until no pair is there at least **twice**.

**`cut(word, pairs) -> list[str]`** uses the learned pairs on a new word: begin with single characters, and join the pairs in the order in which they were learned.

**`count(text, pairs) -> int`**: the number of pieces in all words of a text.

Now you can see it: a word that was frequent is one piece. A rare one is many, and so is every word of a language that was rare in the training text. That is why the same sentence costs more in some languages.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
