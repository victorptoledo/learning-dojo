# Config Switch

Practice for *Checkpoint 2*. Write `switch.sh`, which replaces a configuration file safely:

```text
switch.sh NEW CURRENT          check NEW and put it in place of CURRENT
switch.sh --undo CURRENT       put the previous version back
```

**Switching**

1. Check `NEW`: every line is blank, a comment that starts with `#`, or `key=value`, where the key has only lower
   case letters, digits and `_`, and starts with a letter. For the **first** bad line print
   `switch.sh: NEW:LINE: bad line` on stderr (`NEW` as it was given, `LINE` its number) and exit `1`. `CURRENT` does not
   change.
2. When both files have the same content, print `unchanged` and stop there.
3. Copy the old `CURRENT`, if there is one, to `CURRENT.old`.
4. Put the new content in place **atomically**: copy it to a temporary file in the **same directory** as `CURRENT`
   and `mv` it. No temporary file may stay behind.
5. Print `switched`. `NEW` itself is left where it is.

**Undoing** moves `CURRENT.old` back to `CURRENT` and prints `restored`. Without a `CURRENT.old`, print
`switch.sh: nothing to undo` on stderr and exit `1`.

A wrong number of arguments prints `usage: switch.sh NEW CURRENT | --undo CURRENT` on stderr and exits `2`.

Why the same directory? `mv` inside one filesystem is a rename: a program that reads `CURRENT` sees the whole old
file or the whole new one, never a half.

Tools: `set -euo pipefail`, `awk '... { print NR; exit }'`, `cmp -s`, `mktemp "$CURRENT.XXXXXX"`, `cp`, `mv`,
`trap ... EXIT`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
