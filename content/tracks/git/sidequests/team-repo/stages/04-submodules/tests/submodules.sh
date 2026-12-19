# shellcheck shell=bash
# shellcheck disable=SC2154 # repo and commit come from helpers.sh
# Helpers of the submodule tests: a library with its own remote, used by the shop as a submodule.

lib_remote="$BATS_TEST_TMPDIR/lib.git"
lib_work="$BATS_TEST_TMPDIR/lib-work"

# lib_commit MESSAGE [TAG]: commits a change to the library and pushes it (and the tag).
lib_commit() {
    printf '%s\n' "$1" >> "$lib_work/CHANGES"
    git -C "$lib_work" add -A
    git -C "$lib_work" commit -q -m "$1"
    if [ $# -ge 2 ]; then
        git -C "$lib_work" tag -a -m "$2" "$2"
    fi
    git -C "$lib_work" push -q --follow-tags origin main
}

with_library() {
    git init -q --bare "$lib_remote"
    git clone -q "$lib_remote" "$lib_work" 2> /dev/null
    lib_commit "lib 1.0" v1.0
    git -C "$repo" submodule --quiet add "$lib_remote" vendor/lib
    commit "Add the library"
    lib_commit "lib 1.1" v1.1
    lib_commit "lib 1.2 beta"
}
