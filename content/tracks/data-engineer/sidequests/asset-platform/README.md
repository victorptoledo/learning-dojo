# Sidequest: Asset platform

Leading a data platform means answering, every morning: what must run, what broke, is the
data right, what does it cost, and who owns each product. Modern orchestrators answer the
first questions by thinking in **assets** (tables and their partitions) instead of tasks. You
build the control plane in `assets.py`, in five stages:

1. **Assets:** daily-partitioned and unpartitioned assets, and a plan of exactly what is
   missing or older than what it reads.
2. **Runs:** a runner with retries and exponential backoff, where a failure stops only what
   depends on it.
3. **Observability:** volume anomalies with a robust score, schema drift, and distribution
   drift with the population stability index.
4. **Cost:** on-demand billing, cost per team, tables nobody reads, and when capacity pricing
   pays off.
5. **Products:** data products with semantic versions, consumer migrations and an ownership
   review.

How it is checked: pytest imports `assets` and calls what each stage README names; `ruff`
checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: give an AI your `plan` and ask what goes wrong
when a late-arriving event lands in a partition that was already built, and how partition
versions or data-aware scheduling deal with it.
