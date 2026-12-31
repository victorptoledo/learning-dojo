# Ten Percent of the Visitors

Practice for *Domain and Mail*. The magazine `mag.example.com` moves to a new host. Route 53 can answer the same name with
different values, in proportion to their **weights**. Finish `dns.yaml`:

| Record | Rule |
| --- | --- |
| `www.mag.example.com`, the old host | `CNAME` to `!Ref OldHost`, `SetIdentifier: old`, weight **90** |
| `www.mag.example.com`, the new host | `CNAME` to `!Ref NewHost`, `SetIdentifier: new`, weight **10** |
| both | TTL **60**, so that a change of the weights reaches people within a minute |
| `mag.example.com` | one `TXT` with the value `"v=spf1 -all"`: this domain sends no mail |

- The names use the `Domain` parameter: `!Sub "www.${Domain}"`.
- Every record goes in the zone with `HostedZoneId: !Ref Zone`.
- The value of a `TXT` has its own quotes inside the YAML string: `'"v=spf1 -all"'`.

Records with the same name and type are allowed only when each one has a `SetIdentifier`.

To finish the move, change 90/10 to 50/50 and then to 0/100. To go back, do the same in the other direction. DNS is not
exact: resolvers keep an answer for the TTL and share it with many people.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
