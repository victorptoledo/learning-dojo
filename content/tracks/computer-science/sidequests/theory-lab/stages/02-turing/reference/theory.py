"""A theory lab: finite automata, Turing machines, SAT and interleavings. See README.md."""

from collections import deque
from dataclasses import dataclass


class DFA:
    def __init__(self, states, alphabet, delta, start, accepting):
        self.states = set(states)
        self.alphabet = set(alphabet)
        self.delta = dict(delta)
        self.start = start
        self.accepting = set(accepting)
        if start not in self.states:
            raise ValueError(f"start state {start!r} is not a state")
        if not self.accepting <= self.states:
            raise ValueError("accepting states must be states")
        for state in sorted(self.states, key=repr):
            for symbol in sorted(self.alphabet):
                if (state, symbol) not in self.delta:
                    raise ValueError(f"no transition from {state!r} on {symbol!r}")

    def accepts(self, word):
        state = self.start
        for symbol in word:
            if symbol not in self.alphabet:
                raise ValueError(f"{symbol!r} is not in the alphabet")
            state = self.delta[(state, symbol)]
        return state in self.accepting

    def reachable(self):
        seen, queue = {self.start}, deque([self.start])
        while queue:
            state = queue.popleft()
            for symbol in sorted(self.alphabet):
                nxt = self.delta[(state, symbol)]
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return seen

    def product(self, other, mode):
        if self.alphabet != other.alphabet:
            raise ValueError("the alphabets differ")
        keep = {
            "and": lambda a, b: a and b,
            "or": lambda a, b: a or b,
            "diff": lambda a, b: a and not b,
        }[mode]
        start = (self.start, other.start)
        states, delta, queue = {start}, {}, deque([start])
        while queue:
            a, b = queue.popleft()
            for symbol in sorted(self.alphabet):
                nxt = (self.delta[(a, symbol)], other.delta[(b, symbol)])
                delta[((a, b), symbol)] = nxt
                if nxt not in states:
                    states.add(nxt)
                    queue.append(nxt)
        accepting = {
            (a, b) for a, b in states if keep(a in self.accepting, b in other.accepting)
        }
        return DFA(states, self.alphabet, delta, start, accepting)

    def shortest_accepted(self):
        symbols = sorted(self.alphabet)
        seen, queue = {self.start}, deque([(self.start, "")])
        while queue:
            state, word = queue.popleft()
            if state in self.accepting:
                return word
            for symbol in symbols:
                nxt = self.delta[(state, symbol)]
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((nxt, word + symbol))
        return None

    def is_empty(self):
        return self.shortest_accepted() is None

    def equivalent(self, other):
        return (
            self.product(other, "diff").is_empty()
            and other.product(self, "diff").is_empty()
        )

    def minimize(self):
        symbols = sorted(self.alphabet)
        live = self.reachable()
        block = {s: int(s in self.accepting) for s in live}
        while True:
            signature = {
                s: (block[s], *(block[self.delta[(s, c)]] for c in symbols))
                for s in live
            }
            numbering = {}
            refined = {
                s: numbering.setdefault(signature[s], len(numbering))
                for s in sorted(live, key=repr)
            }
            if len(numbering) == len(set(block.values())):
                break
            block = refined
        # Rename the blocks 0, 1, 2... in breadth-first order from the start.
        order, queue = {block[self.start]: 0}, deque([self.start])
        seen = {self.start}
        while queue:
            state = queue.popleft()
            for c in symbols:
                nxt = self.delta[(state, c)]
                order.setdefault(block[nxt], len(order))
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        name = {s: order[block[s]] for s in live}
        delta = {(name[s], c): name[self.delta[(s, c)]] for s in live for c in symbols}
        return DFA(
            set(name.values()),
            self.alphabet,
            delta,
            0,
            {name[s] for s in live if s in self.accepting},
        )


@dataclass
class Run:
    status: str
    steps: int
    tape: str
    head: int


class TuringMachine:
    """Rules, one per line: `state symbol -> new_state write move`, move is L, R or S."""

    def __init__(self, rules, start="q0", accept=("halt",), blank="_"):
        self.start = start
        self.accept = set(accept)
        self.blank = blank
        self.rules = {}
        for number, raw in enumerate(rules.splitlines(), start=1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 6 or parts[2] != "->":
                raise ValueError(
                    f"line {number}: expected 'state symbol -> state symbol move'"
                )
            state, read, _, new_state, write, move = parts
            if len(read) != 1 or len(write) != 1:
                raise ValueError(f"line {number}: symbols are one character")
            if move not in ("L", "R", "S"):
                raise ValueError(f"line {number}: move must be L, R or S")
            if (state, read) in self.rules:
                raise ValueError(f"line {number}: a second rule for {state} {read}")
            self.rules[(state, read)] = (
                new_state,
                write,
                {"L": -1, "R": 1, "S": 0}[move],
            )

    def run(self, tape, max_steps=10_000):
        cells = dict(enumerate(tape))
        head, state, steps = 0, self.start, 0
        while True:
            if state in self.accept:
                return Run("accepted", steps, self._tape(cells), head)
            rule = self.rules.get((state, cells.get(head, self.blank)))
            if rule is None:
                return Run("rejected", steps, self._tape(cells), head)
            if steps == max_steps:
                return Run("limit", steps, self._tape(cells), head)
            state, write, move = rule
            cells[head] = write
            head += move
            steps += 1

    def _tape(self, cells):
        written = [i for i, c in cells.items() if c != self.blank]
        if not written:
            return ""
        return "".join(
            cells.get(i, self.blank) for i in range(min(written), max(written) + 1)
        )


# Adds one to a binary number written on the tape, head on its first digit.
BINARY_INCREMENT = """
q0 0 -> q0 0 R   # find the end of the number
q0 1 -> q0 1 R
q0 _ -> q1 _ L
q1 1 -> q1 0 L   # carry
q1 0 -> halt 1 S
q1 _ -> halt 1 S
"""
