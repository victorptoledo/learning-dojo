Check CI and cloud permissions before they ship. Workflows and policies are the dicts their YAML
and JSON become. A finding is `{"rule", "where"}`; return them sorted by `where`, then `rule`.

**`check_workflow(workflow)`** (GitHub Actions):

| Rule | Where | When |
| --- | --- | --- |
| `default-permissions` | `permissions` | no top-level `permissions` (the token then gets the repository's default, often write) |
| `write-all-permissions` | `permissions` or `jobs.<job>.permissions` | set to `"write-all"` |
| `unpinned-action` | `jobs.<job>.steps[<i>]` | `uses: owner/repo@ref` where `ref` is not a full 40-character lower-case hex commit SHA (tags and branches can be moved); local `./` actions and `docker://` images are not checked |
| `pwn-request` | the step | the workflow runs `on` `pull_request_target` (`on` may be a string, a list or a dict) and a step uses `actions/checkout` with a `ref` containing `github.event.pull_request.head`: untrusted code with a privileged token |
| `script-injection` | the step | a `run` contains `${{ github.event.issue.title }}`, `issue.body`, `pull_request.title`, `pull_request.body`, `pull_request.head.ref`, `comment.body`, `review.body`, `head_commit.message` or `${{ github.head_ref }}`: text an attacker writes, pasted into a shell |

**`check_iam(policy)`** (AWS), over `Statement` (a list, or one dict), `Allow` statements only,
`where` being `Statement[<i>]`; `Action` and `Resource` may be a string or a list, and actions
compare in lower case:

| Rule | When |
| --- | --- |
| `admin` | action `*` on resource `*` |
| `wildcard-action` | otherwise, any action `*` or ending in `:*` |
| `pass-role-any` | `iam:PassRole` or `iam:*` on resource `*` (lets the holder hand any role to a service, and so become it) |
| `not-action` | any `NotAction`: allows everything not listed, including services that do not exist yet |
