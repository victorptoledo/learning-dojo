# Name Rules

Practice for the *Final Exam*. Write `rules.sh`, installed as `hooks/pre-receive` of a **bare** repository. Git runs it
once for each push, with one line for each ref on standard input:

```text
OLD-HASH NEW-HASH REFNAME
```

A hash of zeros as `OLD` means "created", and as `NEW` "deleted". Check **every** line and report each problem on stderr:

| Rule | Message |
| --- | --- |
| a branch is `main`, or `feature/…` or `fix/…` followed by lower case letters, digits and `-` | `rules: bad branch name: NAME` |
| nobody deletes `main` | `rules: main cannot be deleted` |
| no **new** file above 100,000 bytes, in any commit of the push, on any ref | `rules: too big: PATH` |

Only names of new or updated branches are checked: a badly named old branch may be deleted. Tags may have any name.
With a problem, exit `1`: Git then refuses the whole push. Otherwise print nothing and exit `0`.

"New" are the objects that the push brings and the server did not have:

```bash
git rev-list --objects "$new" --not --all |
    git cat-file --batch-check='%(objecttype) %(objectsize) %(rest)'
```

The output has one line for each object, for example `blob 120000 img/big photo.png`: type, size, and the path with its
spaces. Every version counts, also a big file that a later commit of the same push removes.

> [!TIP]
> Read the lines with `while read -r old new ref; do ... done`, and remember a problem in a variable. Do not use
> `exit 1` inside the loop: the later lines would never be checked. `[[ $new =~ ^0+$ ]]` recognises the zeros.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
