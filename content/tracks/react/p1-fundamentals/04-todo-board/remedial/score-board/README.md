# The Score Board

Practice for *Todo Board*. Two or more players, one page, one `useState`. Write it in `ScoreBoard.tsx`.

**`addPoint(scores, index)`** returns a **new** array with one point more for that player. It never changes its input: the
tests pass a frozen array.

**`<ScoreBoard players={["Ana", "Ben"]} target={3} />`** renders:

1. a `<ul aria-label="Scores">` with one `<li>` per player, with the text `Ana: 0` and a button `Point for Ana`;
2. a `<p role="status">`: `<name> wins!` when a player has reached the target, otherwise `First to <target> wins`;
3. a button `New game` that sets every score to 0. It is `disabled` while all scores are 0.

When somebody has won, every "Point for ..." button is `disabled`.

Store only the scores. "Who has won" and "has the game started" can be computed from them on every render. A second
`useState` for the winner would be one more thing to keep in step, and one more thing to forget in `New game`.

When the next state depends on the last one, pass a function: `setScores((scores) => addPoint(scores, index))`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
