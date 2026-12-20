setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    bats_load_library bats-file
    src="$BATS_TEST_TMPDIR/src"
    dest="$BATS_TEST_TMPDIR/backups"
    mkdir -p "$src/conf"
    echo 'port=8080' > "$src/conf/app.conf"
}

@test "creates a stamped archive with its checksum" {
    BACKUP_TIME=20261218T020000Z run bash backup.sh -s "$src" -d "$dest" -n app
    assert_success
    assert_output "backup: created $dest/app-20261218T020000Z.tar.gz (pruned 0)"
    assert_file_exists "$dest/app-20261218T020000Z.tar.gz.sha256"
}
