load /opt/dojo/facts

@test "three services, each with its own command" {
    run compose_jq '.services | keys | join(" ")'
    assert_output "queue web worker"
    run compose_jq '[.services.web, .services.worker, .services.queue] | map(.command | join(" ")) | join(" | ")'
    assert_output "node web.js | node worker.js | valkey-server --appendonly yes --maxmemory-policy noeviction"
}

@test "two workers, and only the web server has a port" {
    run compose_jq '.services.worker.deploy.replicas'
    assert_output "2"
    run compose_jq '.services | map_values(.ports // [] | map("\(.host_ip):\(.published):\(.target)") | join(",")) | "\(.web) [\(.worker)\(.queue)]"'
    assert_output "127.0.0.1:8080:8080 []"
}

@test "both know where the queue is" {
    run compose_jq '[.services.web, .services.worker] | map(.environment | "\(.QUEUE_URL) \(.NODE_ENV)") | join(" | ")'
    assert_output "redis://queue:6379 production | redis://queue:6379 production"
}

@test "the address is written once" {
    run grep -c 'redis://' compose.yaml
    assert_output "1"
}

@test "both wait for a healthy queue" {
    run compose_jq '.services.queue | "\(.image) \(.healthcheck.test | join(" ")) \(.healthcheck.interval)"'
    assert_output "valkey/valkey:9-alpine CMD valkey-cli ping 5s"
    run compose_jq '[.services.web, .services.worker] | map(.depends_on.queue.condition) | join(" ")'
    assert_output "service_healthy service_healthy"
}

@test "a worker may finish its postcard" {
    run compose_jq '"\(.services.worker.stop_grace_period) \(.services.web.stop_grace_period)"'
    assert_output "45s null"
}

@test "the jobs survive, and everything starts again" {
    run compose_jq '.services.queue.volumes | map("\(.type) \(.source) \(.target)") | join(",")'
    assert_output "volume jobs /data"
    run compose_jq '[.services[] | .restart] | join(" ")'
    assert_output "unless-stopped unless-stopped unless-stopped"
}
