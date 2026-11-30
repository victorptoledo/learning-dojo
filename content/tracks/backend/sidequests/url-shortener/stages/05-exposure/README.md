The shortener is running but nobody outside the cluster can reach it, and anything inside
the cluster can. Fix both, with more files in `k8s/`.

| Object | Contract |
|---|---|
| `Ingress` `shortener` (namespace `links`) | `ingressClassName: nginx`; host `sho.rt`, path `/` of type `Prefix`, to the Service `shortener` on port `80` (by number or by its name `http`); TLS for `sho.rt` from the Secret `sho-rt-tls` |
| `NetworkPolicy` `default-deny-ingress` | every Pod of the namespace (`podSelector: {}`), policy type `Ingress`, no ingress rule: nothing gets in unless another policy lets it |
| `NetworkPolicy` `shortener-from-ingress` | the shortener's Pods (the Deployment's labels) accept traffic **only** from Pods in the namespace `ingress-nginx` (selected by the label `kubernetes.io/metadata.name: ingress-nginx`, which Kubernetes sets on every namespace), and only on the container port (`8080` or `http`) |

The tests read the policies the way the network would: a source in `ingress-nginx` reaches the
shortener's port, while a Pod of `links` itself, a Pod of `default` or the wrong port does
not. Watch the YAML of the `from` list: a `namespaceSelector` and a `podSelector` in **one**
entry mean "both"; in two entries they mean "either".

> [!TIP]
> Policies only add allowances. The default deny closes the namespace; the second policy
> opens one door. Without a policy controller (or with `kind`'s default network) none of this
> is enforced, which is one more reason the dojo checks it offline.
