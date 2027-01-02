# Contributing

## Build and test

Requirements: Rust stable (`rustup`), Git, Docker Desktop running. Everything else runs in the
kata images.

```bash
cargo build
cargo test --workspace
cargo clippy --all-targets -- -D warnings
cargo fmt --check
cargo run --bin dojo -- content validate --strict
cargo run --bin dojo -- runner build                     # once, and after any change in runner-images/
cargo run --bin dojo -- content verify-katas --track <id> # needs Docker; one run at a time
```

On Windows `.\dojo <args>` does the same as `cargo run --release --bin dojo -- <args>` and runs a
copy of the binary, so an open dojo never blocks a build. `--dev` lets you tick and undo any node
while testing.

CI runs formatting, clippy, the tests (on Linux and Windows) and `content validate` on every pull
request. `verify-katas` and the tests that need Docker stay local:

```bash
cargo test -p dojo-runner -- --ignored                   # needs Docker and the runner images
```

Review a content pull request as code, and run `content validate` on it before opening it in the editor: a starter's build files (`build.rs`, `.cargo/config.toml`,
`conftest.py`, `package.json` scripts) run on your machine when you test the kata outside Docker, and
rust-analyzer runs some of them when the kata opens. What opening a
node runs is a closed list in `dojo-core` ([D096](adr/D096-closed-list-of-host-programs.md)).

## Windows zip

`python packaging/package.py`, run on Windows, builds `target/package/learning-dojo-<version>.zip`:
the app, `content/` and `runner-images/`, for people who do not have Rust. They still need Git, and
Docker Desktop for the katas. The script packs the last commit, then extracts the zip to a temporary
folder and runs `content validate` with the packed app. It publishes nothing. The text people read
first is `packaging/windows/START-HERE.txt`.

CI builds and tries the zip when `packaging/` or the app's build changes, without keeping it.

## Where to change what

| Change | Where | Read first |
|---|---|---|
| Content (lessons, katas, sidequests, exams) | `content/` | [content-guide.md](content-guide.md) |
| A kata image | `runner-images/<name>/` | [runner-images.md](runner-images.md) |
| Rules (progress, placement, review, careers) | `crates/dojo-core` | [architecture.md](architecture.md) |
| Loading and validation | `crates/dojo-content` | [architecture.md](architecture.md) |
| Progress storage | `crates/dojo-store` (add a migration, never edit an old one) | [architecture.md](architecture.md) |
| Screens and keys | `crates/dojo-app` | [architecture.md](architecture.md) |

## Branches and commits

- Work on a branch, never directly on `main`. Branches merge through a pull request.
- Commit messages follow Conventional Commits: `feat:`, `fix:`, `docs:`, `content:`, `refactor:`,
  `test:`, `chore:`.
- One logical change per commit. Content commits name the track and node ids they touch.
- Do not commit `data/profile.json`, `target/` or `scratch/` (all in `.gitignore`).

## Documentation

Documentation lives in this repository ([D087](adr/D087-documentation-lives-in-the-repository.md)):

- [README.md](../README.md) for people who use the dojo.
- [docs/](README.md) for how it works. Each file describes the current state only; history goes in
  commits and decision records.
- A choice that affects the whole project gets a decision record in [adr/](adr/README.md) (the maintainer also keeps a Portuguese copy in their notes). Update
  [architecture.md](architecture.md) or the guide it changes in the same pull request.
- After changing a track, run `python docs/tracks/generate.py .` and commit the updated page.
