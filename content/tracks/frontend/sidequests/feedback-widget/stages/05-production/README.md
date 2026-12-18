A component in production fails in browsers you never tested. Hear about it first.

Add to the `<head>` of `index.html`, **before** the component's script:

```html
<meta name="release" content="feedback@1.4.0">
<script src="report.js"></script>
```

`report.js` is a **classic** script (it loads and runs before any module, so it sees their
errors). It listens to `error` and `unhandledrejection` on `window` and sends each report to
`/api/errors` with `navigator.sendBeacon` (it survives the page closing), as a JSON `Blob`
(`type: "application/json"`), falling back to `fetch(..., { keepalive: true })`:

| Field | `error` | `unhandledrejection` |
| --- | --- | --- |
| `kind` | `"error"` | `"unhandledrejection"` |
| `message` | the error's message | the reason's message, or `String(reason)` |
| `source`, `line`, `column` | where it was thrown | `null` |
| `stack` | the error's stack, or `null` | the reason's stack, or `null` |
| `release` | the `release` meta tag | same |
| `page` | `location.pathname` | same |

Rules:

- **No personal data:** replace every email address in `message` and `stack` with `[email]`.
- **Ignore what you cannot act on:** `Script error.` (a cross-origin script without CORS) and
  errors whose `source` is another origin.
- **Once each:** the same kind, message, source and line is sent once per page load.
- **At most five** reports per page load: a loop that throws must not flood the endpoint.
