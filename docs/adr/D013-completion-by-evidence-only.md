# D013 Completion by evidence only; phases in order

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** method

## Context

In the first test, a setup lesson was completed by ticking it, and the learner reached later phases without finishing the P0 kata.

## Decision

- A lesson completes only by passing its quiz (80% by default, rounded up). A kata completes only when its tests pass. Nothing is ticked by hand.
- A node without its document and quiz (or its kata) is **under construction** and blocks what follows.
- A phase opens only when every node of the earlier phases is complete, besides each node's prerequisites.
- `--dev` can still mark and unmark nodes for testing.

## Consequences

- Progress means something. Quiz attempts are stored.

## Alternatives considered

- Let lessons without a quiz be marked read: rejected by the maintainer. Only node prerequisites: allowed skipping the P0 kata.
