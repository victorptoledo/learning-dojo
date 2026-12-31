# Ask a Program for JSON

Practice for *Run Command*. Many tools can answer in JSON: `docker inspect`, `gh api`, `ffprobe`. Write one function in
`ask-json.ts` that calls such a tool:

```ts
const info = await askJson("ffprobe", ["-print_format", "json", "holiday.mp4"], { timeoutMs: 2000 });
```

This time use `execFile` from `node:child_process`. It starts no shell, collects the output for you and calls back at the
end. `askJson` resolves with the parsed stdout, or rejects with an `AskError` whose `kind` says what happened:

| `kind` | When | `message` |
| --- | --- | --- |
| `"missing"` | the program does not exist (`error.code === "ENOENT"`) | `<command> is not installed` |
| `"timeout"` | it was still running after `timeoutMs` (default 5000) | `<command> took longer than <timeoutMs> ms` |
| `"failed"` | it ended with another exit code than 0 | `<command> failed with code <code>: <last line of stderr>` |
| `"not-json"` | it ended well, but stdout is not JSON | `<command> did not print JSON` |

- `execFile` has the options `timeout` and `killSignal`. Use `SIGKILL`: a stuck program may ignore a polite signal. A child
  that was ended this way comes back with `error.killed === true`.
- The last line of stderr is the last one that is not empty, trimmed. Tools print warnings first and the reason at the end.
- Close the child's stdin at once (`child.stdin?.end()`), or a tool that reads it waits for ever.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
