load /opt/dojo/facts

@test "has a read-only file system with a tmpfs on /tmp" {
    run compose_jq '.services.resizer.read_only'
    assert_output "true"
    run compose_jq '.services.resizer.tmpfs // [] | join(",")'
    assert_output --regexp '(^|,)/tmp(:|,|$)'
}

@test "reads the pictures and cannot change them" {
    run compose_jq '.services.resizer.volumes // [] | map(select(.target == "/pictures")) | map("\(.type) \(.read_only)") | join(",")'
    assert_output "bind true"
}

@test "has its own network and one local port" {
    run compose_jq '.services.resizer.network_mode // "none set"'
    assert_output "none set"
    run compose_jq '.services.resizer.ports // [] | map("\(.host_ip // "*"):\(.published):\(.target)") | join(",")'
    assert_output "127.0.0.1:9000:9000"
}

@test "has no capability and cannot win one" {
    run compose_jq '.services.resizer | "\(.cap_drop // [] | join(",")) \(.cap_add // [] | length)"'
    assert_output "ALL 0"
    run compose_jq '.services.resizer.security_opt // [] | map(select(test("^no-new-privileges(:true)?$"))) | length'
    assert_output "1"
}

@test "has limits for memory and processes" {
    run compose_jq '.services.resizer.deploy.resources.limits.memory'
    assert_output "134217728"
    run compose_jq '.services.resizer.deploy.resources.limits.pids // .services.resizer.pids_limit'
    assert_output "50"
}

@test "rotates its logs and keeps its image" {
    run compose_jq '.services.resizer.logging | "\(.driver) \(.options["max-size"]) \(.options["max-file"])"'
    assert_output "json-file 5m 2"
    run compose_jq '.services.resizer.image'
    assert_output "ghcr.io/dojo-example/resizer:2.1.0"
}
