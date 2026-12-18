// Error reporting, loaded first as a classic script so it sees errors from everything after it.
(() => {
  const ENDPOINT = "/api/errors";
  const MAX_REPORTS = 5;
  const release = document.querySelector('meta[name="release"]')?.content ?? "unknown";
  const seen = new Set();
  let sent = 0;

  // Error messages can carry what users typed: never ship an email address to the log.
  const redact = (text) => (text == null ? text : String(text).replace(/[\w.+-]+@[\w-]+(?:\.[\w-]+)+/g, "[email]"));

  function fromOtherOrigin(source) {
    if (!source) return false;
    try {
      return new URL(source, location.href).origin !== location.origin;
    } catch {
      return true;
    }
  }

  function send(report) {
    const key = [report.kind, report.message, report.source, report.line].join("|");
    if (seen.has(key) || sent >= MAX_REPORTS) return;
    seen.add(key);
    sent += 1;
    const body = JSON.stringify({ ...report, message: redact(report.message), stack: redact(report.stack), release, page: location.pathname });
    const blob = new Blob([body], { type: "application/json" });
    if (!navigator.sendBeacon?.(ENDPOINT, blob)) {
      fetch(ENDPOINT, { method: "POST", body, headers: { "content-type": "application/json" }, keepalive: true }).catch(() => {});
    }
  }

  window.addEventListener("error", (event) => {
    // A script from another origin without CORS only says "Script error.": nothing to act on.
    if (event.message === "Script error." || fromOtherOrigin(event.filename)) return;
    send({
      kind: "error",
      message: event.error?.message ?? event.message,
      source: event.filename || null,
      line: event.lineno || null,
      column: event.colno || null,
      stack: event.error?.stack ?? null,
    });
  });

  window.addEventListener("unhandledrejection", (event) => {
    const reason = event.reason;
    send({
      kind: "unhandledrejection",
      message: reason instanceof Error ? reason.message : String(reason),
      source: null,
      line: null,
      column: null,
      stack: reason instanceof Error ? (reason.stack ?? null) : null,
    });
  });
})();
