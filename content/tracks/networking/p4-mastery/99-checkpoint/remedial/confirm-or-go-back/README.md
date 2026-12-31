# Confirm or Go Back

Practice for the *Final Exam*. The review was good, and the change is still wrong: it cuts your own connection, and nobody can repair it from here. Good routers have a safety net: you apply a change **for five minutes**, and when you do not confirm it, the router goes back by itself. Write the class `Router(config, clock, check)` in `router.py`. A
configuration is a dictionary with texts. `clock()` returns seconds, and `check(config)` returns a list of problems.

You edit a **candidate**, a copy. The **running** configuration changes only with a commit.

| Method | What it does |
| --- | --- |
| `set(key, value)`, `delete(key)` | change the candidate. An unknown key in `delete`: `KeyError` |
| `diff() -> list[str]` | the candidate against the running one, sorted by key: `+ dns 9.9.9.9`, `- mtu 1500`. For a changed value there are both lines, first `-` |
| `commit(comment="", minutes=None) -> int` | makes the candidate the running one and returns its number: 1 for the first commit, then 2, … |
| `confirm()` | keep it for good. Nothing to confirm: `ValueError` |
| `rollback(back=1)` | puts the configuration of `back` commits **before the running one** into the candidate. It is not running yet: look at `diff`, then `commit`. Too far: `ValueError` |
| `running` | a copy of the running configuration |
| `history` | a list of `(number, comment)`, the newest first. The start is `(0, "start")` |

- `commit` with problems from `check(candidate)`: raise `Refused` with these problems. Nothing changes, and the candidate stays, so that you can repair it.
- `commit` without any difference: `ValueError`.
- `commit(minutes=5)` must be confirmed. When `clock()` reaches the end of the 5 minutes, the router goes back to the configuration **before**: this is a new commit with the comment `not confirmed`. It throws away the candidate, too.
- While something waits, **another commit** confirms it: `commit()` for good, and `commit(minutes=…)` begins a new time. But when that also is not confirmed, the router goes back to the last configuration that was **confirmed**, not to the one in the middle.
- Nobody calls you when the time is over. So look at the clock at the beginning of **every** method, also for `running` and `history`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
