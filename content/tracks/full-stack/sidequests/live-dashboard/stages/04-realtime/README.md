Push updates to the dashboards with Server-Sent Events.

**`formatEvent({ id, event, data, retry })`**: `id: `, `event: ` and `retry: ` lines when set,
then one `data: ` line per line of `data` (split on `\n`, `\r\n` or `\r`), then a blank line. An
`id` or `event` containing a line break is an `Error`.

**`EventHub(bufferSize)`**: `publish(event, data)` gives each event the next id (from 1),
stores `data` as JSON, keeps the last `bufferSize` and calls every subscriber.
`since(lastId)`: the buffered events after `lastId`; `[]` when nothing is newer; `null` when
some events after `lastId` are no longer buffered. `subscribe(listener)` returns an unsubscribe
function; `subscribers` counts them.

**`createSseServer(hub, { heartbeatMs, retryMs })`** on `node:http`:

- `GET /events`: `200` with `content-type: text/event-stream; charset=utf-8`,
  `cache-control: no-cache`, `connection: keep-alive` and `x-accel-buffering: no` (so a proxy
  does not buffer the stream); first `retry: <retryMs>` and a blank line.
- A `Last-Event-ID` header (digits): send what the client missed; if the hub returns `null`,
  send `event: reset` with `data: {}` instead, so the page reloads its state.
- Then every published event (`id`, `event`, `data`), and a `: ping` comment every
  `heartbeatMs` so idle connections are not cut. When the client goes away, stop both.
- Another method on `/events`: `405` with `allow: GET`. Another path: `404`.
