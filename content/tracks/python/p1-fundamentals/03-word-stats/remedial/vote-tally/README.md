# Vote Tally

Practice for *Word Stats*. A club votes on paper, and the slips are typed in as they are:
`" Ada"`, `"ADA"` and `"ada "` are votes for the same person. Write three functions in
`votes.py`.

| Function | Returns |
| --- | --- |
| `clean(votes) -> list[str]` | Every vote in order, without spaces around it and case-folded; blank votes are dropped |
| `ranking(votes) -> list[tuple[str, int]]` | `(name, count)` for every name, most votes first; equal counts in alphabetical order |
| `by_initial(votes) -> dict[str, list[str]]` | Each first letter mapped to the **different** names that start with it, sorted; the keys in alphabetical order |

```python
votes = [" Ada", "grace", "ADA", "", "Alan ", "Grace", "ada"]
clean(votes)        # ['ada', 'grace', 'ada', 'alan', 'grace', 'ada']
ranking(votes)      # [('ada', 3), ('grace', 2), ('alan', 1)]
by_initial(votes)   # {'a': ['ada', 'alan'], 'g': ['grace']}
```

`votes` may be any iterable of strings, and it is never changed.

Tools: `str.strip`, `str.casefold`, `collections.Counter`, `sorted(..., key=...)` with a tuple,
a `dict` of sets.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
