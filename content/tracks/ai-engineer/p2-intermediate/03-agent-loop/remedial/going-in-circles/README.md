# Going in Circles

Practice for *Agent Loop*. An agent that does not know what to do repeats itself, and each round costs money. A limit of 50 steps stops it much too late. A good loop notices the circle. Write `watch.py` with the class `Watch(repeats=3, budget=20)`. The loop asks it before every tool call:

**`before(name, arguments) -> Verdict`** returns `Verdict(action, reason)`. `action` is `"run"`, `"warn"` (do not run the tool, but give the model the reason as its result) or `"stop"` (end the whole loop). **`after(result)`** tells the watch what the tool that ran has returned.

Two calls are the **same** when the name and the arguments are equal. `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}` are equal, also deep inside, but `1` and `"1"`, or `1` and `true`, are not.

Check in this order:

1. The budget: after `budget` tools have run, `stop` with `budget of 20 calls is used up`.
2. The same call for the `repeats`-th time, **with the same result every time until now**: `warn` with `you have called search 2 times with these arguments and got the same result: try something else`. (The number is how often it gave this result.) A call that got a new result is no circle: looking again whether a build is ready is fine. Then its counting begins again with this new result as the first one.
3. A **circle of two**: the last four calls were A B A B, and now comes A: `warn` with `you are going back and forth between read and write`, the two names sorted. The results do not matter here. When both have the same name, name it only once: `… between read and read`.
4. The **third** warning in one task, of any kind, is a `stop` with the reason `three warnings`.

Calls that were not run (`warn`) do not count for the budget. But they count as "last calls" for rule 3, so that ignoring the warning gives the next one. Otherwise: `run`, with an empty reason.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
