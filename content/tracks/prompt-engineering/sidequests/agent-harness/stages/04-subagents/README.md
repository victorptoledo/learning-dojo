Hand work to sub-agents without flooding the orchestrator's context.

| Name | Does |
| --- | --- |
| `brief(task, context, constraints, output)` | `<task>`, `<context>` (one `- item` line each), `<constraints>` (likewise, left out when empty) and `<output>` sections, each tag on its own line around its text, sections separated by a blank line |
| `summarize(text, max_tokens)` | the text if it fits, else its first `max_tokens × 4 − 1` characters, trailing whitespace removed, plus `…` |
| `delegate(run_sub, tasks, summary_tokens=200)` | runs `run_sub(task)` for each task (it returns `{"text", "usage"}`) and returns `{"results", "context_tokens", "total_tokens"}` |

Each result is `{"task", "summary", "tokens"}` (`tokens`: that sub-agent's input plus output).
`context_tokens` is what the summaries cost the orchestrator, `total_tokens` what the sub-agents
spent.

> [!TIP]
> A sub-agent sees nothing of your conversation. Everything it needs, including what "done"
> looks like, goes in the brief; everything you need back fits in a summary.
