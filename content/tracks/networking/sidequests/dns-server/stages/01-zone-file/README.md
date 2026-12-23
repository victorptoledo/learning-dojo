Write `parse_zone(text, origin=None) -> Zone`. `Record` and `Zone` are given.

```text
$TTL 1h
@       IN SOA ns1 admin.example.com. (
            2026120101 ; serial
            1d 2h 2w 5m )
        IN NS  ns1
ns1        A   192.0.2.1
www   300  CNAME @
```

**Entries.** One per line; parentheses let one continue over several lines. A `;` begins a comment, except between quotes. Empty lines are ignored.

- `$ORIGIN name` changes the origin and `$TTL time` the default TTL, from there on. Any other `$` word is an error.
- A record is `name [TTL] [IN] TYPE data`, with the TTL and `IN` in any order. When the line begins with a space, the name is the one of the record before.
- Names in the file: with a final dot they are complete; without one, the origin is added. `@` is the origin. A relative name without an origin is an error. The parameter `origin` is a complete name, with or without a final dot.
- Times are numbers with an optional `S`, `M`, `H`, `D` or `W`, in upper or lower case (one unit only).

**Results.** Names are stored in lower case, complete and without the final dot. Each label has 1 to 63 letters, digits, `-` or `_`, and does not begin or end with `-`; only the first can be `*`. A
name has at most 253 characters. `value` is text:

| Type | `value` |
| --- | --- |
| `A`, `AAAA` | the address as `ipaddress` writes it |
| `CNAME`, `NS` | the name |
| `MX` | `10 mail.example.com` (0 to 65535) |
| `TXT` | the strings (with or without quotes), joined with nothing between |
| `SOA` | `ns1.example.com admin.example.com 2026120101 86400 7200 1209600 300` |

`Zone.origin` is the name of the first record, and `Zone.records[name][type]` is the list of records in file order. A record with a value that is already in its list is dropped.

**Errors** are `ValueError`. Those of an entry begin with `line N: `, where N is the line where the entry starts, or the line of the bad quote or parenthesis: unknown types or directives, no TTL (neither its own nor a default), wrong
data or number of values, a quote or parenthesis without its pair. For the whole zone: it is empty; its origin does not have exactly one `SOA` and at least one `NS`; a name is outside of it; another name has a `SOA`; a
name with a `CNAME` has any other record.
