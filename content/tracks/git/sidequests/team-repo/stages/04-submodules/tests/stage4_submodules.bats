setup() {
    source "$BATS_TEST_DIRNAME/helpers.sh"
    source "$BATS_TEST_DIRNAME/submodules.sh"
    shop
    with_library
}

recorded() {
    git -C "$repo" ls-tree HEAD vendor/lib | awk '{print $3}'
}

lib_id() {
    git -C "$lib_work" rev-parse "$1^{commit}"
}

@test "bump: moves the submodule to a tag and commits only that" {
    put README.md "# Shop\nwork in progress\n"
    run team bump "$repo" vendor/lib v1.1
    assert_success
    assert_output "Bump vendor/lib to v1.1 ($(git -C "$lib_work" rev-parse --short "v1.1^{commit}"))"
    assert_equal "$(recorded)" "$(lib_id v1.1)"
    assert_equal "$(git -C "$repo/vendor/lib" rev-parse HEAD)" "$(lib_id v1.1)"
    assert_equal "$(git -C "$repo" show --name-only --format= HEAD)" "vendor/lib"
    run git -C "$repo" status --porcelain
    assert_output " M README.md"
}

@test "bump: a branch of the remote, or a commit id, and a trailing slash" {
    run team bump "$repo" vendor/lib/ main
    assert_success
    assert_equal "$(recorded)" "$(lib_id main)"
    run team bump "$repo" vendor/lib "$(lib_id v1.0)"
    assert_success
    assert_equal "$(recorded)" "$(lib_id v1.0)"
}

@test "bump: already there is not a commit" {
    before=$(id HEAD)
    run team bump "$repo" vendor/lib v1.0
    assert_success
    assert_output "vendor/lib is already at v1.0"
    assert_equal "$(id HEAD)" "$before"
}

@test "bump: refuses a commit the remote does not have" {
    printf 'local only\n' > "$repo/vendor/lib/LOCAL"
    git -C "$repo/vendor/lib" add LOCAL
    git -C "$repo/vendor/lib" commit -q -m "Local experiment"
    local_only=$(git -C "$repo/vendor/lib" rev-parse HEAD)
    git -C "$repo/vendor/lib" switch -q --detach "$(lib_id v1.0)"
    before=$(id HEAD)
    run team bump "$repo" vendor/lib "$local_only"
    assert_failure 2
    assert_output --partial "is not published"
    assert_equal "$(id HEAD)" "$before"
}

@test "bump: refuses what is not a submodule, an unknown ref and staged changes" {
    run team bump "$repo" docs v1.1
    assert_failure 2
    run team bump "$repo" vendor/lib v9.9
    assert_failure 2
    put README.md "staged\n"
    git -C "$repo" add README.md
    run team bump "$repo" vendor/lib v1.1
    assert_failure 2
    assert_output --partial "staged changes"
}

@test "subcheck: all in step" {
    run team subcheck "$repo"
    assert_success
    assert_output "vendor/lib: ok"
}

@test "subcheck: a checkout that differs from HEAD, and a missing initialisation" {
    git -C "$repo/vendor/lib" fetch -q origin
    git -C "$repo/vendor/lib" switch -q --detach v1.1
    clone="$BATS_TEST_TMPDIR/clone"
    git clone -q "$repo" "$clone"
    run team subcheck "$repo"
    assert_failure 1
    assert_output "vendor/lib: checked out $(git -C "$lib_work" rev-parse --short "v1.1^{commit}"), HEAD records $(git -C "$lib_work" rev-parse --short "v1.0^{commit}")"
    run team subcheck "$clone"
    assert_failure 1
    assert_output "vendor/lib: not initialised"
}

@test "subcheck: HEAD records a commit nobody else can fetch" {
    printf 'local\n' > "$repo/vendor/lib/LOCAL"
    git -C "$repo/vendor/lib" add LOCAL
    git -C "$repo/vendor/lib" commit -q -m "Local only"
    git -C "$repo" add vendor/lib
    git -C "$repo" commit -q -m "Point at a local commit"
    run team subcheck "$repo"
    assert_failure 1
    assert_output "vendor/lib: records an unpublished commit"
}

@test "subcheck: several submodules in path order, and none at all" {
    git -C "$repo" submodule --quiet add "$lib_remote" a/first
    commit "Second copy"
    run team subcheck "$repo"
    assert_success
    assert_output "$(printf 'a/first: ok\nvendor/lib: ok')"
    plain="$BATS_TEST_TMPDIR/plain"
    git init -q "$plain"
    run team subcheck "$plain"
    assert_success
    assert_output ""
}
