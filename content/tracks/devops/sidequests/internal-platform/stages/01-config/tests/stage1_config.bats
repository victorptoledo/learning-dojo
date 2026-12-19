setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
}

@test "render: base, environment, service, then the service's environment file" {
    run --separate-stderr platform config render orders production
    assert_success
    assert_equal "$(jq -c . <<< "$output")" "$(jq -cS . << 'JSON'
{"log": {"level": "info", "format": "json"},
 "service": {"replicas": 6, "port": 8080, "name": "orders"},
 "database": {"pool": 20, "password": "${secret:orders-db-password}", "url": "postgres://orders-db.prod:5432/orders"},
 "dr": {"rpo_minutes": 15, "rto_minutes": 120, "restore_test_days": 30, "primary_region": "eu-west-1"},
 "features": []}
JSON
)"
}

@test "render: keys sorted, lists replaced whole, the same bytes every time" {
    run platform config render orders staging
    assert_success
    first=$output
    assert_equal "$(jq -c .features <<< "$output")" '["new-checkout"]'
    assert_equal "$(jq -r .log.level <<< "$output")" debug
    assert_equal "$(jq -r .database.pool <<< "$output")" 10
    assert_equal "$output" "$(jq -S . <<< "$output")"
    run platform config render orders staging
    assert_equal "$output" "$first"
}

@test "render: a service without an environment file, from any directory" {
    run platform config render search staging
    assert_success
    assert_equal "$(jq -c '[.service.port, .service.replicas, .database.password]' <<< "$output")" '[9200,1,"${secret:db-password}"]'
}

@test "render: every problem against the schema, in schema order, and exit 1" {
    put config/services/broken.yaml << 'EOF2'
service:
  name: 42
  replicas: "three"
database:
  password: hunter2
EOF2
    run --separate-stderr platform config render broken staging
    assert_failure 1
    assert_output ""
    assert_equal "$stderr" "$(printf '%s\n' \
        'platform: broken staging: service.name must be a string' \
        'platform: broken staging: service.replicas must be a number' \
        'platform: broken staging: missing database.url' \
        'platform: broken staging: database.password must be a secret reference')"
}

@test "render: unknown services and environments, and names that are paths" {
    run platform config render billing production
    assert_failure 2
    assert_output --partial "unknown service: billing"
    run platform config render orders qa
    assert_failure 2
    assert_output --partial "unknown environment: qa"
    run platform config render ../base production
    assert_failure 2
    run platform config render orders
    assert_failure 2
    run platform config frobnicate
    assert_failure 2
}

@test "diff: only what differs, as JSON values, sorted by key" {
    run platform config diff orders staging production
    assert_success
    assert_output "$(printf '%s\n' \
        '~ database.pool: 10 -> 20' \
        '~ database.url: "postgres://orders-db:5432/orders" -> "postgres://orders-db.prod:5432/orders"' \
        '~ dr.restore_test_days: 90 -> 30' \
        '~ dr.rpo_minutes: 1440 -> 15' \
        '~ dr.rto_minutes: 480 -> 120' \
        '~ features: ["new-checkout"] -> []' \
        '~ log.level: "debug" -> "info"' \
        '~ service.replicas: 1 -> 6')"
}

@test "diff: keys only on one side, and no difference at all" {
    put config/env/staging.yaml << 'EOF2'
cache:
  ttl: 60
EOF2
    put config/env/production.yaml << 'EOF2'
tracing:
  sample: 0.1
EOF2
    run platform config diff search staging production
    assert_success
    assert_output "$(printf '%s\n' '- cache.ttl: 60' '+ tracing.sample: 0.1')"
    run platform config diff search staging staging
    assert_success
    assert_output ""
}
