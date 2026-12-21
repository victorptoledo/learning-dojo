The shortener is running but nobody outside the cluster can reach it, and anything inside
the cluster can. Fix both, with more files in `k8s/`.

The cluster exposes services through the **Gateway API**, implemented by Envoy Gateway: its
GatewayClass is `eg`, and the Envoy proxies of every Gateway run as Pods in the namespace
`envoy-gateway-system`. (Ingress still works, but the Gateway API is where Kubernetes is
going: the community ingress-nginx controller was retired in March 2026.)

| Object | Contract |
|---|---|
| `Gateway` `shortener` (namespace `links`) | `gatewayClassName: eg`; one listener `https`: protocol `HTTPS`, port `443`, hostname `sho.rt`, TLS terminated with the Secret `sho-rt-tls` (`certificateRefs`); routes only from its own namespace (`allowedRoutes.namespaces.from: Same`) |
| `HTTPRoute` `shortener` (namespace `links`) | attached to the listener `https` of the Gateway `shortener` (`parentRefs` with `sectionName`); hostname `sho.rt`; path `/` of type `PathPrefix` (or no `matches`, which means the same) to the Service `shortener` on port `80` |
| `NetworkPolicy` `default-deny-ingress` | every Pod of the namespace (`podSelector: {}`), policy type `Ingress`, no ingress rule: nothing gets in unless another policy lets it |
| `NetworkPolicy` `shortener-from-gateway` | the shortener's Pods (the Deployment's labels) accept traffic **only** from Pods in the namespace `envoy-gateway-system` (selected by the label `kubernetes.io/metadata.name: envoy-gateway-system`, which Kubernetes sets on every namespace), and only on the container port (`8080` or `http`) |

The tests read the policies the way the network would: an Envoy proxy reaches the
shortener's port, while a Pod of `links` itself, a Pod of `default` or the wrong port does
not. Watch the YAML of the `from` list: a `namespaceSelector` and a `podSelector` in **one**
entry mean "both"; in two entries they mean "either".

> [!TIP]
> In a bigger company the platform team would own the Gateway (and its certificate) in a
> namespace of its own, and each team only its HTTPRoutes, attached across namespaces. Here
> one team owns both, which is why `allowedRoutes` says `Same`.

> [!TIP]
> Policies only add allowances. The default deny closes the namespace; the second policy
> opens one door. Without a policy controller (or with `kind`'s default network) none of this
> is enforced, which is one more reason the dojo checks it offline.
