# Sidequest: The internal platform

The platform team keeps one repository: the configuration of every service in every
environment, the deploy manifests, the pinned dependencies. Teams ask the same questions every
week: what will production actually run? did someone change it by hand? is anything in here
unsafe? could we restore orders if the region burned down tonight? Answer them with one tool,
`platform.sh`, in bash with `jq` and `yq`:

```text
platform.sh config render SERVICE ENV         # the merged configuration, checked, as JSON
platform.sh config diff SERVICE ENV_A ENV_B   # what differs between two environments
platform.sh drift SERVICE ENV LIVE.json       # what the running system changed
platform.sh scan [--json] [--fail-on LEVEL]   # images, secrets, dependencies
platform.sh dr status BACKUPS                 # backups against each service's RPO and RTO
platform.sh dr drill SERVICE BACKUPS          # restore the newest backup and record the test
```

- It runs from the repository root (exit 2 when there is no `config/` there).
- Errors go to stderr as `platform: message`. Exit code `2` for wrong use, `1` for "a problem
  was found", `0` otherwise.
- The tests run `bash platform.sh` in a copy of your repository and compare its output and the
  files it writes. ShellCheck checks the script too.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
