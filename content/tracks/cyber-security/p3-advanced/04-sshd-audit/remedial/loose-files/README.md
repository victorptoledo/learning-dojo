# Loose Files

Practice for *SSH Config Audit*. After somebody gets in with a small account, the next question is: which file helps to become more? Write `loose.sh DIR`, which looks at everything below `DIR` and prints one line for each finding: the level, the rule and the path **relative to** `DIR`.

| Level and rule | What |
| --- | --- |
| `HIGH writable` | a regular file that **everybody** may change (`o+w`) |
| `HIGH open-dir` | a directory in which everybody may create files (`o+w`) **without** the sticky bit. With it, as in `/tmp` (`1777`), people cannot delete the files of others |
| `MEDIUM suid` | a regular file with the setuid or the setgid bit that somebody may execute. It is only a hint: such a program must be on your list |
| `HIGH private-key` | a regular file with a name that ends with `.key` or `.pem`, or is `id_rsa` or `id_ed25519`, that the **group** or **others** may read or change |

- One file can have several findings. Sort all lines as text with `LC_ALL=C sort`.
- Do not follow links, and do not report them: a link always shows `777`, and that means nothing.
- `DIR` itself is not reported. Names can have spaces. A line break in a name becomes `?`, so that a name cannot make a false line in your report.
- Exit status: `1` when there is a `HIGH` finding, `0` otherwise, and `2` with a message on stderr when `DIR` is not a directory.

```text
HIGH private-key etc/server.key
MEDIUM suid usr/bin/passwd
```

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
