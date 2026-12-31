# The Weekly Link Check

Practice for *Your First CI Workflow*. The team's handbook has links that die with time. The script `check-links.sh` finds
them. Write `.github/workflows/links.yml`, which runs it every week:

| Rule | How |
| --- | --- |
| the workflow is named `links` | `name` |
| it runs every Monday at 06:30 UTC | `on.schedule`, a list with one `cron` |
| it can also be started by hand | `on.workflow_dispatch` |
| it does **not** run on pushes or pull requests | |
| the token can only read the repository | top-level `permissions` |
| one job `check` on `ubuntu-24.04`, stopped after 10 minutes | `runs-on`, `timeout-minutes` |
| it checks out the code (`actions/checkout@v7`), then runs `./check-links.sh docs` | two steps |

A cron line has five fields: minute, hour, day of the month, month, day of the week (0 is Sunday). Put it in quotes,
because a YAML value cannot start with `*`.

`workflow_dispatch:` needs no value. Why have it? You do not want to wait until Monday to know if the workflow works.

The dojo checks the file with actionlint and reads it with bats.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
