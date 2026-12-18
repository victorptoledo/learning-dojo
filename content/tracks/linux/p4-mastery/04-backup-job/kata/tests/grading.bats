setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    bats_load_library bats-file
    src="$BATS_TEST_TMPDIR/src"
    dest="$BATS_TEST_TMPDIR/backups"
    mkdir -p "$src/conf" "$src/data"
    echo 'port=8080' > "$src/conf/app.conf"
    echo 'hello' > "$src/data/a.txt"
}

backup_at() {  # backup_at STAMP [options...]
    local stamp=$1
    shift
    BACKUP_TIME=$stamp run bash backup.sh -s "$src" -d "$dest" "$@"
}

@test "the archive holds the contents of SRC with relative paths" {
    backup_at 20261218T020000Z -n app
    assert_success
    run tar -tzf "$dest/app-20261218T020000Z.tar.gz"
    assert_line './conf/app.conf'
    assert_line './data/a.txt'
    refute_output --partial "$src"
}

@test "the checksum file verifies with sha256sum -c from DEST" {
    backup_at 20261218T020000Z -n app
    cd "$dest"
    run sha256sum -c app-20261218T020000Z.tar.gz.sha256
    assert_success
    assert_output 'app-20261218T020000Z.tar.gz: OK'
}

@test "uses backup as the default name and creates DEST" {
    backup_at 20261218T020000Z
    assert_success
    assert_file_exists "$dest/backup-20261218T020000Z.tar.gz"
}

@test "keeps the newest KEEP archives with their checksums and nothing else is touched" {
    for day in 14 15 16 17 18; do
        backup_at "202612${day}T020000Z" -n app -k 3
        assert_success
    done
    assert_output "backup: created $dest/app-20261218T020000Z.tar.gz (pruned 1)"
    run bash -c "cd '$dest' && ls"
    assert_output 'app-20261216T020000Z.tar.gz
app-20261216T020000Z.tar.gz.sha256
app-20261217T020000Z.tar.gz
app-20261217T020000Z.tar.gz.sha256
app-20261218T020000Z.tar.gz
app-20261218T020000Z.tar.gz.sha256'
}

@test "retention never removes another job's files" {
    mkdir -p "$dest"
    touch "$dest/db-20260101T000000Z.tar.gz" "$dest/README" "$dest/app-notes.txt"
    backup_at 20261217T020000Z -n app -k 1
    backup_at 20261218T020000Z -n app -k 1
    assert_output "backup: created $dest/app-20261218T020000Z.tar.gz (pruned 1)"
    assert_file_exists "$dest/db-20260101T000000Z.tar.gz"
    assert_file_exists "$dest/README"
    assert_file_exists "$dest/app-notes.txt"
    assert_file_not_exists "$dest/app-20261217T020000Z.tar.gz"
}

@test "leaves no temporary file behind" {
    backup_at 20261218T020000Z -n app
    run bash -c "cd '$dest' && ls -A | grep -v -e '^app-20261218T020000Z.tar.gz' -e '^\.app\.lock$'"
    assert_output ''
}

@test "a run that finds the lock taken exits 75 and writes nothing" {
    mkdir -p "$dest"
    exec 8> "$dest/.app.lock"
    flock -n 8
    backup_at 20261218T020000Z -n app
    exec 8>&-
    assert_failure 75
    assert_output --partial 'backup: already running'
    assert_file_not_exists "$dest/app-20261218T020000Z.tar.gz"
}

@test "a missing source exits 1 with a message" {
    BACKUP_TIME=20261218T020000Z run bash backup.sh -s "$BATS_TEST_TMPDIR/nope" -d "$dest"
    assert_failure 1
    assert_output --partial "backup: no such directory: $BATS_TEST_TMPDIR/nope"
}

@test "never overwrites an archive with the same stamp" {
    backup_at 20261218T020000Z -n app
    echo 'changed' > "$src/data/a.txt"
    backup_at 20261218T020000Z -n app
    assert_failure 1
    assert_output --partial "backup: archive already exists: $dest/app-20261218T020000Z.tar.gz"
    run bash -c "tar -xzOf '$dest/app-20261218T020000Z.tar.gz' ./data/a.txt"
    assert_output 'hello'
}

@test "usage errors exit 2" {
    run bash backup.sh -d "$dest"
    assert_failure 2
    run bash backup.sh -s "$src"
    assert_failure 2
    run bash backup.sh -s "$src" -d "$dest" -k 0
    assert_failure 2
    run bash backup.sh -s "$src" -d "$dest" -k many
    assert_failure 2
}

@test "verify accepts a good archive and rejects a tampered or unchecked one" {
    backup_at 20261218T020000Z -n app
    archive="$dest/app-20261218T020000Z.tar.gz"
    run bash backup.sh verify "$archive"
    assert_success
    assert_output "backup: ok $archive"
    printf 'x' >> "$archive"
    run bash backup.sh verify "$archive"
    assert_failure 1
    assert_output --partial "backup: checksum mismatch: $archive"
    backup_at 20261219T020000Z -n app
    rm "$dest/app-20261219T020000Z.tar.gz.sha256"
    run bash backup.sh verify "$dest/app-20261219T020000Z.tar.gz"
    assert_failure 1
    assert_output --partial 'backup: checksum mismatch'
}
