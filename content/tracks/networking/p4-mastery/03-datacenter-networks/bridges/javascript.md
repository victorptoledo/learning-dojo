---
from: javascript
status: draft
concept: "The network under your deployment"
from_way: "You deploy a container, and 'the network' is a hostname in process.env."
native_way: "Overlays, hashes, NAT and filters stand between that name and the other process."
sensei_tip: "An await inside a loop pays one round trip per turn: Promise.all, or one query, pays it once."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `hash(key) % n` | ECMP choosing a path |
| a reverse proxy in the dev server | a Service: one address, others behind |
| `await` in a `for` loop | latency multiplied by N |
| a bundler's alias | split-horizon DNS: the same name, another target |
