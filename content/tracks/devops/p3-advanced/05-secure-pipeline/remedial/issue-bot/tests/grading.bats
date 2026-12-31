load /opt/dojo/devops

# Runs the workflow's scripts as the runner would, with a gh that only writes down its arguments.
run_scripts() {
    mkdir -p "$BATS_TEST_TMPDIR/bin"
    printf '%s\n' '#!/bin/bash' 'printf "[%s]" "$@" >> "$GH_LOG"' > "$BATS_TEST_TMPDIR/bin/gh"
    chmod +x "$BATS_TEST_TMPDIR/bin/gh" triage.sh
    export GH_LOG=$BATS_TEST_TMPDIR/gh.log
    script=$(wf triage.yml '[.jobs.label.steps[].run // empty] | join("\n")')
    TITLE=$1 NUMBER=42 PATH="$BATS_TEST_TMPDIR/bin:$PATH" bash -e -o pipefail -c "$script"
}

@test "the title and the number arrive through env" {
    run wf triage.yml '.jobs.label | (.env // {}) + ([.steps[].env // {}] | add) | "\(.TITLE) \(.NUMBER)" | gsub("\\s+"; "")'
    assert_output '${{github.event.issue.title}}${{github.event.issue.number}}'
}

@test "it still labels the issue" {
    run_scripts "The app has a crash"
    run cat "$GH_LOG"
    assert_output "[issue][edit][42][--add-label][bug]"
}

@test "a hostile title is only text" {
    run_scripts '"; touch '"$BATS_TEST_TMPDIR"'/owned; $(touch '"$BATS_TEST_TMPDIR"'/owned) "'
    [ ! -e "$BATS_TEST_TMPDIR/owned" ] || fail "the title was run as a command"
    run cat "$GH_LOG"
    assert_output "[issue][edit][42][--add-label][question]"
}

@test "only the job has rights, and only the two it needs" {
    run wf triage.yml '"\(.permissions | tojson) \(.jobs.label.permissions | tojson)"'
    assert_output --regexp '^\{\} \{("contents":"read","issues":"write"|"issues":"write","contents":"read")\}$'
}

@test "the checkout is pinned and leaves no token behind" {
    run wf triage.yml '.jobs.label.steps[] | select((.uses // "") | startswith("actions/checkout@")) | "\(.uses) \(.with["persist-credentials"])"'
    assert_output "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 false"
}

@test "it still runs for new issues, for at most 5 minutes" {
    run wf triage.yml '"\(.on.issues.types | join(",")) \(.jobs.label["timeout-minutes"])"'
    assert_output "opened 5"
}
