# The Robot Family

Practice for *Checkpoint 1*. A toy factory uses inheritance: `Robot`, `FlyingRobot`, `SingingRobot`, `FlyingSingingRobot`, `SwimmingSingingRobot` … Three ways to move and three voices are already nine classes, and a robot cannot change after it was built. Use **composition**: a robot *has* a
way to move and *has* a voice.

| Type | What it does |
| --- | --- |
| `interface Motion` | `String go(int meters)` |
| `interface Voice` | `String say(String words)` |
| `Parts` | makes the parts, see below |
| `Robot(String name, Motion motion, Voice voice)` | uses them |

**`Parts`**: `wheels()` gives `rolls 5 m`. `wings(int most)` gives `flies 5 m`, but never more than `most` meters. `silent()` says `...`, `loud()` says the words in capital letters with a `!`, and `twice(Voice voice)` says what the other voice says two times, with a space between.

**`Robot`**:

- `perform(int meters, String words)` returns `Bolt rolls 5 m: HI!`
- `with(Motion motion)` and `with(Voice voice)` return a **new** robot with the same name and another part. The old one stays as it is.
- a part that is `null` throws a `NullPointerException` in the constructor.

There is no `extends` anywhere. A new voice is one new method in `Parts`, or a lambda somewhere else, and works with every motion at once.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
