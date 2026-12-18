"""An incident kit: threat models, risk, timelines, indicator sweeps and a response playbook. See README.md."""

CATEGORIES = {
    "S": "Spoofing",
    "T": "Tampering",
    "R": "Repudiation",
    "I": "Information disclosure",
    "D": "Denial of service",
    "E": "Elevation of privilege",
}
PER_ELEMENT = {
    "external": "SR",
    "process": "STRIDE",
    "store": "TID",
    "log": "TRID",
    "flow": "TID",
}


def _zone(model, element):
    for name, members in model.get("boundaries", {}).items():
        if element in members:
            return name
    return None


def threats(model):
    """STRIDE per element: every element, and every flow that crosses a trust boundary."""
    elements = model.get("elements", {})
    out = []
    for name, kind in elements.items():
        if kind not in PER_ELEMENT or kind == "flow":
            raise ValueError(f"{name}: unknown kind {kind!r}")
        out += [
            {"id": f"{name}:{c}", "element": name, "category": CATEGORIES[c]}
            for c in PER_ELEMENT[kind]
        ]
    for flow in model.get("flows", []):
        for end in (flow["from"], flow["to"]):
            if end not in elements:
                raise ValueError(f"{flow['name']}: unknown element {end!r}")
        if _zone(model, flow["from"]) != _zone(model, flow["to"]):
            out += [
                {
                    "id": f"{flow['name']}:{c}",
                    "element": flow["name"],
                    "category": CATEGORIES[c],
                }
                for c in "TID"
            ]
    return out


def open_threats(model, mitigations):
    return [t for t in threats(model) if not mitigations.get(t["id"])]
