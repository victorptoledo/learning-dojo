# A Settings Chart

Practice for *A Production Release with Helm*. `chart/` belongs to the `portal` web app. The values are done; write two
templates.

**`templates/configmap.yaml`**: a ConfigMap named like the release with one entry in `data` for **every** key of
`.Values.settings`. Every value must be a string, also `true` and `30`.

**`templates/route.yaml`**: an HTTPRoute (`gateway.networking.k8s.io/v1`) named like the release, **only** when
`.Values.route.enabled`:

| Field | Value |
| --- | --- |
| `spec.parentRefs` | one entry, with `name` from `.Values.route.gateway` |
| `spec.hostnames` | every entry of `.Values.route.hosts`, in order |
| `spec.rules` | one rule, with one `backendRefs` entry: the Service named like the release, port `80` |

The dojo renders the release `portal` twice:

```text
default:  helm template portal chart
public:   helm template portal chart -f chart/values-public.yaml
```

Template pieces: `{{ .Release.Name }}`, `{{ if ... }} ... {{ end }}`, `{{ range $key, $value := .Values.settings }}`,
`{{ $value | quote }}`. A `-` inside the braces (`{{-`) removes the white space before them, new line included.

Why `quote`? `data` accepts only strings. Without the quotes, YAML reads `true` as a boolean and `30` as a number, and the
API server refuses the ConfigMap.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
