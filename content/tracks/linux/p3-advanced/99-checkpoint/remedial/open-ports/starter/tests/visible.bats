setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "finds a public database" {
    cd "$BATS_TEST_TMPDIR"
    printf 'LISTEN 0 4096 0.0.0.0:22 0.0.0.0:*\nLISTEN 0 4096 [::]:6379 [::]:*\n' > ss
    printf 'PasswordAuthentication no\nPermitRootLogin no\n' > sshd
    run bash "$OLDPWD/exposed.sh" ss sshd
    assert_failure 1
    assert_output "close port 6379"
}
