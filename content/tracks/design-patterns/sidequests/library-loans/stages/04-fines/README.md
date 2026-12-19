Every library fines differently, and the rules keep changing. Make a fine a strategy:
`FinePolicy` is a functional interface, `long cents(long daysLate)`, so a policy can be a lambda.

**Policies:**

| Member | Does |
| --- | --- |
| `none()` | always 0 |
| `perDay(cents)` | `days × cents`; negative cents is an `IllegalArgumentException` |
| `afterGrace(days)` | 0 up to `days` late, then this policy applied to the days after the grace; negative days is an `IllegalArgumentException` |
| `cappedAt(max)` | this policy, never above `max` |
| `plus(other)` | both added together, and 0 when not late at all |

The last three are default methods that return a new policy. The order matters, and the tests
check it: capping a policy that includes a fee is not the same as adding a fee to a capped one.

**`Fines(policies, clock)`** takes a policy for each `Member.Category` and today's date from the
clock:

- `due(member)` adds up the fines of the member's late loans that are not returned.
- `statement(member)` gives one line per late loan, by due date: `l1: 9 days, 350 cents`.
- A category without a policy is an `IllegalStateException`: `no fine policy for SENIOR`.

The tests wire `Fines` through your `Container` from stage 3, and run it on members from your
`Session`.

> [!NOTE]
> A strategy needs no class hierarchy when it is one function. The combinators here are
> decorators of that function, the same idea as `Comparator.thenComparing`.
