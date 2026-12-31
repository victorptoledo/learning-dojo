# The Migration Plan

Practice for *Canary Judge*. A database changes with small scripts that run in order, on every server exactly once. Tools such as Flyway do this. Write the heart of such a tool: `Migrations.plan(Map<String, String> files, List<Applied> history)`.

`files` has the file names and their texts. A good name is `V7__add_email.sql` or `V7.1__fix_index.sql`: a `V`, a version (numbers with dots), **two** underscores, a description with letters, digits and `_`, and `.sql`. `history` is the table in the database: an `Applied(version, checksum)` for each script that has run, in the order in
which they ran.

- The checksum is the CRC32 of the text in UTF-8. Before that, `\r\n` becomes `\n`: a checkout on Windows is not a change.
- Versions are compared as **numbers**: `V10` comes after `V9`, and `V2.1` after `V2`. `V2.0` and `V2` are the same version, and so are `V02` and `V2`.

It returns a `Plan(pending, problems)`. `pending` has the names of the files that must run, in order. With any problem, `pending` is empty: do nothing before a person has looked at it. The problems are sorted as text:

| Problem | Text |
| --- | --- |
| a wrong name | `bad name: notes.sql` |
| two files with the same version | `version 2 is there twice` |
| a script that ran has another text now | `version 2 was changed after it ran` |
| a script that ran is not there | `version 2 is missing` |
| a new file has a lower version than the last one that ran | `version 2 comes too late` |

In the texts a version is written as short as possible: `2` for `V02.0`, `2.1` for `V2.1.0`. "The last one" is the highest version in the history. For a version that is there twice, there are no other problems.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
