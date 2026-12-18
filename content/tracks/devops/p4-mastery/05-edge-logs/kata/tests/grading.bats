setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    export TRUSTED_PROXIES="10.0.0.5 10.0.0.6"
}

# line ADDR TIME REQUEST STATUS BYTES UA RT URT CACHE UPSTREAM XFF
line() {
    printf '%s - - [%s] "%s" %s %s "-" "%s" rt=%s urt=%s cache=%s upstream=%s xff="%s"\n' "$@"
}

parse_one() {
    line "$@" | bash parse.sh
}

@test "a direct request becomes one JSON object with every field" {
    run parse_one 198.51.100.7 "18/Dec/2026:10:00:01 +0000" "GET /api/orders?page=2 HTTP/1.1" 200 512 "curl/8.11" 0.120 0.100 MISS 10.1.0.11:8080 -
    assert_success
    assert_output '{"time":"2026-12-18T10:00:01+00:00","client":"198.51.100.7","method":"GET","path":"/api/orders","query":"page=2","status":200,"bytes":512,"ua":"curl/8.11","duration_ms":120,"upstream_ms":100,"cache":"MISS","upstream":"10.1.0.11:8080"}'
}

@test "a cache hit has no upstream, no query and keeps the time zone" {
    run parse_one 198.51.100.7 "01/Mar/2026:23:59:59 -0300" "GET /static/app.js HTTP/2.0" 200 - "Mozilla/5.0 (X11; Linux)" 0.002 - HIT - -
    assert_success
    assert_output '{"time":"2026-03-01T23:59:59-03:00","client":"198.51.100.7","method":"GET","path":"/static/app.js","query":null,"status":200,"bytes":0,"ua":"Mozilla/5.0 (X11; Linux)","duration_ms":2,"upstream_ms":null,"cache":"HIT","upstream":null}'
}

@test "the client is the first untrusted hop from the right of X-Forwarded-For" {
    run parse_one 10.0.0.5 "18/Dec/2026:10:00:03 +0000" "GET / HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 "1.1.1.1, 203.0.113.9, 10.0.0.6"
    assert_success
    assert_output --partial '"client":"203.0.113.9"'
}

@test "X-Forwarded-For from an untrusted peer is ignored" {
    run parse_one 198.51.100.7 "18/Dec/2026:10:00:03 +0000" "GET / HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 "6.6.6.6"
    assert_output --partial '"client":"198.51.100.7"'
}

@test "when every hop is trusted the leftmost one is the client" {
    run parse_one 10.0.0.5 "18/Dec/2026:10:00:03 +0000" "GET / HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 "10.0.0.6"
    assert_output --partial '"client":"10.0.0.6"'
    run parse_one 10.0.0.5 "18/Dec/2026:10:00:03 +0000" "GET / HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 "-"
    assert_output --partial '"client":"10.0.0.5"'
}

@test "secrets in the query string are redacted, other parameters kept" {
    run parse_one 198.51.100.7 "18/Dec/2026:10:00:03 +0000" "POST /login?user=ana&Token=abc&password=hunter2&next=/home&api_key=k&secret= HTTP/1.1" 302 0 "ua" 0.050 0.040 - u:1 -
    assert_success
    assert_output --partial '"query":"user=ana&Token=REDACTED&password=REDACTED&next=/home&api_key=REDACTED&secret=REDACTED"'
    refute_output --partial hunter2
}

@test "malformed lines are skipped and counted on stderr" {
    {
        line 198.51.100.7 "18/Dec/2026:10:00:01 +0000" "GET /a HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 -
        echo "garbage"
        line 198.51.100.7 "18/Foo/2026:10:00:01 +0000" "GET /b HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 -
        line 198.51.100.7 "18/Dec/2026:10:00:02 +0000" "GET /c HTTP/1.1" 200 1 "ua" 0.001 0.001 - u:1 -
    } > "$BATS_TEST_TMPDIR/access.log"
    run --separate-stderr bash parse.sh "$BATS_TEST_TMPDIR/access.log"
    assert_success
    [ "$(printf '%s\n' "$output" | wc -l)" -eq 2 ]
    [ "$stderr" = "parse: skipped 2 malformed lines" ]
}

@test "empty input prints nothing" {
    run bash parse.sh < /dev/null
    assert_success
    assert_output ""
}

sample() {
    cat <<'JSON'
{"method":"GET","path":"/a","status":200,"duration_ms":10,"upstream_ms":8,"cache":"MISS","upstream":"b:80"}
{"method":"GET","path":"/a","status":200,"duration_ms":2,"upstream_ms":null,"cache":"HIT","upstream":null}
{"method":"GET","path":"/b","status":503,"duration_ms":900,"upstream_ms":890,"cache":null,"upstream":"a:80"}
{"method":"POST","path":"/c","status":500,"duration_ms":900,"upstream_ms":30,"cache":null,"upstream":"a:80"}
{"method":"GET","path":"/a","status":200,"duration_ms":5,"upstream_ms":null,"cache":"HIT","upstream":null}
{"method":"GET","path":"/d","status":404,"duration_ms":40,"upstream_ms":20,"cache":"EXPIRED","upstream":"a:80"}
JSON
}

@test "the report counts requests, cache hits, upstreams and the slowest request" {
    run bash -c 'bash report.sh' < <(sample)
    assert_success
    assert_output "requests 6
cache_hit_rate 50%
upstream a:80 requests 3 errors 2 p95_ms 890
upstream b:80 requests 1 errors 0 p95_ms 8
slowest GET /b 900ms"
}

@test "p95 uses the nearest rank over upstream times" {
    for n in $(seq 1 20); do
        printf '{"method":"GET","path":"/p","status":200,"duration_ms":%s,"upstream_ms":%s,"cache":null,"upstream":"x:1"}\n' "$n" "$((n * 10))"
    done > "$BATS_TEST_TMPDIR/lines.json"
    run bash report.sh "$BATS_TEST_TMPDIR/lines.json"
    assert_line "upstream x:1 requests 20 errors 0 p95_ms 190"
    assert_line "cache_hit_rate n/a"
}

@test "an empty report and parse piped into report" {
    run bash report.sh < /dev/null
    assert_success
    assert_output "requests 0
cache_hit_rate n/a"
    run bash -c 'bash parse.sh access.log | bash report.sh'
    assert_success
    assert_line "requests 3"
    assert_line "cache_hit_rate 50%"
    assert_line "slowest POST /api/login 1503ms"
}
