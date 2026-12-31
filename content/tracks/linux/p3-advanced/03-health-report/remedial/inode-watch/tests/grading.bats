setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    table="$BATS_TEST_TMPDIR/df"
    cat > "$table" <<'EOF'
Filesystem     Inodes  IUsed   IFree IUse% Mounted on
/dev/sda1     1000000 100000  900000   10% /
/dev/sdb1       20000  16000    4000   80% /srv/photo album
tmpfs             100    100       0  100% /run
/dev/sdc1           0      0       0     - /boot/efi
/dev/sdd1         500    500       0  100% /mail
/dev/sde1        1000    800     200   80% /data
devtmpfs          100     99       1   99% /dev
/dev/sdf1        1000    790     210   79% /home
EOF
}

@test "sorts by use, then mount point, and keeps spaces" {
    run bash inodes.sh < "$table"
    assert_failure 1
    assert_output "/mail 100% (0 free)
/data 80% (200 free)
/srv/photo album 80% (4000 free)"
}

@test "takes another limit" {
    run bash inodes.sh -w 100 < "$table"
    assert_failure 1
    assert_output "/mail 100% (0 free)"
    run bash inodes.sh -w 9 < "$table"
    assert_line "/ 10% (900000 free)"
    [ "${#lines[@]}" -eq 5 ]
}

@test "says ok when nothing is near its limit" {
    run bash inodes.sh -w 11 <<< "$(head -n 2 "$table")"
    assert_success
    assert_output "inodes ok"
}

@test "refuses a bad limit, option or operand" {
    for args in "-w 0" "-w 101" "-w ten" "-w" "-x" "file"; do
        # shellcheck disable=SC2086
        run --separate-stderr bash inodes.sh $args < "$table"
        assert_failure 2
        assert_output ""
        [ "$stderr" = "usage: df -Pi | inodes.sh [-w LIMIT]" ]
    done
}
