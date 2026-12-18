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


def threats(model):
    raise NotImplementedError("todo: write threats")


def open_threats(model, mitigations):
    raise NotImplementedError("todo: write open_threats")
