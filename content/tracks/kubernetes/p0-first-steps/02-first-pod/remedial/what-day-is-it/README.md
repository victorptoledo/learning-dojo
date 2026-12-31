# What Day Is It?

Practice for *Hello, Pod*. In `clock.yaml`, write **two** objects, separated by a line with `---`:

| Object | Rules |
| --- | --- |
| a `Namespace` (`v1`) | named `playground` |
| a `Pod` (`v1`) | named `clock`, in the namespace `playground`, labelled `app: clock` |
| its only container | named `clock`, image `busybox:1.37` |
| what it runs | the command `date` with the argument `+%A` (prints the day of the week) |
| its environment | the variable `TZ` with the value `UTC` |
| after it exits | it is restarted only when it fails: `restartPolicy: OnFailure` |

An environment variable is an item of a list: `env: [{ name: ..., value: ... }]`. The namespace goes under `metadata`,
next to the name.

On a cluster:

```powershell
kubectl apply -f clock.yaml
kubectl logs clock -n playground     # Thursday
kubectl delete -f clock.yaml         # the Namespace goes too, with everything in it
```

What does `kubectl get pods` show without `-n playground`? The namespace `default`, so not this Pod.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
