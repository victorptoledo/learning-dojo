# Photo Mirror

Practice for *Backup Job*. Write `mirror.sh SRC DEST`, a job that cron starts every hour. It copies the regular files
directly in `SRC` to `DEST`, and never deletes or overwrites a photo.

1. Create `DEST` when it is missing. Take the lock `DEST/.lock` with `flock`, **without waiting**. When another run
   holds it, print `mirror.sh: already running` on stderr and exit `75`.
2. Go through the files in byte order of their names:
   - not in `DEST`: copy it to a temporary name in `DEST`, compare the checksum of the copy with the original's, and
     only then give it its name. Print `copied NAME`;
   - in `DEST` with the same content: say nothing;
   - in `DEST` with **other** content: leave it alone and print `mirror.sh: conflict: NAME` on stderr.
3. At the end print `C copied, S same, X conflicts`. Exit `1` when there was a conflict and `0` otherwise.

`SRC` that is not a directory, or not exactly two arguments: `usage: mirror.sh SRC DEST` on stderr, exit `2`.

No temporary file may stay in `DEST`. Hidden files in `SRC` are skipped.

> [!TIP]
> `exec 9> "$dest/.lock"` opens the lock file for the rest of the script, and `flock -n 9` fails at once when somebody
> has it. The lock ends with the process, also after a crash, which a hand-made pid file does not give you.
> `sha256sum < file` prints a checksum without the name. With `LC_ALL=C`, `"$src"/*` is in byte order.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
