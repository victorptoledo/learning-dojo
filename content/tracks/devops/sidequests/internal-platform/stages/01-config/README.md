Configuration lives in layers, from the most general to the most specific:

```text
config/base.yaml                     every service, every environment
config/env/ENV.yaml                  one environment
config/services/SERVICE.yaml         one service
config/services/SERVICE.ENV.yaml     one service in one environment (optional)
```

`platform.sh config render SERVICE ENV` merges them in that order: a later file wins; objects
merge key by key (deep merge); lists and plain values are replaced whole (so `features: []` in
production really means none). `jq -s 'reduce .[] as $l ({}; . * $l)'` does exactly that merge,
once `yq -o=json` has turned the YAML into JSON. Print the result with keys sorted
(`jq -S .`), so the same input always gives the same bytes.

Then check it against `config/schema.yaml`: each dotted path under `required` must exist and have
its type, `string`, `number` or `boolean`; or `secret`, a reference such as
`${secret:orders-db-password}` that the deploy resolves later, **never a value**. On problems,
print nothing on stdout and one line per problem on stderr, in the schema's order, then exit 1:

```text
platform: broken staging: service.name must be a string
platform: broken staging: missing database.url
platform: broken staging: database.password must be a secret reference
```

A `SERVICE` or `ENV` with no file, or that is not a plain name such as `orders` (no `/`,
no `..`), exits 2.

`platform.sh config diff SERVICE ENV_A ENV_B` compares two renders, leaf by leaf (a list is one
leaf), sorted by dotted path, values as JSON:

```text
- cache.ttl: 60                   only in ENV_A
+ tracing.sample: 0.1             only in ENV_B
~ service.replicas: 1 -> 6        in both, different
```

No output when they are the same. `diff` does not check the schema: it shows what you have.
