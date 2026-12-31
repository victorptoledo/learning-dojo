# The Stuck Worker

Practice for *Fix a Broken Release*. The `mailer` worker takes messages from a queue and sends e-mails. It has no HTTP port
and no Service. `worker.yaml` has four mistakes, and each one hides the next:

| Step | What the team saw |
| --- | --- |
| 1 | the Pod is `Pending`: "0/6 nodes are available: 6 Insufficient cpu". A node has 4 CPUs; the worker uses about 0.2 |
| 2 | then `CreateContainerConfigError`: "couldn't find key token in Secret mailer-smtp" |
| 3 | then `CrashLoopBackOff`: the log says `exec: "mailer-worker": executable file not found in $PATH`. The image's program is called `mailer`, and its argument is `work` |
| 4 | then it runs, but Kubernetes kills it after 30 seconds, always: "Liveness probe failed: cat: /tmp/healthy: No such file". The worker warms up for up to **90** seconds before it writes that file |

Fix them in `worker.yaml`:

1. The CPU request should be `200m`. Keep the memory as it is.
2. The Secret is correct. The reference to it is not.
3. Run the right program.
4. Keep the liveness probe as it is and add a **startup probe** with the same command. With `periodSeconds: 10`, give it
   enough tries for at least 90 seconds, and at most 5 minutes.

A startup probe holds back the other probes until it succeeds once. That is better than a long `initialDelaySeconds`: a
worker that is ready in 20 seconds is watched from then on.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
