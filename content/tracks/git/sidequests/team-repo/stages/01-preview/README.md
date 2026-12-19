`team.sh preview REPO SOURCE TARGET`: what would `git merge SOURCE` do on `TARGET`? Answer
without checking anything out, without touching the index or the working tree, and without
moving a ref. `SOURCE` and `TARGET` are any revisions.

| Case | Output | Exit |
| --- | --- | --- |
| `SOURCE` is already in `TARGET` | `up to date: SOURCE is already in TARGET` | 0 |
| `TARGET` is an ancestor of `SOURCE` | `fast-forward: TARGET can move to SOURCE` | 0 |
| a merge without conflicts | `clean: SOURCE merges into TARGET without conflicts` | 0 |
| conflicts | one line per conflict, `conflict KIND PATH...`, sorted by path | 1 |

`KIND` is what Git calls it: `content`, `add/add`, `modify/delete`, `rename/delete`... Git
2.38 can merge two commits in memory and write only objects:
`git merge-tree --write-tree TARGET SOURCE` exits 1 on conflicts and, after the tree id and the
conflicted paths, prints messages such as `CONFLICT (modify/delete): docs/setup.md deleted in...`.
With `-z` the messages come as structured fields, easier to read without guessing at spaces in
names: read `man git-merge-tree`, "OUTPUT".

Unknown revisions, a folder that is not a repository or a wrong number of arguments exit 2,
and so does an unknown command.
