# Sealed Parts

Practice for *Checkpoint 3*. Your program is 5 % your code and 95 % packages of other people. A **lock file** with hashes says exactly which ones. Write `parts.py`.

A line of the lock file looks like `left-pad==1.3.0 sha256:9f86d0…`. Empty lines and lines that begin with `#` do not count.

**`read_lock(text)`** returns a dict from the name to a `Part(version, digest)`. Names have no case, and `_`, `.` and `-` are the same: `Left_Pad` is `left-pad`. Raise `ValueError` with the number of the line, such as `line 3: …`, for a line with another form, a version that is not exact (only digits and dots are allowed, so no `>=1.0` and no `*`), a digest that is not 64 small hex
digits, and a name that is there twice.

**`verify(lock, files)`** compares the packages that were downloaded, a dict from the name to a pair `(version, content)` with `bytes`. It returns a sorted list of texts; empty means: install it.

| Problem | Text |
| --- | --- |
| in the lock, but not downloaded | `left-pad: missing` |
| downloaded, but not in the lock | `evil: not in the lock file` |
| another version | `left-pad: version 1.3.1 instead of 1.3.0` |
| the content has another hash | `left-pad: the content was changed` |

With another version, do not look at the content.

**`look_alikes(lock, famous)`** finds names that are **almost** a famous one: `reqeusts` instead of `requests`. Almost means that one letter was added, removed or replaced, or that two neighbours were swapped. The famous name itself is no problem. It returns a sorted list of pairs `(name, famous name)`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
