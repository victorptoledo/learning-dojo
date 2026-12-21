load /opt/dojo/k8s

# A small simulator of ingress NetworkPolicies (matchLabels only), run over every object.
# reaches NAMESPACE LABELS_JSON PORT: whether a Pod in NAMESPACE with those labels can open
# PORT (a number) on the shortener's Pods. Prints true or false.
reaches() {
    k8s manifests '
      def sel_matches($sel; $labels):
        ($sel // {}) as $s
        | (($s.matchExpressions // []) | length == 0)
          and (($s.matchLabels // {}) | to_entries | all(. as $e | $labels[$e.key] == $e.value));
      def peer_matches($peer):
        if $peer.namespaceSelector == null and $peer.podSelector == null then false
        else
          (if $peer.namespaceSelector == null then $ns == "links"
           else sel_matches($peer.namespaceSelector; {"kubernetes.io/metadata.name": $ns}) end)
          and (if $peer.podSelector == null then true
               else sel_matches($peer.podSelector; $src) end)
        end;
      def port_matches($ports):
        ($ports // []) as $p
        | ($p | length == 0) or ($p | any(.port == $port or .port == "http" or .port == null));
      ([.[] | select(.kind == "Deployment" and .metadata.name == "shortener")][0].spec.template.metadata.labels // {}) as $pod
      | [.[] | select(.kind == "NetworkPolicy" and .metadata.namespace == "links")
             | select(sel_matches(.spec.podSelector; $pod))
             | select((.spec.policyTypes // ["Ingress"]) | index("Ingress"))] as $policies
      | if ($policies | length) == 0 then true
        else $policies | any(.spec.ingress // [] | any(
               ((.from // []) as $from | ($from | length == 0) or ($from | any(. as $peer | peer_matches($peer))))
               and port_matches(.ports)))
        end' --arg ns "$1" --argjson src "$2" --argjson port "$3"
}

@test "the Gateway terminates TLS for sho.rt on the eg class" {
    run get manifests Gateway shortener '"\(.metadata.namespace) \(.spec.gatewayClassName)"'
    assert_output "links eg"
    run get manifests Gateway shortener '[.spec.listeners[] | "\(.name) \(.protocol) \(.port) \(.hostname) \(.tls.mode // "Terminate") \([.tls.certificateRefs[]? | "\(.kind // "Secret")/\(.name)"] | join(","))"] | join(";")'
    assert_output "https HTTPS 443 sho.rt Terminate Secret/sho-rt-tls"
}

@test "the Gateway takes routes from its own namespace only" {
    run get manifests Gateway shortener '[.spec.listeners[] | .allowedRoutes.namespaces.from // "Same"] | join(",")'
    assert_output "Same"
}

@test "the HTTPRoute attaches to the https listener for sho.rt" {
    run get manifests HTTPRoute shortener '"\(.metadata.namespace) \(.spec.hostnames // [] | join(","))"'
    assert_output "links sho.rt"
    run get manifests HTTPRoute shortener '[.spec.parentRefs[] | "\(.kind // "Gateway") \(.namespace // "links") \(.name) \(.sectionName // "-")"] | join(";")'
    assert_output "Gateway links shortener https"
}

@test "the HTTPRoute sends / to the shortener Service on port 80" {
    run get manifests HTTPRoute shortener '[.spec.rules[] | ((.matches // [{}]) | map((.path.type // "PathPrefix") + " " + (.path.value // "/"))) as $m | .backendRefs[]? | "\($m | join(",")) \(.kind // "Service") \(.name) \(.port)"] | join(";")'
    assert_output "PathPrefix / Service shortener 80"
}

@test "a default deny closes the namespace to incoming traffic" {
    run get manifests NetworkPolicy default-deny-ingress '"\(.metadata.namespace) \(.spec.podSelector | tojson) \(.spec.policyTypes | join(",")) \(.spec.ingress // [] | length)"'
    assert_output 'links {} Ingress 0'
}

@test "the shortener policy selects the shortener Pods" {
    run get manifests NetworkPolicy shortener-from-gateway '.metadata.namespace'
    assert_output "links"
    labels=$(get manifests Deployment shortener '.spec.template.metadata.labels // {} | tojson')
    run get manifests NetworkPolicy shortener-from-gateway '(.spec.podSelector.matchLabels // {}) as $s | ($s | length > 0) and ($s | to_entries | all(. as $e | $labels[$e.key] == $e.value))' --argjson labels "$labels"
    assert_output "true"
}

@test "the Envoy proxies reach the service port" {
    run reaches envoy-gateway-system '{"app.kubernetes.io/name": "envoy"}' 8080
    assert_output "true"
}

@test "nothing else gets in" {
    run reaches links '{"app.kubernetes.io/name": "shortener"}' 8080
    assert_output "false"
    run reaches default '{"app": "curl"}' 8080
    assert_output "false"
    run reaches default '{"app.kubernetes.io/name": "envoy"}' 8080
    assert_output "false"
}

@test "the Envoy proxies reach only the service port" {
    run get manifests NetworkPolicy shortener-from-gateway '[.spec.ingress[]? | (.ports // [{}])[] | .port // "any"] | map(tostring) | unique | join(",")'
    assert_output --regexp '^(8080|http)$'
}
