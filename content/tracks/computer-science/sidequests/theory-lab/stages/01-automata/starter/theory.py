"""A theory lab: finite automata, Turing machines, SAT and interleavings. See README.md."""


class DFA:
    def __init__(self, states, alphabet, delta, start, accepting):
        raise NotImplementedError("todo: store and check the automaton")

    def accepts(self, word):
        raise NotImplementedError("todo: write accepts")

    def reachable(self):
        raise NotImplementedError("todo: write reachable")

    def product(self, other, mode):
        raise NotImplementedError("todo: write product")

    def shortest_accepted(self):
        raise NotImplementedError("todo: write shortest_accepted")

    def is_empty(self):
        raise NotImplementedError("todo: write is_empty")

    def equivalent(self, other):
        raise NotImplementedError("todo: write equivalent")

    def minimize(self):
        raise NotImplementedError("todo: write minimize")
