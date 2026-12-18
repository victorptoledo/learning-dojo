Write `CouplingSmells.find(classes)`: for each class and method in order, feature envy then the
method's message chains; after all classes, the intimate pairs.

| Smell | Where | When | Detail |
| --- | --- | --- | --- |
| `feature-envy` | `Class.method` | the other class whose fields the method uses most (counting every use; ties to the alphabetically first) is used at least 3 times and more than its own class | `uses Customer 3x, its own class 1x` |
| `message-chain` | `Class.method` | a call with 3 or more dots | the call |
| `inappropriate-intimacy` | `A<->B` (A before B alphabetically) | A's methods use B's fields at least twice **and** B's use A's at least twice, both among the classes given | `2 and 2 accesses` (A's count first) |

> [!TIP]
> Each smell names its cure: a method that envies another class wants to move there; a chain
> wants the first object to offer what you need; two intimate classes want a field moved, or
> to become one.
