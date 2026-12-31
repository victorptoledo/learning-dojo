# The Short Way to Write It

Practice for the *Office Network*. An IPv6 address has 128 bits: eight groups of four hex digits. `2001:db8::1`, `2001:DB8:0:0::1` and `2001:0db8:0:0:0:0:0:0001` are the same one. So there is a rule for the **one** right way (RFC 5952). Write `six.py`, **without** the `ipaddress` module.

**`parse(text) -> int`** reads any correct way:

- eight groups with one to four hex digits, in any case, separated by `:`;
- `::` once at most, for one or more groups of zeros. It must stand for at least one group;
- the last two groups can be an IPv4 address: `::ffff:192.0.2.1`. (Strict: four numbers from 0 to 255 without leading zeros.)
- Everything else is a `ValueError`, also spaces, a zone (`%eth0`) and a prefix (`/64`).

**`short(value) -> str`** writes the right way:

- small letters, and no zeros at the beginning of a group;
- `::` for the **longest** run of zero groups, when it has at least **two** groups. The same length: the first one.

**`from_mac(prefix, mac) -> str`**: many machines make the second half of their address themselves. `prefix` is a `/64` such as `2001:db8:0:5::/64` (anything but `/64`, or with bits in the second half: `ValueError`). From the MAC address `52:54:00:12:34:56` comes `5054:00ff:fe12:3456`: put `ff:fe` into the middle, and turn over the second lowest bit of the first byte. (Because everybody
can see your card in this address, phones and laptops now use random ones.)

**`kind(text) -> str`**: `loopback` for `::1`, `unspecified` for `::`, `link-local` for `fe80::/10`, `private` for `fc00::/7`, `multicast` for `ff00::/8`, `documentation` for `2001:db8::/32`, `ipv4` for `::ffff:0:0/96`, and `global` for the rest of `2000::/3`. Everything else is `reserved`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
