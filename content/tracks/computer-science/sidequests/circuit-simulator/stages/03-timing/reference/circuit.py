"""Combinational circuits from a text netlist: evaluation, equivalence, NAND form and timing."""

import itertools
from dataclasses import dataclass

GATES = {
    "AND": lambda bits: int(all(bits)),
    "OR": lambda bits: int(any(bits)),
    "XOR": lambda bits: sum(bits) % 2,
    "NAND": lambda bits: 1 - int(all(bits)),
    "NOR": lambda bits: 1 - int(any(bits)),
    "NOT": lambda bits: 1 - bits[0],
}


class CircuitError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class Gate:
    output: str
    kind: str
    inputs: tuple[str, ...]


class Circuit:
    def __init__(self, inputs: list[str], outputs: list[str], gates: list[Gate]):
        self.inputs = inputs
        self.outputs = outputs
        self.gates = {gate.output: gate for gate in gates}
        self.order = self._topological_order()

    def _topological_order(self) -> list[str]:
        order: list[str] = []
        state: dict[str, str] = {}

        def visit(signal: str, path: list[str]) -> None:
            if signal in self.inputs or state.get(signal) == "done":
                return
            if state.get(signal) == "open":
                start = path.index(signal)
                raise CircuitError(["cycle: " + " -> ".join(path[start:] + [signal])])
            state[signal] = "open"
            for source in self.gates[signal].inputs:
                visit(source, path + [signal])
            state[signal] = "done"
            order.append(signal)

        for signal in self.gates:
            visit(signal, [])
        return order

    def _values(self, inputs: dict[str, int]) -> dict[str, int]:
        problems = [f"missing input '{name}'" for name in self.inputs if name not in inputs]
        problems += [f"unknown input '{name}'" for name in sorted(inputs) if name not in self.inputs]
        problems += [f"input '{name}' must be 0 or 1" for name in self.inputs if name in inputs and inputs[name] not in (0, 1)]
        if problems:
            raise CircuitError(problems)
        values = {name: int(inputs[name]) for name in self.inputs}
        for signal in self.order:
            gate = self.gates[signal]
            values[signal] = GATES[gate.kind]([values[source] for source in gate.inputs])
        return values

    def evaluate(self, inputs: dict[str, int]) -> dict[str, int]:
        values = self._values(inputs)
        return {name: values[name] for name in self.outputs}

    def truth_table(self) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
        rows = []
        for bits in itertools.product((0, 1), repeat=len(self.inputs)):
            result = self.evaluate(dict(zip(self.inputs, bits)))
            rows.append((bits, tuple(result[name] for name in self.outputs)))
        return rows

    def equivalent(self, other: "Circuit") -> dict[str, int] | None:
        if sorted(self.inputs) != sorted(other.inputs) or sorted(self.outputs) != sorted(other.outputs):
            raise CircuitError(["the circuits have different inputs or outputs"])
        for bits in itertools.product((0, 1), repeat=len(self.inputs)):
            assignment = dict(zip(self.inputs, bits))
            if self.evaluate(assignment) != other.evaluate(assignment):
                return assignment
        return None

    def to_nand(self) -> "Circuit":
        gates: list[Gate] = []
        counter = itertools.count(1)
        names = set(self.inputs) | set(self.gates)
        prefix = "_n"
        while any(name.startswith(prefix) for name in names):
            prefix = "_" + prefix

        def fresh() -> str:
            return f"{prefix}{next(counter)}"

        def nand(output: str, *sources: str) -> str:
            gates.append(Gate(output, "NAND", tuple(sources)))
            return output

        def invert(source: str, output: str | None = None) -> str:
            return nand(output or fresh(), source, source)

        def and_of(sources: tuple[str, ...], output: str | None = None) -> str:
            return invert(nand(fresh(), *sources), output)

        def or_of(sources: tuple[str, ...], output: str | None = None) -> str:
            return nand(output or fresh(), *(invert(source) for source in sources))

        def xor2(a: str, b: str, output: str | None = None) -> str:
            middle = nand(fresh(), a, b)
            return nand(output or fresh(), nand(fresh(), a, middle), nand(fresh(), b, middle))

        for signal in self.order:
            gate = self.gates[signal]
            sources = gate.inputs
            if gate.kind == "NAND":
                nand(signal, *sources)
            elif gate.kind == "NOT":
                invert(sources[0], signal)
            elif gate.kind == "AND":
                and_of(sources, signal)
            elif gate.kind == "OR":
                or_of(sources, signal)
            elif gate.kind == "NOR":
                invert(or_of(sources), signal)
            else:  # XOR, folded left
                acc = sources[0]
                for index, source in enumerate(sources[1:], start=2):
                    acc = xor2(acc, source, signal if index == len(sources) else None)
        return Circuit(list(self.inputs), list(self.outputs), gates)

    def depth(self, signal: str | None = None) -> int:
        delays: dict[str, int] = {name: 0 for name in self.inputs}
        for name in self.order:
            delays[name] = 1 + max(delays[source] for source in self.gates[name].inputs)
        if signal is not None:
            if signal not in delays:
                raise CircuitError([f"unknown signal '{signal}'"])
            return delays[signal]
        return max((delays[name] for name in self.outputs), default=0)

    def critical_path(self, output: str) -> list[str]:
        if output not in self.gates and output not in self.inputs:
            raise CircuitError([f"unknown signal '{output}'"])
        path = [output]
        while path[-1] in self.gates:
            sources = self.gates[path[-1]].inputs
            path.append(max(sources, key=lambda source: (self.depth(source), -sources.index(source))))
        return list(reversed(path))


def parse(text: str) -> Circuit:
    problems: list[str] = []
    inputs: list[str] = []
    outputs: list[str] = []
    gates: list[Gate] = []
    defined: dict[str, int] = {}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        words = line.split()
        if words[0] in ("input", "output"):
            (inputs if words[0] == "input" else outputs).extend(words[1:])
            continue
        if len(words) < 3 or words[1] != "=":
            problems.append(f"line {number}: expected 'NAME = GATE INPUTS...'")
            continue
        name, kind, sources = words[0], words[2], tuple(words[3:])
        if kind not in GATES:
            problems.append(f"line {number}: unknown gate '{kind}'")
            continue
        if (kind == "NOT" and len(sources) != 1) or (kind != "NOT" and len(sources) < 2):
            problems.append(f"line {number}: {kind} takes {'1 input' if kind == 'NOT' else '2 or more inputs'}")
            continue
        if name in inputs:
            problems.append(f"line {number}: '{name}' is an input")
            continue
        if name in defined:
            problems.append(f"line {number}: '{name}' is already defined on line {defined[name]}")
            continue
        defined[name] = number
        gates.append(Gate(name, kind, sources))
    known = set(inputs) | set(defined)
    for gate in gates:
        for source in gate.inputs:
            if source not in known:
                problems.append(f"line {defined[gate.output]}: unknown signal '{source}'")
    for name in outputs:
        if name not in known:
            problems.append(f"output '{name}' is never defined")
    if not inputs:
        problems.append("no input line")
    if not outputs:
        problems.append("no output line")
    if problems:
        raise CircuitError(problems)
    return Circuit(inputs, outputs, gates)
