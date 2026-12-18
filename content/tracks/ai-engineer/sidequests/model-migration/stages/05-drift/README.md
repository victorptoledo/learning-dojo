The model was evaluated on last quarter's traffic. Notice when today's stops looking like it.

| Name | Does |
| --- | --- |
| `histogram(values, edges)` | counts per bin: bin `i` is `[edges[i], edges[i+1])`, the last bin is from the last edge up |
| `psi(expected, actual, epsilon=1e-4)` | population stability index of two lists of counts: Σ (aᵢ − eᵢ) × ln(aᵢ / eᵢ) over the bins' **shares**, each share at least `epsilon` (an empty bin would divide by zero), rounded to 4 decimals; different lengths, or a list that sums to 0, are a `ValueError` |
| `level(score)` | `"stable"` below 0.1, `"watch"` below 0.25, `"drift"` from 0.25 |
| `DriftMonitor(baseline, edges=(0, 50, 200, 1000), categorize=None)` | remembers the baseline texts' length histogram and, with `categorize(text) -> name`, their counts per category |
| `.check(current)` | `{"length": (psi, level)}` and, with categories, `"category": (psi, level)` over the categories of both, in sorted name order, a missing one counting 0 |

> [!NOTE]
> Drift is not failure: it says your evals no longer describe your traffic. The usual answer
> is to sample the new traffic into the eval set and run the evals again.
