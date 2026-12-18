"""A theory lab: finite automata, Turing machines, SAT and interleavings. See README.md."""

from collections import deque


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
