The best place to stop a secret is before it is committed: once pushed, it must be rotated,
not deleted. Write `pre-commit.sh`, a Git `pre-commit` hook in bash, at the top of the folder.

It is installed as `.git/hooks/pre-commit` and finds the scanner as the command
`secretscan` on the `PATH` (on your machine, a two-line wrapper around
`python /path/to/secretscan.py`). The hook only uses the command line you built in stage 3:

```text
git show ":<path>" | secretscan scan --stdin-name "<path>"
```

## What it does

- Scans every **staged** file that was added, copied, modified or renamed (under its new name),
  one call per file, reading the **index** with `git show ":<path>"`. The file on disk may
  differ: what matters is what the commit would hold. Deleted files are not scanned, and a
  commit with nothing staged calls nothing.
- Handles any file name: spaces, accents, even newlines. Read the names with
  `git diff --cached --name-only --diff-filter=ACMR -z` and `read -r -d ''`.
- Scans **every** file before deciding, so the author sees every finding at once.
- When the scanner exits `1`, it prints the findings on `stderr`; when any file had findings,
  it prints a line with `commit blocked` and how to fix it, and exits `1` so Git stops the
  commit.
- **Fails closed:** when the scanner exits with anything else (`2`, or `127` because it is
  not installed), it names the file on `stderr` and blocks the commit too. A hook that lets
  everything through when it breaks is worse than no hook, because people trust it.
- Exits `0` otherwise.

The tests run real `git commit` calls in a repository they build, with a stand-in
`secretscan` first on the `PATH` that records each call and what it read (there is no Python on
`dojo-linux`). ShellCheck must be clean.

> [!TIP]
> `output=$(git show ":$path" | secretscan scan --stdin-name "$path")` then `code=$?` gives the
> scanner's exit code, since it is the last command of the pipeline. `git commit --no-verify`
> skips the hook: that is a decision for a person to make, never for the hook.
