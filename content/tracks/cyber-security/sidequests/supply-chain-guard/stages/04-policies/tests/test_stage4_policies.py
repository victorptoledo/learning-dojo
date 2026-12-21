"""Stage 4 contract: CI workflows and IAM policies checked before they ship."""

from guard import check_iam, check_workflow

PINNED = "actions/checkout@8e5e7e5ab8b370d6c329ec480221332ada57f0ab"


def rules(findings):
    return [(f["rule"], f["where"]) for f in findings]


def test_a_tidy_workflow_has_no_findings():
    workflow = {
        "on": {"push": None},
        "permissions": {"contents": "read"},
        "jobs": {
            "test": {
                "steps": [
                    {"uses": PINNED},
                    {"run": "make test"},
                    {"uses": "./.github/actions/setup"},
                ]
            }
        },
    }
    assert check_workflow(workflow) == []


def test_tags_and_branches_are_not_pins():
    workflow = {
        "permissions": {},
        "jobs": {
            "build": {
                "steps": [
                    {"uses": "actions/checkout@v7"},
                    {"uses": "org/tool@main"},
                    {"uses": "docker://alpine:3"},
                    {"uses": PINNED.upper()},
                ]
            }
        },
    }
    assert rules(check_workflow(workflow)) == [
        ("unpinned-action", "jobs.build.steps[0]"),
        ("unpinned-action", "jobs.build.steps[1]"),
        ("unpinned-action", "jobs.build.steps[3]"),
    ]


def test_permissions():
    assert rules(check_workflow({"jobs": {}})) == [
        ("default-permissions", "permissions")
    ]
    workflow = {
        "permissions": "write-all",
        "jobs": {"release": {"permissions": "write-all", "steps": []}},
    }
    assert rules(check_workflow(workflow)) == [
        ("write-all-permissions", "jobs.release.permissions"),
        ("write-all-permissions", "permissions"),
    ]


def test_checking_out_the_pull_request_head_in_pull_request_target():
    step = {
        "uses": PINNED,
        "with": {"ref": "${{ github.event.pull_request.head.sha }}"},
    }
    target = {
        "on": ["pull_request_target"],
        "permissions": {},
        "jobs": {"ci": {"steps": [step]}},
    }
    assert rules(check_workflow(target)) == [("pwn-request", "jobs.ci.steps[0]")]
    plain = {"on": "pull_request", "permissions": {}, "jobs": {"ci": {"steps": [step]}}}
    assert check_workflow(plain) == []


def test_untrusted_text_in_a_run_step():
    steps = [
        {"run": 'echo "${{ github.event.issue.title }}"'},
        {"run": "git checkout ${{ github.head_ref }}"},
        {"run": "echo ${{ github.event.pull_request.number }}"},
        {"run": "echo ${{ github.sha }}"},
    ]
    workflow = {"permissions": {}, "jobs": {"triage": {"steps": steps}}}
    assert rules(check_workflow(workflow)) == [
        ("script-injection", "jobs.triage.steps[0]"),
        ("script-injection", "jobs.triage.steps[1]"),
    ]


def test_iam_findings():
    policy = {
        "Statement": [
            {"Effect": "Allow", "Action": "*", "Resource": "*"},
            {
                "Effect": "Allow",
                "Action": ["s3:GetObject", "S3:*"],
                "Resource": "arn:aws:s3:::logs/*",
            },
            {"Effect": "Allow", "Action": "iam:PassRole", "Resource": "*"},
            {"Effect": "Allow", "NotAction": "iam:*", "Resource": "*"},
            {"Effect": "Deny", "Action": "*", "Resource": "*"},
            {
                "Effect": "Allow",
                "Action": "s3:GetObject",
                "Resource": "arn:aws:s3:::logs/*",
            },
        ]
    }
    assert rules(check_iam(policy)) == [
        ("admin", "Statement[0]"),
        ("wildcard-action", "Statement[1]"),
        ("pass-role-any", "Statement[2]"),
        ("not-action", "Statement[3]"),
    ]


def test_a_single_statement_object():
    assert rules(
        check_iam(
            {"Statement": {"Effect": "Allow", "Action": "iam:*", "Resource": "*"}}
        )
    ) == [
        ("pass-role-any", "Statement[0]"),
        ("wildcard-action", "Statement[0]"),
    ]
