"""Combinational circuits from a text netlist: parsing and evaluation."""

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
