# Sidequest: Supply chain guard

Attackers who get in try to erase their tracks; attackers who cannot get in come through your
dependencies and your CI. This sidequest builds the tools a small security team would want for
both, in `guard.py`, in four stages:

1. **Audit log:** entries chained by SHA-256 and checkpointed with an HMAC, so a changed,
   deleted or cut-off entry is found.
2. **Detection:** rules in the spirit of Sigma: field selections with modifiers, filters, and
   thresholds per key within a time window.
3. **SBOM:** components identified by package URLs, matched against advisories with semantic
   version ranges, ordered by severity.
4. **Policies:** GitHub Actions workflows and IAM policies checked for the mistakes behind
   real supply-chain incidents.

How it is checked: pytest imports `guard` and calls what each stage README names, with plain
dicts for events, SBOMs, workflows and policies; `ruff` checks the style. Run `uv run pytest`
locally.

When you are done, `[A]` copies a review prompt: ask an AI how an attacker with write access to
the log store could still defeat your audit log, and where the checkpoints should live.
