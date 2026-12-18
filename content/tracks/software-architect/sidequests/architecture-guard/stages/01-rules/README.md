Write `Fitness`: dependency rules that a build can run, and a ratchet to adopt them on code
that already breaks them.

| Method | Does |
| --- | --- |
| `matches(pattern, className)` | a pattern ending in `..` matches that package and its subpackages (`shop.domain..` matches `shop.domain.Order`, not `shop.domainx.Other`); any other pattern is one class |
| `check(dependencies, rules)` | the `Violation`s, rule by rule in the given order, and within a rule sorted by `from` then `to`, each once |
| `ratchet(baseline, current)` | a `Verdict(pass, added, fixed, baseline)` |

**Rules.** A `FORBID` rule is broken by a dependency from a class matching `from` to a class
matching its target. An `ONLY` rule is broken by a dependency from a class matching `from` to a
class that matches neither `from` nor any allowed target.

**Ratchet.** Compare violation keys (`Violation.key()`): `added` are those not in the baseline,
`fixed` are baseline keys no longer found (both sorted); it passes when nothing was added. The
new baseline is the old one minus what was fixed: it only ever shrinks, so debt paid stays paid.
