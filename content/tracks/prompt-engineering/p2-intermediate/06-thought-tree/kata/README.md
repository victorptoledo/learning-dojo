# The Thought Tree

Tree of thoughts runs in your code: the model proposes next steps and judges partial
solutions, and a search decides what to explore. Write that search in `tot.py`. The model is
given to you as two functions, so the tests can play it:

- `propose(path) -> str`: the model's answer to "here are the steps so far, list a few
  possible next steps", one per line, often numbered or bulleted.
- `judge(path) -> str`: its answer to "can these steps still reach the goal?", ending in a
  verdict word (`sure`, `likely`, `impossible`) or a score such as `7/10`.

A `path` is a tuple of thoughts; the root is `()`. `Node(path, score)` and
`SearchResult(best, calls, solved)` are given.

| Function | Returns |
| --- | --- |
| `parse_proposals(text, limit)` | Up to `limit` thoughts, one per non-empty line, in order, with list markers removed (`1.`, `2)`, `-`, `*`, `•`, `Step 3:`, any case) and spaces stripped. A thought already seen is skipped. |
| `parse_score(text)` | The **last** verdict in the text as a number: `sure` 1.0, `likely` 0.5, `impossible` 0.0 (whole words, any case), or `N/10` (spaces allowed, decimals allowed) as N / 10, capped at 1.0. 0.0 when there is none. |
| `beam_search(propose, judge, *, depth, beam_width, branching, threshold=0.0, is_goal=None)` | The search below. `ValueError` if `depth`, `beam_width` or `branching` is below 1. |

The search, level by level, at most `depth` levels, starting with the beam `[root]`:

1. For each path in the beam, in order: call `propose(path)` once, take its first
   `branching` thoughts with `parse_proposals`, and for each new path (`path + (thought,)`)
   call `judge` once and `parse_score` the answer. Keep the child if its score is at least
   `threshold`.
2. If no child survived, stop.
3. Sort the children by score, highest first; equal scores keep the order they were made in.
4. If `is_goal` is given and some children are goals, return the first goal in that order,
   with `solved=True`.
5. The new beam is the first `beam_width` children. Its first node becomes the `best` if it
   scores at least as high as the best so far (so a deeper node wins a tie).

When the levels run out or nothing survives, return the best node (or `None` if no level
kept anything) with `solved=False`. `calls` counts every `propose` and `judge` call.

Run the tests with `uv run pytest`. There are 35 tests: 2 in `tests/test_visible.py` and 33
hidden ones, plus ruff.
