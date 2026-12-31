setup() {
    bats_load_library bats-support
    bats_load_library bats-assert
    # A throwaway identity, so the tests never touch your own Git configuration.
    export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
    git config --global user.name "Dojo Tester"
    git config --global user.email "tester@dojo.test"
    git config --global init.defaultBranch main
    repo="$BATS_TEST_TMPDIR/shop"
    git init -q "$repo"
    work "feat: start"
    git -C "$repo" tag -a -m "Release v1.4.2" v1.4.2
}

work() { git -C "$repo" commit -q --allow-empty -m "$1"; }

@test "a fix is a patch" {
    work "fix: round prices"
    work "Update feat: list"
    run bash release.sh "$repo"
    assert_success
    assert_output "v1.4.3"
    [ "$(git -C "$repo" cat-file -t v1.4.3)" = tag ]
    [ "$(git -C "$repo" rev-parse 'v1.4.3^{commit}')" = "$(git -C "$repo" rev-parse HEAD)" ]
    [ "$(git -C "$repo" tag -l --format='%(contents:subject)' v1.4.3)" = "Release v1.4.3" ]
}

@test "a feature is a minor and resets the patch" {
    work "feat(cart): add coupons"
    work "fix: typo"
    run bash release.sh "$repo"
    assert_output "v1.5.0"
}

@test "a breaking change is a major" {
    work "fix(api)!: drop v1"
    work "feat: more"
    run bash release.sh -n "$repo"
    assert_output "v2.0.0"
}

@test "a dry run makes no tag" {
    work "fix: x"
    run bash release.sh -n "$repo"
    assert_success
    assert_output "v1.4.3"
    [ "$(git -C "$repo" tag)" = v1.4.2 ]
}

@test "takes the highest version and ignores other tags" {
    work "fix: a"
    for tag in v1.10.0 v1.9.0 v3.0.0-rc1 v9 beta; do git -C "$repo" tag "$tag"; done
    work "fix: b"
    run bash release.sh "$repo"
    assert_output "v1.10.1"
}

@test "a release on another branch does not count" {
    git -C "$repo" switch -q -c next
    work "feat!: rewrite"
    git -C "$repo" tag v2.0.0
    git -C "$repo" switch -q main
    work "fix: a"
    run bash release.sh "$repo"
    assert_output "v1.4.3"
}

@test "says when there is nothing to release" {
    run --separate-stderr bash release.sh "$repo"
    assert_failure 1
    assert_output ""
    [ "$stderr" = "release.sh: nothing to release" ]
    run --separate-stderr bash release.sh -n
    assert_failure 2
    [ "$stderr" = "usage: release.sh [-n] REPO" ]
}
