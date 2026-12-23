# BGP Best Path

Your company has two internet providers and a direct link to a partner. All three announce routes
to the same places. Which one do you use, and what do you tell each of them? That is BGP: not the
shortest path, but the path your **policy** prefers. Write its decisions in `bgp.py`. The
`ipaddress` module is allowed, and `Route` and `Roa` are given.

`Route.as_path` is a tuple of AS numbers, the neighbour's first and the **origin** last.

## 1. `validity(roas, route) -> str`

RPKI origin validation. A `Roa(prefix, max_length, asn)` says which AS may announce a prefix, and
how specific the announcements may be. A ROA **covers** a route when the route's prefix is inside
the ROA's.

- no ROA covers it: `not-found`;
- one of those that cover it has the same AS as the origin, and the route's prefix length is at most
  `max_length`: `valid`;
- otherwise `invalid`.

## 2. `best(routes) -> Route`

The best of several routes to the **same** prefix. Apply the steps in order, keeping only the
winners of each, until one is left:

1. highest `local_pref`;
2. shortest `as_path`;
3. lowest `med`, but compared **only between routes from the same neighbour AS** (the first in the
   path): drop a route if another one left from the same neighbour AS has a lower `med`;
4. lowest `igp_cost` (the nearest exit from your network, called hot-potato routing);
5. lowest `neighbour` address, compared as a number.

(Real routers have a few more steps.) An empty list is a `ValueError`.

## 3. `Speaker(asn, relations, roas=())`

A router of your AS. `relations` maps a neighbour's address to `"customer"`, `"peer"` or
`"provider"`.

- `receive(route)` stores what a neighbour announces; a new route for the same prefix **replaces**
  that neighbour's old one. An unknown neighbour is a `ValueError`. A route is **rejected** when your
  own `asn` is in its `as_path` (a loop) or its RPKI validity is `invalid`; a rejected route
  still removes the old one. The accepted route gets a `local_pref` by relation, whatever it said:
  customer 300, peer 200, provider 100.
- `withdraw(neighbour, prefix)` forgets one route; an unknown one is fine.
- `neighbour_down(neighbour)` forgets everything from that neighbour (the session dropped).
- `table() -> dict[str, Route]`: the best route of each prefix.
- `lookup(address) -> Route | None`: the best route of the **longest** prefix that contains the
  address. It wins even against a shorter prefix with a much better `local_pref`.

## 4. `announce(neighbour) -> list[Route]`

What you tell a neighbour, sorted by prefix text. Only best routes are announced, never back to the
neighbour they came from, and following the money:

- to a **customer**: everything;
- to a **peer** or a **provider**: only routes learned from **customers**. Announcing a provider's
  routes to another provider is a *route leak*: you offer to carry the internet for free, and the
  internet may accept.

Each announced route has your `asn` added at the front of the path, `local_pref` 100, `med` 0 and
`igp_cost` 0; `neighbour` stays as it was (where you learned it).

There are 3 tests in `tests/test_visible.py` and more hidden ones.
