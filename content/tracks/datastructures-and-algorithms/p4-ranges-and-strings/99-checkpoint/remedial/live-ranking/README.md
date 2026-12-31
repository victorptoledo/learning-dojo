# The Live Ranking

Practice for *Checkpoint 4*. A game with 100 000 players shows everybody their place, and the points change every second. Sorting all players after each change is too slow. Write `LiveRanking`. Points go from `0` to `maxPoints`.

```java
var ranking = new LiveRanking(1_000);
ranking.set("ada", 50);
ranking.set("linus", 80);
ranking.set("grace", 80);
ranking.place("linus");    // 1
ranking.place("ada");      // 3: two players have more points
ranking.pointsAt(3);       // 50
ranking.set("ada", 90);
ranking.place("ada");      // 1
```

| Method | What it does | Cost |
| --- | --- | --- |
| `set(player, points)` | adds the player or changes the points. Points outside `0 … maxPoints` throw `IllegalArgumentException` and change nothing | O(log maxPoints) |
| `place(player)` | 1 + how many players have **more** points. An unknown player: `NoSuchElementException` | O(log maxPoints) |
| `pointsAt(place)` | the points of the player at that place when all are in order, from `1` to the number of players. Another place: `IndexOutOfBoundsException` | O(log maxPoints) or its square |

Do not sort players: **count** them. A **Fenwick tree** has for each number of points how many players have it. `place` is a sum over a range, and `pointsAt` looks for the point where the running count reaches a target: the place 1 from the top is the place `n`
from the bottom. A `HashMap` remembers the points of each player, so that `set` can take the old points out of the tree.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
