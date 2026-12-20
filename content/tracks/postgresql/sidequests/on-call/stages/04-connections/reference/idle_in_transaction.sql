-- At the last sample, the sessions idle in a transaction for more than a minute: they hold
-- locks and a snapshot (so vacuum cannot clean up) while doing nothing.
SELECT pid,
       application_name,
       extract(epoch FROM captured_at - state_change)::int AS idle_seconds,
       extract(epoch FROM captured_at - xact_start)::int AS transaction_seconds,
       query
FROM activity_samples
WHERE captured_at = (SELECT max(captured_at) FROM activity_samples)
  AND state = 'idle in transaction'
  AND captured_at - state_change > interval '1 minute'
ORDER BY transaction_seconds DESC, pid
