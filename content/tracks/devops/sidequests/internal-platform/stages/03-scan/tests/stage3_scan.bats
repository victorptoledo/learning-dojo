setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
}

@test "scan: unpinned images and vulnerable dependencies, worst first" {
    run platform scan
    assert_failure 1
    assert_output "$(printf '%s\n' \
        'high image-unpinned deploy/orders.yaml: envoyproxy/envoy:latest is not pinned by digest' \
        'high image-unpinned deploy/orders.yaml: registry.example.com/orders-migrate:1.4 is not pinned by digest' \
        'medium vulnerable-dependency deps.lock:requests: requests 2.31.0 is affected by DOJO-2026-0003, fixed in 2.32.0' \
        'medium vulnerable-dependency deps.lock:urllib3: urllib3 2.0.7 is affected by DOJO-2026-0001, fixed in 2.2.2' \
        'low vulnerable-dependency deps.lock:pyyaml: pyyaml 6.0.1 is affected by DOJO-2026-0004, no fix yet')"
}

@test "scan: --fail-on sets the severity that fails" {
    run platform scan --fail-on critical
    assert_success
    run platform scan --fail-on medium
    assert_failure 1
    run platform scan --fail-on severe
    assert_failure 2
    run platform scan --fail-on
    assert_failure 2
    run platform scan --verbose
    assert_failure 2
}

@test "scan: secret values written in any config file, never their value" {
    put config/services/billing.yaml << 'EOF2'
service:
  name: billing
  api_key: abc123def
database:
  url: postgres://billing-db/billing
  password: hunter2
  password_hint: the usual
  token: ${secret:billing-token}
EOF2
    run --separate-stderr platform scan --fail-on critical
    assert_failure 1
    assert_line --index 0 "critical plain-secret config/services/billing.yaml:database.password: a secret value is written in the repository"
    assert_line --index 1 "critical plain-secret config/services/billing.yaml:service.api_key: a secret value is written in the repository"
    assert_line --index 2 --partial "high image-unpinned"
    refute_output --partial "hunter2"
    refute_output --partial "abc123def"
    refute_output --partial "password_hint"
    refute_output --partial "billing-token"
}

@test "scan: versions compare as versions, and a fixed version is clean" {
    put deps.lock << 'EOF2'
urllib3==2.10.0  # newer than 2.2.2
requests==2.32.1
jinja2==3.0.0
pyyaml==5.0
EOF2
    run platform scan --fail-on critical
    assert_success
    assert_output "$(printf '%s\n' \
        'high image-unpinned deploy/orders.yaml: envoyproxy/envoy:latest is not pinned by digest' \
        'high image-unpinned deploy/orders.yaml: registry.example.com/orders-migrate:1.4 is not pinned by digest' \
        'high vulnerable-dependency deps.lock:jinja2: jinja2 3.0.0 is affected by DOJO-2026-0002, fixed in 3.1.4' \
        'high vulnerable-dependency deps.lock:requests: requests 2.32.1 is affected by DOJO-2026-0005, fixed in 2.32.4')"
}

@test "scan --json: the same findings for other tools" {
    run --separate-stderr platform scan --json
    assert_failure 1
    assert_equal "$(jq length <<< "$output")" 5
    assert_equal "$(jq -c '.[0] | keys' <<< "$output")" '["location","message","rule","severity"]'
    assert_equal "$(jq -r '[.[].severity] | join(",")' <<< "$output")" "high,high,medium,medium,low"
}

@test "scan: a clean repository" {
    rm -rf "$repo/deploy" "$repo/deps.lock" "$repo/advisories.json"
    run platform scan
    assert_success
    assert_output ""
    run platform scan --json
    assert_success
    assert_output "[]"
}
