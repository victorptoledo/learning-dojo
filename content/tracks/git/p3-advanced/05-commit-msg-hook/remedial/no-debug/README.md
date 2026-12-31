# No Debug

Practice for *Commit Message Guard*. Write `pre-commit.sh`, a hook that Git runs before each commit, at the root of the
repository and without arguments. It refuses a commit that **adds** a line containing `DO NOT COMMIT` or `debugger;`:

```text
$ git commit -m "Try"
src/cart.js:12: debugger;
docs/todo.md:3: DO NOT COMMIT
pre-commit: remove the lines above, or use --no-verify
```

- Print each such line on stderr as `PATH:LINE: WORDS`, then the last line, and exit `1`. `LINE` is the number in the new
  version of the file, and `WORDS` is the part that matched: `DO NOT COMMIT` or `debugger;` (the first of them in the line).
- Without such a line, print nothing and exit `0`.
- Judge what is **staged**. A bad line that is only in the working tree does not matter, and neither does one that was
  in the last commit already or that this commit removes.
- Paths come in the order of `git diff`. The tests use text files and names without spaces.

> [!TIP]
> `git diff --cached -U0 --no-color --no-ext-diff --no-prefix` shows only the staged changes. In awk, a line that starts
> with `+++ ` names the file, `@@ -a,b +c,d @@` says that the next added line has number `c`, and each line with one `+`
> is an added line. Take care that an added line which itself starts with `++` is not read as a file name: a header comes
> only before the first `@@` of a file.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
