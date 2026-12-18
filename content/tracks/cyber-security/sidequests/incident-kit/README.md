# Sidequest: Incident kit

Security leadership is mostly method: decide what can go wrong, rank it, and when it does go
wrong, work from evidence in a fixed order. You build that method as code in `incident.py`, in
five stages:

1. **Threat model:** STRIDE per element over a data-flow diagram, with trust boundaries.
2. **Risk:** a likelihood × impact matrix, residual risk after a control, and remediation
   deadlines tracked for a vulnerability backlog.
3. **Timeline:** events from sources in other time zones and with wrong clocks merged into one
   UTC timeline; time to detect, contain and recover; hashes for chain of custody.
4. **IOC sweep:** indicators of compromise loaded from a shared list (defanged, commented) and
   searched for in DNS, network, proxy and file artifacts.
5. **Playbook:** an incident that moves through detection, triage, containment, eradication,
   recovery and closure, each step with its evidence.

How it is checked: pytest imports `incident` and calls what each stage README names, with plain
dicts and lists; `ruff` checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: give an AI your threat model and ask which
threats STRIDE per element misses for this system, and which of your playbook rules would slow
a real team down at 3 AM.
