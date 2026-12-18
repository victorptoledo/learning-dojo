Write the agent loop. `model(request)` stands in for the Messages API: the request is
`{"system", "tools": tool_definitions(tools), "messages"}` (a copy of the message list, so later
turns do not change a request already sent), and the response is `{"content":
[blocks], "usage": {"input_tokens", "output_tokens"}}`, blocks being `{"type": "text", "text"}`
or `{"type": "tool_use", "id", "name", "input"}`.

`run_agent(model, system, user, tools, max_steps=8, budget=None)` returns `{"text", "stop",
"steps", "messages", "usage"}`:

1. `messages` starts with the user turn `{"role": "user", "content": [{"type": "text", "text":
   user}]}`.
2. Each **step** calls the model, adds its usage to the totals, and appends `{"role":
   "assistant", "content": ...}`.
3. No `tool_use` block: stop with `end_turn`; `text` is the joined text blocks of that turn.
4. Otherwise run every call with `call_tool`, in order, and append **one** user turn holding
   all the results.
5. Then stop with `budget` when input plus output tokens so far pass `budget`; with `loop` when
   the step's calls (names and inputs) are the same as in the two steps before; with `max_steps`
   when `max_steps` steps have run. In those cases `text` is empty.

> [!NOTE]
> Every limit here exists because agents do run away: the same search ten times, or a
> conversation that grows until each step costs a fortune.
