setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
}

@test "reports a filesystem that is almost out of inodes" {
    run bash inodes.sh <<'EOF'
Filesystem     Inodes  IUsed   IFree IUse% Mounted on
/dev/sda1     1000000 100000  900000   10% /
/dev/sdb1       20000  19000    1000   95% /var/spool/mail
EOF
    assert_failure 1
    assert_output "/var/spool/mail 95% (1000 free)"
}
