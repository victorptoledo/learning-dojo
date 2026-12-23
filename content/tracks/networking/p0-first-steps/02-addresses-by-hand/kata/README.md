# Addresses by Hand

`192.168.0.10` and `3c:22:fb:12:9a:01` are only ways to write numbers: an IPv4 address is 32
bits, a MAC address 48. Every router and switch works on the numbers. Write both conversions in
`addresses.py`, **without the `ipaddress` module** (you will use it from the next phase on).

## 1. `parse_ipv4(text) -> int` and `format_ipv4(value) -> str`

- `parse_ipv4("192.168.0.10")` is `3232235530`: the first number is the most significant byte.
- Only the strict form is valid: exactly four decimal numbers from 0 to 255, plain digits `0-9`,
  no spaces, no signs and **no leading zeros** (`010` is 8 for some programs and 10 for others,
  which has caused real security bugs). Anything else is a `ValueError`.
- `format_ipv4` is the inverse; a value outside 0 to 2³²−1 is a `ValueError`.

## 2. `parse_mac(text) -> int` and `format_mac(value) -> str`

- Six groups of exactly two hexadecimal digits, separated by `:` or by `-` (not a mix), in upper
  or lower case. Anything else is a `ValueError`.
- `format_mac` writes lower case with colons; a value outside 48 bits is a `ValueError`.

## 3. `kind(text) -> str`

What an IPv4 address is for. Check the blocks in this order:

| Block | `kind` |
| --- | --- |
| `255.255.255.255` | `broadcast` |
| `127.0.0.0/8` | `loopback` |
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | `private` |
| `169.254.0.0/16` | `link-local` |
| `100.64.0.0/10` | `shared` |
| `224.0.0.0/4` | `multicast` |
| anything else | `public` |

`/12` means "the first 12 bits are fixed": compare them by shifting the rest away.

There are 3 tests in `tests/test_visible.py` and more hidden ones.
