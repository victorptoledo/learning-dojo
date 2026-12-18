# The GitHub Platform: Forks, Issues, Actions and the gh CLI

Git is the tool; **GitHub** is where most teams and open-source projects use it together. On
top of repositories it adds forks and pull requests, issues and project boards, automation
with GitHub Actions, static hosting with Pages, releases, and security features. This lesson
covers the parts you will meet in almost every job and every open-source contribution, and the
`gh` command line that drives them from the terminal.

## Forks: contributing without write access

A **fork** is your own server-side copy of someone else's repository. You push to your fork and
propose changes to the original (the **upstream**) with a pull request.

```bash
gh repo fork owner/project --clone          # fork on GitHub, clone your fork, add "upstream"
cd project
git switch -c fix-typo
# ... commit ...
git push -u origin fix-typo
gh pr create --repo owner/project --title "Fix typo in README" --body "..."
```

Keeping a fork current is the daily routine:

```bash
git fetch upstream
git switch main && git merge --ff-only upstream/main && git push origin main
git rebase main fix-typo
git push --force-with-lease origin fix-typo   # a rebased branch needs a forced push; the lease keeps it safe
```

Rules of thumb: never commit on your fork's `main` (it only mirrors upstream), keep one branch
per pull request, and tick **"Allow edits by maintainers"** so maintainers can push small fixes
to your branch. GitHub's "Sync fork" button does the `main` part for you.

**Pull requests from forks** run in a restricted context: workflows triggered by
`pull_request` get a read-only token and no secrets, because the code comes from a stranger.
`pull_request_target` runs with the base repository's secrets and must **never** check out and
run the pull request's code.

## Issues, labels and Projects

- **Issues** track bugs, ideas and tasks. Issue **templates** and **forms**
  (`.github/ISSUE_TEMPLATE/*.yml`) ask reporters for the version, steps and expected result.
- **Labels** (bug, good first issue, needs triage) and **milestones** organise them;
  **assignees** say who is on it. Sub-issues break large work down.
- Linking: a pull request body with `Fixes #123` (or `Closes`, `Resolves`) closes the issue when
  it merges into the default branch; `#123` alone just links.
- **Projects** are tables and boards over issues and pull requests from many repositories, with
  custom fields (status, priority, iteration, estimate) and built-in automations.
- **Discussions** hold questions and ideas that are not actionable yet, so issues stay a to-do
  list.

## Reviews, CODEOWNERS and merging

Draft pull requests signal "not ready"; reviewers can comment, **suggest changes** that the
author applies with one click, approve or request changes. `CODEOWNERS` requests reviews
automatically from the owners of the paths touched. The merge button offers three methods:
**merge commit** (keeps every commit), **squash** (one commit per pull request; tidy history,
loses intermediate commits) and **rebase** (replays the commits linearly). Rulesets and the merge
queue were covered in the workflows lesson.

## GitHub Actions in one page

A **workflow** is a YAML file in `.github/workflows/`. It runs **jobs** on **runners** when
**events** happen:

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read                          # least privilege for the GITHUB_TOKEN
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true                # a new push cancels the old run
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        java: [21, 25]
    steps:
      - uses: actions/checkout@<full commit sha>     # pin third-party actions by SHA
      - uses: actions/setup-java@<full commit sha>
        with:
          distribution: temurin
          java-version: ${{ matrix.java }}
          cache: maven
      - run: ./mvnw -B verify
  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production               # required reviewers and environment secrets
    permissions:
      contents: read
      id-token: write                     # OIDC to the cloud instead of long-lived keys
    steps:
      - run: echo "deploy with ${{ secrets.DEPLOY_ROLE }}"
```

| Piece | What it is |
| --- | --- |
| `on` | events: `push`, `pull_request`, `schedule` (cron), `workflow_dispatch` (manual), `release`, ... |
| `jobs.<id>.runs-on` | the runner: GitHub-hosted (`ubuntu-latest`) or self-hosted labels |
| `steps` | `uses:` an action (`owner/repo@ref`) or `run:` a shell command |
| `with`, `env` | inputs to an action, environment variables |
| `${{ }}` | expressions over contexts: `github`, `matrix`, `secrets`, `vars`, `needs`, `steps` |
| `needs`, `if` | ordering and conditions between jobs and steps |
| `strategy.matrix` | the same job for several combinations |
| `permissions` | what the automatic `GITHUB_TOKEN` may do; default to read-only |
| `environment` | deployment targets with protection rules and their own secrets |
| reusable workflows, composite actions | sharing pipelines between repositories |

Security habits: least-privilege `permissions`, actions pinned by full commit SHA, no secrets in
logs, OIDC instead of stored cloud keys, and never interpolate untrusted input (an issue title,
a branch name) directly into a `run:` script: pass it through `env` and quote it.

## Pages, releases and packages

- **GitHub Pages** publishes a static site from a branch or, preferably, from an Actions
  workflow (`actions/upload-pages-artifact` and `actions/deploy-pages`), on `owner.github.io` or a
  custom domain with HTTPS.
- **Releases** attach notes and binaries to a tag (`gh release create v1.2.0 --generate-notes`).
- **GitHub Packages** and the container registry (`ghcr.io`) host build artifacts and images.

## Security features

Dependabot alerts and version updates, secret scanning with **push protection** (a push
containing a known token format is blocked), code scanning with CodeQL, private vulnerability
reporting and security advisories. Turn them on for every repository; they cost nothing for
public ones.

## The gh CLI

| Task | Command |
| --- | --- |
| sign in | `gh auth login` |
| fork and clone | `gh repo fork owner/repo --clone` |
| open a pull request | `gh pr create --fill` (title and body from the commits) |
| check out someone's pull request | `gh pr checkout 123` |
| review and merge | `gh pr review --approve`, `gh pr merge --squash --delete-branch` |
| CI status | `gh pr checks`, `gh run watch`, `gh run view --log-failed` |
| issues | `gh issue create`, `gh issue list --label bug` |
| anything else | `gh api repos/{owner}/{repo}/...` (REST) or `gh api graphql` |

## Summary

- Contribute through forks: `main` mirrors upstream, one rebased branch per pull request, push
  with `--force-with-lease`.
- Issues with templates, labels and Projects keep work visible; `Fixes #n` links and closes.
- Actions: events, jobs, steps, matrices, environments; least privilege, pinned actions, OIDC,
  and care with code from forks.
- Pages, releases, packages and the security features complete the platform; `gh` drives it all
  from the terminal.

## Further reading

- GitHub Docs, "Fork a repository" and "Syncing a fork": <https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks>
- GitHub Docs, "Linking a pull request to an issue": <https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue>
- GitHub Docs, "Workflow syntax for GitHub Actions": <https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax>
- GitHub Docs, "Security hardening for GitHub Actions": <https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions>
- GitHub Docs, "About GitHub Pages": <https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages>
- GitHub CLI manual: <https://cli.github.com/manual/>
