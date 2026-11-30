# Sourced by the stage 4 tests: a repository with the learner's hook installed and a fake
# secretscan first in PATH.
bats_load_library bats-support
bats_load_library bats-assert

export GIT_CONFIG_GLOBAL="$BATS_TEST_TMPDIR/gitconfig" GIT_CONFIG_NOSYSTEM=1
git config --global user.name "Dojo Tester"
git config --global user.email "tester@dojo.test"
git config --global init.defaultBranch main

repo="$BATS_TEST_TMPDIR/app"
git init -q "$repo"
install -m 755 "$BATS_TEST_DIRNAME/../pre-commit.sh" "$repo/.git/hooks/pre-commit"

mkdir -p "$BATS_TEST_TMPDIR/bin"
install -m 755 "$BATS_TEST_DIRNAME/bin/secretscan.sh" "$BATS_TEST_TMPDIR/bin/secretscan"
export PATH="$BATS_TEST_TMPDIR/bin:$PATH"
export SECRETSCAN_LOG="$BATS_TEST_TMPDIR/secretscan.log"
: > "$SECRETSCAN_LOG"

# A fake key, built here so the repository holds none.
KEY="AK""IAQ3EGRIPTXVZ7WJ5N"

# put FILE TEXT: writes TEXT (printf format) into the repository.
put() {
    mkdir -p "$(dirname "$repo/$1")"
    # shellcheck disable=SC2059
    printf "$2" > "$repo/$1"
}

commit() {
    git -C "$repo" commit -q -m "${1:-change}"
}

commits() {
    git -C "$repo" rev-list --count HEAD 2> /dev/null || echo 0
}

# A first commit made without the hook, so later tests start from a history.
baseline() {
    put README.md "# app\n"
    git -C "$repo" add -A
    git -C "$repo" commit -q --no-verify -m "baseline"
    : > "$SECRETSCAN_LOG"
}
