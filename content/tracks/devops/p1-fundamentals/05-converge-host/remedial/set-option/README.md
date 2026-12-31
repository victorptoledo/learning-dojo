# Set One Option, Once

Practice for *Converge a Host*. One resource instead of a whole host. Write `set-option.sh FILE KEY VALUE`, which makes
sure that FILE has the line `KEY=VALUE`, exactly once:

| Before | What it does | Output |
| --- | --- | --- |
| the line `KEY=VALUE` is there | nothing: it does not write the file | `ok: KEY` |
| there is a line `KEY=` with another value | replaces that line, in its place | `changed: KEY` |
| no line has that key, or the file does not exist | adds the line at the end | `changed: KEY` |
| the key is there two times or more | keeps the first place, with the new value, and removes the others | `changed: KEY` |

- Other lines, comments (`#KEY=...`) included, stay as they are and in order.
- `PORT` and `PORT_ADMIN` are different keys, and so are `PORT` and `EXPORT`.
- The value may hold `/`, `&` and spaces. That makes `sed` a trap; a loop with `read` and `printf` is safer.
- With a number of arguments other than 3, print `usage: set-option.sh FILE KEY VALUE` on stderr and exit 2.

Pieces: `while IFS= read -r line`, `[[ $line == "$key="* ]]`, an array of lines, `printf '%s\n' "${lines[@]}" > "$file"`.

The dojo also runs ShellCheck.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
