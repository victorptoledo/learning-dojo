# Sidequest: Routing laboratory

What happens if this fibre is cut? If I raise this cost, where does the traffic go, and does it fit? Operators of large networks ask these questions to a **model** before they ask them to the network. In this
sidequest you build one, in `lab.py`, and inside it, the same algorithms that run in the routers. Five stages:

1. **Topology:** a network in a text file, and its weak points.
2. **Shortest paths:** Dijkstra with ties, and the routing table of each node.
3. **Flooding:** routers that learn the map by themselves, with messages that arrive late, twice, or from a previous life.
4. **Forwarding:** packets that follow the tables, and the loops that appear for an instant while the tables change.
5. **What if:** the traffic on each link, with every possible failure, and a command line for the answer.

How it is checked: pytest calls the names in each stage README. Everything happens in memory. `ruff` checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask how you would change the costs, automatically, so that no failure overloads a link, and why real networks do that with
great care.
