Write the two tools of an incremental migration.

**`Strangler`**, the facade in front of both systems:

| Member | Does |
| --- | --- |
| `setRollout(prefix, percent)` | sends `percent` of users on that path to the new system; the prefix starts with `/`, the percentage is 0 to 100 (`IllegalArgumentException` otherwise) |
| `bucket(userId)` (static) | `Math.floorMod(userId.hashCode(), 100)`: the same user always lands in the same bucket |
| `route(path, userId)` | `"new"` or `"legacy"`. The **longest** prefix that covers the path decides (a prefix covers itself and what is below it: `/orders` covers `/orders/42`, not `/ordersx`); a user goes to the new system when their bucket is below its percentage. No prefix: legacy |

**`ParallelRun<T>`**, to prove the new code before trusting it:

| Member | Does |
| --- | --- |
| `run(label, legacy, candidate)` | calls both and **returns the legacy result**; a different candidate result (`Objects.equals`) or an exception from it is a mismatch |
| `samples()`, `mismatches()` | counts |
| `recentMismatches()` | the last `KEEP` (5) descriptions, oldest first: `q2: expected 20, got 21` or `q3: candidate failed: boom` |
| `readyToSwitch(minSamples, maxMismatchRate)` | enough samples, and mismatches / samples at most the rate |
