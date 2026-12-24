# D094 Closed list of programs content may run on the host

- **Status:** accepted
- **Date:** 2026-12-24
- **Area:** kata environments

## Context

Requirements are declared in the content ([D015](D015-environment-preparation-per-step.md)), and checking one runs a program on the learner's machine, outside Docker. The repository is public, so content may come from people the maintainer does not know. A content file is data and is reviewed as text; it should not be able to decide what runs on the machine.

## Decision

- The programs the dojo runs for a requirement, with their arguments, and the VS Code extensions it installs are lists in `dojo-core::requirement` (`KNOWN_TOOLS`, `KNOWN_EXTENSIONS`). Content only names an entry.
- A requirement that names anything else, or asks for other arguments, is an error in `content validate` and is not loaded.
- Runner image names are checked in the code too (`dojo-<name>`), not only by the schema, which lives in the content folder.
- The dojo does not load content that has an editor folder such as `.vscode` anywhere, because its tasks can run when the folder opens.

## Consequences

- Adding a tool or an extension takes a change in the Rust code, which is reviewed as code.
- Build files in a starter (`build.rs`, `.cargo/config.toml`, `conftest.py`, `package.json` scripts) still run on the host when a learner tests outside Docker, and an editor extension may run them when the kata opens. Content pull requests are reviewed as code.

## Alternatives considered

- Ask the learner to confirm each command: people accept prompts they see on every node.
- Keep the list in the JSON Schema: the schemas are in the content folder, so a content change could widen it.
