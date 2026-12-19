# shellcheck shell=bash
# Shared by the tests of every stage (sourced by their setup).
bats_require_minimum_version 1.5.0
bats_load_library bats-support
bats_load_library bats-assert
bats_load_library bats-file

export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
git config --global user.name "Dojo Tester"
git config --global user.email "tester@dojo.test"
git config --global init.defaultBranch main
git config --global advice.detachedHead false
git config --global protocol.file.allow always

TEAM="$BATS_TEST_DIRNAME/../team.sh"
repo="$BATS_TEST_TMPDIR/shop"
git init -q "$repo"
day=0

team() {
    bash "$TEAM" "$@"
}

# put FILE TEXT: writes TEXT (printf format) into REPO/FILE, creating folders.
put() {
    mkdir -p "$(dirname "$repo/$1")"
    # shellcheck disable=SC2059
    printf -- "$2" > "$repo/$1"
}

# commit MESSAGE: stages everything and commits it, one minute after the previous commit.
commit() {
    day=$((day + 1))
    local date
    date=$(printf '2026-03-01T10:%02d:00Z' "$day")
    git -C "$repo" add -A
    GIT_AUTHOR_DATE=$date GIT_COMMITTER_DATE=$date git -C "$repo" commit -q --allow-empty -m "$1"
}

# branch NAME: creates NAME at HEAD and switches to it.
branch() {
    git -C "$repo" switch -q -c "$1"
}

on() {
    git -C "$repo" switch -q "$1"
}

id() {
    git -C "$repo" rev-parse "$1"
}

short() {
    git -C "$repo" rev-parse --short "$1"
}

# state: refs, HEAD, worktrees, the index and working tree, to prove nothing changed.
state() {
    git -C "$repo" for-each-ref --format='%(refname) %(objectname)'
    git -C "$repo" symbolic-ref -q HEAD || git -C "$repo" rev-parse HEAD
    git -C "$repo" worktree list --porcelain | grep -v '^HEAD\|^worktree'
    git -C "$repo" status --porcelain=v1 --untracked-files=all
}

# shop: a base commit with three files, used by most tests.
shop() {
    put cart.py "def total(items):\n    return sum(items)\n"
    put README.md "# Shop\n"
    put docs/setup.md "Install with pip.\n"
    commit "Start the shop"
}
