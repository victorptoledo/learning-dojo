# Who Touched It

Practice for *History Report*. Write `touched.sh REPO PATH`. It tells the story of one file on the current branch, newest
commit first:

```text
$ bash touched.sh shop src/cart.sh
2026-11-14 Bea: Round prices
2026-11-02 Ada: Add cart
commits: 2
people: 2
```

- Each line is the **author date** (`YYYY-MM-DD`), the author's name and the subject. Only commits that changed `PATH`
  count.
- `people` is the number of **different author e-mail addresses**: somebody may write their name in two ways.
- A deleted file still has a history. A path without any commit prints `touched.sh: no history: PATH` on stderr, exit
  `1`.
- Not exactly two arguments: `usage: touched.sh REPO PATH` on stderr, exit `2`. The tests always give a repository with
  commits. `PATH` is relative to its root.

> [!TIP]
> `git log --format='%as %an: %s' -- "$path"` prints a line for each commit; `%ae` is the e-mail. The `--` tells Git that
> a path follows, which it needs for a file that no longer exists.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
