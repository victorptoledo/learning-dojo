# Time Sheet

Practice for *Sales Report*. Write `hours.sh [-p PROJECT] FILE`. `FILE` holds one line for each piece of work,
with fields separated by `;`:

```text
# person;project;minutes
ada;website;90
bruno;website;45
ada;app;30
```

Print the hours of each person with **two decimals**, sorted by name (byte order), then the total:

```text
$ bash hours.sh sheet.txt
ada 2.00
bruno 0.75
total 2.75
$ bash hours.sh -p website sheet.txt
ada 1.50
bruno 0.75
total 2.25
```

- Lines that start with `#` and blank lines are skipped.
- Minutes that are not a whole number: print `hours.sh: line N: bad minutes` on **stderr** (`N` counts every line
  of the file), skip the line and go on.
- Without any work, print only `total 0.00`.
- An unknown option, or not exactly one file: `usage: hours.sh [-p PROJECT] FILE` on stderr, exit `2`.

Tools: `getopts ':p:'`, `shift $((OPTIND - 1))`, `awk -F';' -v project="$project"`, `next`, `$3 !~ /^[0-9]+$/`,
`NR`, an array `minutes[$1] += $3`, `print ... > "/dev/stderr"`, `printf "%.2f"`.

> [!TIP]
> `for (name in minutes)` has no order. Let awk print the people, sort them, and print the total last: for
> example `print ... | "LC_ALL=C sort"`, then `close("LC_ALL=C sort")` before the total.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
