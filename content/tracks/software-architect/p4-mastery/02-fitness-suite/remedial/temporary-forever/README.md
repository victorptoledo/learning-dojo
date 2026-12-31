# Temporary Forever

Practice for *A Fitness Function Suite*. A shortcut is fine, when you know that it is one and when it ends. So this team has a rule. Every shortcut has a comment, and the comment has a **date**:

```java
// TEMPORARY until 2031-03-01 (ADR-12, ada): we read the old table, because the import is slow
```

Write a check that is red on the day after. `Shortcuts(LocalDate today, int warnDays)` has:

**`List<Shortcut> find(String file, String source)`** returns all of them in the order of the lines, as `Shortcut(file, line, until, adr, owner, reason)`. The first line is 1.

- The comment stands alone in its line or behind some code. Spaces around the parts do not matter, but the word `TEMPORARY` is always in capitals. `adr` is the number, here 12.
- Every comment with the word `TEMPORARY` that has **not** exactly this form throws an `IllegalArgumentException` with `FILE:LINE: write "// TEMPORARY until YYYY-MM-DD (ADR-N, owner): reason"`. Also a date that does not exist (`2031-02-30`) and an empty reason. A comment is what comes after the first `//` that is not inside of a text in `"quotes"`.

**`Report check(Map<String, String> files, Set<Integer> decisions)`** checks all files. `decisions` has the numbers of the decision records that exist. `Report(errors, warnings)` are two sorted lists of texts:

| | Text |
| --- | --- |
| error: `until` is before today | `A.java:7: over since 2031-03-01, ask ada` |
| error: the record is not there | `A.java:7: there is no ADR-12` |
| warning: it ends today or in the next `warnDays` days | `A.java:7: ends in 5 days, ask ada` |

A wrong comment is an error here too, with its message, and the other files are still checked. Sort by the name of the file, then by the **number** of the line: line 9 comes before line 10. For the same line, "over" comes before "there is no".

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
