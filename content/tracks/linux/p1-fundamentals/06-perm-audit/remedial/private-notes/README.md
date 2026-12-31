# Private Notes

Practice for *Permission Audit*. Write `lock.sh [-n] DIR`. It makes everything inside `DIR` private to its
owner.

- For each regular file and directory **inside** `DIR` that gives **any** permission to the group or to
  others, take away all of those permissions (`chmod go=`). The owner's permissions stay as they are.
- Print one line for each of them, `closed PATH`, with the path relative to `DIR`, in byte order
  (`LC_ALL=C sort`). `DIR` itself and symbolic links are left alone.
- With `-n` (a dry run) change nothing, and print `open PATH` instead.
- When everything is private already, print `all private`.
- The exit status is `0` in all these cases.

```text
$ bash lock.sh -n notes
open diary.txt
open work
$ bash lock.sh notes
closed diary.txt
closed work
```

Not exactly one directory after the optional `-n`: `usage: lock.sh [-n] DIR` on stderr, exit `2`.

> [!TIP]
> `find -perm /077` matches when **any** of those bits is set; `-perm -077` needs all of them. Collect the paths
> before you change them. `find "$dir" -mindepth 1 \( -type f -o -type d \) ... -printf '%P\n'` prints paths
> relative to `$dir`. The tests use names with spaces, never with line breaks.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
