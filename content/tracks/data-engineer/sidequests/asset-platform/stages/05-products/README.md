Treat key tables as **data products**: versioned, owned, with known consumers.

| Name | Does |
| --- | --- |
| `required_bump(old_schema, new_schema)` | `major` for a breaking drift, `minor` when columns were only added, `patch` otherwise |
| `check_release(old, new)` | for `{"version": "X.Y.Z", "schema"}` releases: `{"required", "declared", "ok"}` |
| `migration_status(consumers, latest_major, sunset, today)` | `{"migrated", "pending", "overdue", "can_retire"}` |
| `review_products(products)` | sorted `(product, issue)` pairs |

**Releases.** A version that is not three numbers is a `ValueError`; so is a new version that
is not greater ("the version must grow"). The declared bump is `major` if the first number grew,
else `minor` if the second did, else `patch`; it is `ok` when it is at least the required one.

**Migrations.** `consumers` maps a consumer to the major version it reads. `migrated` and
`pending` are sorted names at or above, and below, `latest_major`; `overdue` is `pending` once
`today` is past `sunset` (else empty); the old version `can_retire` when nothing is pending.

**Review.** Products are `{"name", "owner", "consumers", "inputs", "slo"}`; the issues are
`no-owner` (missing or empty), `no-consumers`, `unknown-input:<name>` for an input that is not a
product, and `no-slo`.
