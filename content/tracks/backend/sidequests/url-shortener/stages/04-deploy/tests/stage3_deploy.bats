load /opt/dojo/k8s

container() {
    get manifests Deployment shortener ".spec.template.spec.containers[0] | $1"
}

@test "the links namespace holds every other object" {
    run get manifests Namespace links '.metadata.name'
    assert_output "links"
    run k8s manifests '[.[] | select(.kind != "Namespace" and .metadata.namespace != "links") | "\(.kind)/\(.metadata.name)"] | join(", ")'
    assert_output ""
}

@test "one replica, recreated, because one Pod owns the data file" {
    run get manifests Deployment shortener '"\(.spec.replicas) \(.spec.strategy.type)"'
    assert_output "1 Recreate"
}

@test "runs the 1.0.0 image on the port named http" {
    run get manifests Deployment shortener '.spec.template.spec.containers | length'
    assert_output "1"
    run container '"\(.name) \(.image)"'
    assert_output "shortener registry.example.com/shortener:1.0.0"
    run container '.ports // [] | map("\(.name)=\(.containerPort)") | join(" ")'
    assert_output "http=8080"
}

@test "sets the data file and the public base URL" {
    run container '.env // [] | map("\(.name)=\(.value)") | sort | join(" ")'
    assert_output "BASE_URL=https://sho.rt DATA_FILE=/data/links.jsonl"
}

@test "readiness and liveness probe /healthz on the named port" {
    for probe in readinessProbe livenessProbe; do
        run container ".$probe.httpGet // {} | \"\(.path) \(.port)\""
        assert_output "/healthz http"
    done
}

@test "requests CPU and memory and limits memory" {
    run container '.resources | "\(.requests.cpu != null) \(.requests.memory != null) \(.limits.memory != null)"'
    assert_output "true true true"
}

@test "the container is locked down" {
    run get manifests Deployment shortener '.spec.template.spec.securityContext.runAsNonRoot // .spec.template.spec.containers[0].securityContext.runAsNonRoot // false'
    assert_output "true"
    run get manifests Deployment shortener '.spec.template.spec.containers[0].securityContext.runAsUser // .spec.template.spec.securityContext.runAsUser // 0'
    assert_output "10001"
    run container '.securityContext | "\(.readOnlyRootFilesystem) \(.allowPrivilegeEscalation) \(.capabilities.drop // [] | join(","))"'
    assert_output "true false ALL"
}

@test "the data volume is the claim, mounted at /data and writable by the user" {
    run get manifests Deployment shortener '[.spec.template.spec.volumes // [] | .[] | select(.persistentVolumeClaim.claimName == "shortener-data") | .name] | join(" ")'
    assert_output --regexp '^[a-z0-9-]+$'
    volume=$output
    run container ".volumeMounts // [] | map(select(.name == \"$volume\") | .mountPath) | join(\" \")"
    assert_output "/data"
    run get manifests Deployment shortener '.spec.template.spec.securityContext.fsGroup // 0'
    assert_output "10001"
}

@test "the claim asks for 1Gi ReadWriteOnce" {
    run get manifests PersistentVolumeClaim shortener-data '"\(.spec.accessModes | join(",")) \(.spec.resources.requests.storage)"'
    assert_output "ReadWriteOnce 1Gi"
}

@test "the Service sends port 80 to the named port of the Pods" {
    run get manifests Service shortener '.spec.ports // [] | map("\(.port)->\(.targetPort)") | join(" ")'
    assert_output "80->http"
    selector=$(get manifests Service shortener '.spec.selector // {} | tojson')
    labels=$(get manifests Deployment shortener '.spec.template.metadata.labels // {} | tojson')
    run jq -n --argjson s "$selector" --argjson l "$labels" '($s | length > 0) and ($s | to_entries | all(. as $e | $l[$e.key] == $e.value))'
    assert_output "true"
}
