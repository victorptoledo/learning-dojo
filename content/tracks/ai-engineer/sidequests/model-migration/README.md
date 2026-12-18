# Sidequest: Model migration

Your support feature runs on a hosted model. The team fine-tuned an open-weight model that
is cheaper and, on the eval set, as good. Moving production traffic to it is a project of its
own, and this sidequest walks through it in `migration.py`, in five stages:

1. **Capacity:** memory for the weights and the KV cache, GPUs needed and the largest batch,
   before anyone rents a GPU.
2. **Shadow:** the new model answers real requests on the side; a grader compares, and the
   Wilson lower bound says how much to trust the win rate.
3. **Canary:** a growing share of users, sticky by user, with automatic rollback on errors or
   latency.
4. **Registry:** versions with eval gates, approval by someone else, one production version,
   promotion and rollback, all audited.
5. **Drift:** the population stability index between the traffic you evaluated on and the
   traffic you get now.

How it is checked: pytest imports `migration` and calls the functions and classes each stage
README names, with numbers you can redo by hand; `ruff` checks the style. Run `uv run pytest`
locally.

When you are done, `[A]` copies a review prompt: ask an AI what your canary would miss if the
new model were worse only for one language, and how you would catch it.
