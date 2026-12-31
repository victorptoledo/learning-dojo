load /opt/dojo/k8s

container='.spec.template.spec.containers[0]'

@test "the password comes from a key the Secret has" {
    run get manifests Deployment mailer "$container"'.env[] | select(.name == "SMTP_PASSWORD") | .valueFrom.secretKeyRef | "\(.name)/\(.key)"'
    assert_output "mailer-smtp/password"
    run get manifests Secret mailer-smtp '(.stringData // {}) + (.data // {}) | keys | join(",")'
    assert_output "password"
}

@test "runs mailer work" {
    run get manifests Deployment mailer "$container"' | (.command // []) + (.args // []) | join(" ")'
    assert_output "mailer work"
}

@test "the startup probe runs the same command" {
    run get manifests Deployment mailer "$container"'.startupProbe.exec.command | join(" ")'
    assert_output "cat /tmp/healthy"
}

@test "the startup probe allows 90 seconds, and at most 5 minutes" {
    run get manifests Deployment mailer "$container"'.startupProbe | ((.periodSeconds // 10) * (.failureThreshold // 3)) as $s | $s >= 90 and $s <= 300'
    assert_output "true"
}

@test "what worked has not changed" {
    run get manifests Deployment mailer "$container"'.livenessProbe | "\(.exec.command | join(" ")) \(.periodSeconds) \(.failureThreshold) \(.initialDelaySeconds // 0)"'
    assert_output "cat /tmp/healthy 10 3 0"
    run get manifests Deployment mailer '.spec.replicas as $n | .spec.template.spec.containers[0] | "\($n) \(.image) \(.resources.requests.memory) \(.resources.limits.memory)"'
    assert_output "2 ghcr.io/acme/mailer:5.1.0 128Mi 256Mi"
}
