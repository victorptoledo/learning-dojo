# Blue and Green

Practice for *A Canary Release with the Gateway API*. A canary shifts the traffic little by little. **Blue/green** moves
all of it at once: both versions run at full size and a Service points at one of them.

`docs` runs version 3.0.0 as **blue** (`blue.yaml`, done). Release 3.1.0 as **green**:

| File | Rule |
| --- | --- |
| `green.yaml` | a Deployment `docs-green`: image `ghcr.io/acme/docs:3.1.0`, Pods labelled `app: docs` and `slot: green`, and everything else like blue, the **same number of replicas** included |
| `services.yaml` | the Service `docs` (the real traffic) now selects the slot **green** |
| `services.yaml` | a Service `docs-idle`, also port 80 to the container port `http`, that selects the slot **blue** |
| `blue.yaml` | not changed: it is the way back |

`docs-idle` always points at the slot without users. Before the switch you test the new version through it. After the
switch it points at the old one.

How do you roll back? Change one word in the Service `docs`. The blue Pods are still running, so nothing has to start.
The price is that you pay for two full copies until you delete blue.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
