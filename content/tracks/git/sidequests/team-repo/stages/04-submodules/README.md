The shop vendors a library as a **submodule** in `vendor/lib`: the shop's commits record which
commit of the library they use. Two mistakes are common: pointing at a commit only one laptop
has (every other clone then fails to check it out), and having a different library commit
checked out than the one recorded (tests pass locally, fail in CI).

`team.sh bump REPO PATH REF` moves a submodule:

- `PATH` must be a submodule of `.gitmodules` (a trailing `/` is fine) and initialised; the
  index must have nothing staged.
- Fetch the submodule's `origin` with tags, and resolve `REF` there: a tag, a branch of
  `origin`, or a commit id.
- The commit must be **published**: contained in a tag or a branch of `origin`
  (`git for-each-ref --contains`). Otherwise exit 2 with `... is not published on PATH's remote`.
- Already recorded: print `PATH is already at REF`, commit nothing.
- Otherwise check it out in the submodule, and commit **only** that path:
  `Bump PATH to REF (<short id>)`, printed too. Other changes in the working tree stay as they were.

`team.sh subcheck REPO` prints one line per submodule, sorted by path, and exits 1 if any is not ok:

| State | When |
| --- | --- |
| `ok` | checked out at the recorded commit, which is published |
| `checked out <short>, HEAD records <short>` | the submodule's `HEAD` differs from what `HEAD` records |
| `not initialised` | the submodule has no checkout (a clone without `--recurse-submodules`) |
| `records an unpublished commit` | the recorded commit is on no branch or tag of the submodule's `origin` |

A repository without submodules prints nothing and exits 0.
