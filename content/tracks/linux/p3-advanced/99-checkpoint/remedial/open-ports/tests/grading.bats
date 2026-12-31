setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    script="$PWD/exposed.sh"
    cd "$BATS_TEST_TMPDIR"
    printf 'PasswordAuthentication no\nPermitRootLogin no\n' > closed
    cat > ss <<'EOF'
LISTEN 0 4096      0.0.0.0:443     0.0.0.0:*
LISTEN 0 4096    127.0.0.1:5432    0.0.0.0:*
LISTEN 0 4096        [::1]:631        [::]:*
LISTEN 0 4096   127.0.0.53%lo:53   0.0.0.0:*
LISTEN 0 4096 192.168.1.10:22      0.0.0.0:*
EOF
}

@test "local sockets and the two allowed ports are fine" {
    run bash "$script" ss closed
    assert_success
    assert_output "nothing exposed"
}

@test "each public port once, in numeric order" {
    printf 'LISTEN 0 9 0.0.0.0:%s 0.0.0.0:*\n' 9000 80 >> ss
    printf 'LISTEN 0 9 [::]:80 [::]:*\nLISTEN 0 9 *:3000 *:*\nLISTEN 0 9 [2001:db8::1]:8080 [::]:*\n' >> ss
    run bash "$script" ss closed
    assert_failure 1
    assert_output "close port 80
close port 3000
close port 8080
close port 9000"
}

@test "the first line of a keyword wins" {
    printf '%s\n' "PasswordAuthentication yes" "permitrootlogin NO" "PasswordAuthentication no" \
        "PermitRootLogin yes" > sshd
    run bash "$script" ss sshd
    assert_failure 1
    assert_output "ssh allows passwords"
}

@test "comments do not count and defaults are open" {
    printf '%s\n' "#PasswordAuthentication no" "# PermitRootLogin no" "Port 22" > sshd
    run bash "$script" ss sshd
    assert_failure 1
    assert_output "ssh allows passwords
ssh allows root"
}

@test "prohibit-password still lets root in with a key" {
    printf '%s\n' "PasswordAuthentication no" "PermitRootLogin prohibit-password" > sshd
    run bash "$script" ss sshd
    assert_output "ssh allows root"
}

@test "wrong use prints the usage" {
    run --separate-stderr bash "$script" ss missing
    assert_failure 2
    assert_output ""
    [ "$stderr" = "usage: exposed.sh SS_FILE SSHD_FILE" ]
    run bash "$script" ss
    assert_failure 2
}
