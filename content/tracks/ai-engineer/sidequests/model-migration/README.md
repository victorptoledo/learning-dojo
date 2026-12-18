# Sidequest: Model migration

Your support feature runs on a hosted model. The team wants to fine-tune an open-weight model
that would be cheaper and, on the eval set, as good. Getting there is a project of its own: the
Mastery checkpoint sized the GPUs, gated the release and rolled it out by buckets. This sidequest
covers the rest of it in `migration.py`, in five stages:

1. **Dataset:** training examples checked for format and length, near-duplicates removed, and a
   split by customer so the eval set never sees a conversation from training.
2. **Shadow:** the new model answers real requests on the side; a grader compares, and the
   Wilson lower bound says how much to trust the win rate.
3. **Experiment:** an A/B test sized before it starts, a check that the split is not broken, and
   a decision that lets a guardrail metric stop a winner.
4. **Configuration:** model, prompt, retrieval and sampling settings pinned, fingerprinted and
   diffed, so a change in quality can be traced to a change in configuration.
5. **Drift:** the population stability index between the traffic you evaluated on and the
   traffic you get now.

How it is checked: pytest imports `migration` and calls the functions and classes each stage
README names, with numbers you can redo by hand. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask an AI which of these five steps a team in a
hurry skips first, and what that has cost teams who skipped it.
