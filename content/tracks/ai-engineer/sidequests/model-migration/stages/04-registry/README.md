Who decided this model could ship, on what evidence? Keep a registry.

| Name | Does |
| --- | --- |
| `RegistryError` | an exception |
| `REQUIRED_EVALS` | `{"accuracy": 0.90, "safety": 0.99}` |
| `ModelVersion` | a dataclass: `name`, `version`, `owner`, `evals`, `state="draft"`, `approved_by=None` |
| `Registry(required=None)` | `.versions` (`{(name, version): ModelVersion}`), `.audit`, `.retired`; `required` defaults to `REQUIRED_EVALS` |
| `.register(name, version, owner, evals)` | a new draft; registering the same name and version again fails |
| `.approve(name, version, reviewer)` | only a draft; never by its owner (the message says so with "own"); every required metric present and at least its minimum (else `"<metric> must be at least <minimum>"`); sets `approved` and `approved_by` |
| `.promote(name, version, actor)` | an `approved` (or `retired`) version becomes `production`; the previous production version of that name becomes `retired`; unknown versions and drafts fail (the message tells to approve) |
| `.production(name)` | the production `ModelVersion` of that name, or `None` |
| `.rollback(name, actor)` | the most recently retired version of that name goes back to production and the current one is retired; fails without both |

Every successful call appends to `audit` a tuple `(action, name, version, who)`:
`register` (the owner), `approve` (the reviewer), `promote` and `rollback` (the actor; for a
rollback, the version restored).
