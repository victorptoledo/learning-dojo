setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    umask 022
    DIR="$BATS_TEST_TMPDIR/server"
    mkdir "$DIR"
}

file() { # mode path
    mkdir -p "$(dirname "$DIR/$2")"
    echo x >"$DIR/$2"
    chmod "$1" "$DIR/$2"
}

@test "a tidy server has no findings" {
    file 644 etc/hosts
    file 600 etc/server.key
    file 400 home/ada/.ssh/id_ed25519
    file 664 srv/shared.txt
    run bash loose.sh "$DIR"
    assert_success
    assert_output ""
}

@test "files that everybody can change" {
    file 666 var/notes.txt
    file 602 "a file"
    file 660 var/group.txt
    run bash loose.sh "$DIR"
    assert_failure 1
    assert_output "HIGH writable a file
HIGH writable var/notes.txt"
}

@test "the sticky bit makes the difference" {
    mkdir -p "$DIR/tmp" "$DIR/drop"
    chmod 1777 "$DIR/tmp"
    chmod 777 "$DIR/drop"
    run bash loose.sh "$DIR"
    assert_failure 1
    assert_output "HIGH open-dir drop"
}

@test "programs with special rights are a hint" {
    file 4755 bin/passwd
    file 2755 bin/wall
    file 4644 bin/data
    mkdir "$DIR/team"
    chmod 2775 "$DIR/team"
    run bash loose.sh "$DIR"
    assert_success
    assert_output "MEDIUM suid bin/passwd
MEDIUM suid bin/wall"
}

@test "keys for the owner only" {
    file 640 a.pem
    file 620 b.key
    file 604 id_rsa
    file 644 id_rsa.pub
    file 644 monkey
    file 700 c.key
    run bash loose.sh "$DIR"
    assert_failure 1
    assert_output "HIGH private-key a.pem
HIGH private-key b.key
HIGH private-key id_rsa"
}

@test "several findings for one file" {
    file 4777 x.key
    run bash loose.sh "$DIR"
    assert_output "HIGH private-key x.key
HIGH writable x.key
MEDIUM suid x.key"
}

@test "links and the start are not reported" {
    file 644 real
    ln -s real "$DIR/link"
    ln -s /tmp "$DIR/away"
    chmod 777 "$DIR"
    run bash loose.sh "$DIR"
    assert_success
    assert_output ""
}

@test "a name cannot make a false line" {
    file 666 $'x\nHIGH writable etc/passwd'
    run bash loose.sh "$DIR"
    assert_output "HIGH writable x?HIGH writable etc/passwd"
}

@test "no directory" {
    run bash loose.sh "$DIR/none"
    assert_failure 2
    run bash loose.sh
    assert_failure 2
    file 644 plain
    run bash loose.sh "$DIR/plain"
    assert_failure 2
}
