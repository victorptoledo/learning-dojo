# Which Line Helps?

Practice for *Prompt Optimiser*. Prompts only grow. After each mistake somebody adds a line, and nobody dares to take one away. But every line costs tokens in every call, and it takes attention from the others. So measure: remove one line, and look at the score. This is called an **ablation**. Write `ablation.py`. A prompt is a list of lines, and `score(lines)`
returns a number from 0 to 1.

**`effects(lines, score) -> list[Effect]`** tries the prompt without each line: `Effect(line, effect)`, where `effect` is the score of the whole prompt minus the score without this line. Positive: the line helps. Negative: it **hurts**. They are sorted by the effect, the most useful first, and the same effect by the place in the prompt.

**`shorten(lines, score, tolerance=0.0, keep=()) -> Shortened`** removes lines, one after the other:

1. Try to remove each line that is left. Take the one whose removal gives the **best** score. The same score: the **longest** line, because it saves the most, and then the first one.
2. It must not be worse than the score of the **original** prompt minus `tolerance`. So small losses cannot add up. When the best one is worse, stop.
3. Again, with the shorter prompt.

Lines in `keep` are never removed, also when they seem to do nothing: "never give medical advice" helps in no normal test.

`Shortened` has `lines`, `removed` (in the order of their removal), `before` and `after` (scores), and `calls`: how often `score` was called. Every call costs real money, so never score the same list of lines **twice**: remember the results. The two functions have no common memory. Two equal lines are two different places in the list. Removing one of
them gives the same prompt as removing the other, so that is also only one call.

Compare two scores with a difference of at most `1e-9` as equal.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
