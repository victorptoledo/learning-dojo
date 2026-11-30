# Sidequest: Service split

"Let's move to microservices" is usually decided on a whiteboard. The costs are countable:
tables that two services would both write, reads that become API calls, calls per request that
become network round trips, and availabilities that multiply. You write `Split`, which measures
a candidate split of a monolith's modules into services, in four stages:

1. **Data:** tables written by more than one service, reads of another service's tables, and
   tables nobody writes.
2. **Calls:** the module calls a split puts on the network, per request, and the chatty pairs.
3. **Flows:** the latency and availability of a user request under the split.
4. **Advice:** candidates ranked against a latency budget, with the reasons for each rejection.

How it is checked:

- The starter of each stage declares the records it uses (`Module`, `Call` and `CallReport`,
  `Flow` and `FlowReport`, `Ranking`); the tests describe a shop monolith and three candidate
  splits (all in one, one service per module, and a coarser one) and compare exact findings and
  records.
- Plain Java 25, no libraries. `src/test` is yours.

When you are done, `[A]` copies a review prompt: ask an AI what these numbers leave out (team
ownership, deploy independence, data migration) and how you would weigh them.
