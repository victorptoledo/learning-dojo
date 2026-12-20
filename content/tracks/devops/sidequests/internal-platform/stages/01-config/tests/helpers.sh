# shellcheck shell=bash
# Shared by the tests of every stage (sourced by their setup).
load /opt/dojo/devops
bats_require_minimum_version 1.5.0

# A copy of the learner's repository, without the grading tests.
repo="$BATS_TEST_TMPDIR/repo"
mkdir -p "$repo"
cp -r "$KATA/." "$repo/"
rm -rf "$repo/tests"

# platform ARGS...: the copy's platform.sh, run from the copy's root, with a time limit.
platform() {
    (cd "$repo" && timeout 60 bash platform.sh "$@" 3>&-)
}

# put FILE: writes stdin into the copy's FILE, creating folders.
put() {
    mkdir -p "$(dirname "$repo/$1")"
    cat > "$repo/$1"
}
