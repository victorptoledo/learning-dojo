# The Page Writer

Practice for *Pod Anatomy*. A Pod where a small container prepares a file, then leaves, and the main container serves it.
`pod.yaml` has the ConfigMap `greeting` (done) and the Pod `web` (to finish):

| Rule | Where |
| --- | --- |
| an `emptyDir` volume named `site` | the Pod's volumes |
| an **init container** `write-page`, image `busybox:1.37`, that runs `sh -c 'echo "$MESSAGE" > /site/index.html'` | `initContainers` |
| it gets `MESSAGE` from the key `message` of the ConfigMap `greeting` | `valueFrom.configMapKeyRef` |
| it mounts `site` at `/site`, read-write | `write-page` |
| the container `nginx` (given) mounts the same volume at `/usr/share/nginx/html`, **read-only** | `nginx` |

The order is the point: every init container must finish with success before the app containers start, so nginx never
serves an empty folder. The volume lives as long as the Pod, so the file is still there after `write-page` has exited.

On a cluster:

```powershell
kubectl apply -f pod.yaml
kubectl port-forward pod/web 8080:80     # then open http://localhost:8080
```

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
