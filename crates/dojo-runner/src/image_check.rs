//! The Docker kata profile (`image: dojo-docker`): the solution is a Dockerfile, maybe
//! with a compose file.
//!
//! 1. The kata folder is built on the host engine with `docker build --network none`
//!    and a throwaway tag. Only `FROM` images are pulled, and only those of `BASE_IMAGES`;
//!    `RUN` steps get no network.
//!    A failed build is the kata's "does not compile".
//! 2. Facts about the image go to a folder the grader reads at `/facts`: `image.json`
//!    (`docker image inspect`), `history.jsonl`, `files.txt` (every path in the image,
//!    read from `docker export`), `commands/<name>.{out,err,status}` for each line
//!    `name: args...` of `tests/commands.txt` (and of each `tests/*.commands.txt`, one per
//!    sidequest stage), and, after starting the image once, `container.json` and
//!    `logs.txt`.
//! 3. The `dojo-docker` image runs hadolint and the bats tests over the kata (`/work`)
//!    and the facts. While the learner's container is still running, the grader joins
//!    its network namespace, so tests reach its ports on `localhost` and nothing else.
//! 4. The container and the image are removed, whatever happened (an open dojo removes
//!    them when the dojo itself was killed). The build cache stays, so a re-check only
//!    rebuilds the layers that changed.
//!
//! A kata without a Dockerfile (a compose file only) skips steps 1, 2 and 4. Learner
//! containers run with no network, no capabilities and tight limits; nothing is
//! privileged and the Docker socket is never mounted anywhere.

use crate::docker::{
    DockerRunner, POLL_INTERVAL, SANDBOX_FLAGS, check_name, self_stopping, time_limit,
};
use crate::libtest::parse_cargo_test;
use crate::process::Captured;
use crate::staging::stage_check;
use crate::tar_list::tar_paths;
use dojo_core::{CheckOutcome, CheckReport, Kata, RunnerError};
use serde_json::json;
use std::fs;
use std::path::Path;
use std::process::Stdio;
use std::sync::mpsc;
use std::thread;
use std::time::{Duration, Instant};
use tempfile::TempDir;

/// Limits for the learner's own containers. Their logs become facts, so Docker keeps them,
/// up to a few megabytes.
const LEARNER_FLAGS: [&str; 15] = [
    "--network",
    "none",
    "--cpus",
    "1",
    "--memory",
    "256m",
    "--pids-limit",
    "128",
    "--cap-drop",
    "ALL",
    "--security-opt=no-new-privileges",
    "--log-driver=local",
    "--log-opt",
    "max-size=4m",
    CPU_TIME_LIMIT,
];

/// The learner's image may have no `timeout` to run under, so a loop that outlives the
/// dojo, in the build or in the container, is stopped by the kernel after this many
/// seconds of CPU time.
const CPU_TIME_LIMIT: &str = "--ulimit=cpu=600";

/// Memory and CPU for each `RUN` step of the learner's build, the CPU as in every check.
const BUILD_RESOURCES: [&str; 3] = [
    "--resource=memory=2g",
    "--resource=cpu-period=100000",
    "--resource=cpu-quota=200000",
];

/// The images a learner's Dockerfile may use, in `FROM`, `COPY --from` or `RUN --mount`, with
/// any tag or digest: the ones the exercises ask for. `scratch` is not an image, so it
/// always works.
const BASE_IMAGES: [&str; 3] = [
    "docker.io/library/alpine",
    "docker.io/library/golang",
    "gcr.io/distroless/static-debian13",
];

/// Docker's own builder, which a `# syntax=` line may name.
const FRONTEND: &str = "docker.io/docker/dockerfile";

/// Names a file with the rules BuildKit applies to everything a build downloads. Docker
/// enforces them, so no way of writing the image's name gets around the list. A Docker
/// older than BuildKit 0.11 ignores the variable and pulls any image.
const SOURCE_POLICY_VAR: &str = "EXPERIMENTAL_BUILDKIT_SOURCE_POLICY";

/// A container with no health check counts as started after this long.
const SETTLE: Duration = Duration::from_secs(2);
/// Longest wait for a health check to leave `starting`.
const HEALTH_WAIT: Duration = Duration::from_secs(60);
/// Longest run of one line of `tests/commands.txt`.
const COMMAND_TIMEOUT: Duration = Duration::from_secs(30);
const BUILD_LOG_LINES: usize = 40;

/// Throwaway names for one check.
struct Names {
    base: String,
    image: String,
    container: String,
}

/// Removes the learner's container and image when the check ends, however it ends.
struct Cleanup<'a> {
    runner: &'a DockerRunner,
    names: &'a Names,
}

impl Drop for Cleanup<'_> {
    fn drop(&mut self) {
        self.runner.remove_container(&self.names.container);
        self.runner.remove_image(&self.names.image);
    }
}

enum Prepared {
    /// Facts written; `running` says whether the learner's container is still up.
    Ready {
        running: bool,
    },
    /// Output in the `cargo test` format with a leading `error:` line.
    Failed(String),
    TimedOut(&'static str),
}

impl DockerRunner {
    pub(crate) fn check_image_kata(
        &self,
        kata: &Kata,
        solution_dir: &Path,
    ) -> Result<CheckReport, RunnerError> {
        let image_command = self.image_command(&kata.runner.image)?;
        let staging = stage_check(kata, solution_dir)?;
        let facts = TempDir::with_prefix("dojo-facts-")?;
        let started = Instant::now();
        let limit = time_limit(kata);
        let deadline = started + limit;
        let base = check_name(limit);
        let names = Names {
            image: format!("{base}:kata"),
            container: format!("{base}-app"),
            base,
        };
        let _cleanup = Cleanup {
            runner: self,
            names: &names,
        };

        let network =
            match self.prepare(solution_dir, staging.path(), facts.path(), &names, deadline)? {
                Prepared::Ready { running: true } => format!("container:{}", names.container),
                Prepared::Ready { running: false } => "none".to_string(),
                Prepared::Failed(output) => {
                    return Ok(parse_cargo_test(&output, false, elapsed_ms(started)));
                }
                Prepared::TimedOut(step) => return Ok(timed_out(kata, step, started)),
            };

        let grader = format!("{}-grader", names.base);
        let mut command = self.docker_command();
        command
            .args(["run", "--rm", "--name", &grader, "--network", &network])
            .args(&SANDBOX_FLAGS[2..])
            .arg("--mount")
            .arg(bind(staging.path(), "/work"))
            .arg("--mount")
            .arg(bind(facts.path(), "/facts"))
            .args(self_stopping(&kata.runner.image, &image_command, limit));
        Ok(
            match self.run_captured(&mut command, deadline, Some(&grader))? {
                Some(run) => parse_cargo_test(
                    &format!("{}\n{}", run.stdout, run.stderr),
                    run.success(),
                    elapsed_ms(started),
                ),
                None => timed_out(kata, "running the tests", started),
            },
        )
    }

    fn prepare(
        &self,
        context: &Path,
        staging: &Path,
        facts: &Path,
        names: &Names,
        deadline: Instant,
    ) -> Result<Prepared, RunnerError> {
        if !context.join("Dockerfile").is_file() {
            return Ok(Prepared::Ready { running: false });
        }
        let dockerfile = fs::read(context.join("Dockerfile"))?;
        if let Some(frontend) = foreign_frontend(&String::from_utf8_lossy(&dockerfile)) {
            return Ok(Prepared::Failed(format!(
                "error: the image does not build\nThe `syntax` line asks Docker to run `{frontend}` as the builder. Only `docker/dockerfile` is allowed: change the line or remove it."
            )));
        }
        // An older Docker has no `--resource` and would refuse the whole build.
        let limited = self
            .ask(&["build", "--help"])?
            .stdout
            .contains("--resource");
        let policy = facts.join("source-policy.json");
        fs::write(&policy, source_policy())?;
        let mut build = self.docker_command();
        build
            .env(SOURCE_POLICY_VAR, &policy)
            .args(["build", "--network", "none", "--progress", "plain"])
            .arg(CPU_TIME_LIMIT)
            .args(BUILD_RESOURCES.iter().filter(|_| limited))
            .args(["--tag", &names.image])
            .arg(context);
        let Some(built) = self.run_captured(&mut build, deadline, None)? else {
            return Ok(Prepared::TimedOut("building the image"));
        };
        let log = format!("{}{}", built.stdout, built.stderr);
        fs::write(facts.join("build.log"), &log)?;
        if !built.success() {
            if let Some(image) = denied_image(&log) {
                return Ok(Prepared::Failed(format!(
                    "error: the image does not build\nThe Dockerfile uses the image `{image}`, which is not one of the images for the exercises. Use {} or `scratch`.",
                    BASE_IMAGES
                        .map(|image| format!("`{}`", short_name(image)))
                        .join(", ")
                )));
            }
            return Ok(Prepared::Failed(format!(
                "error: the image does not build\n{}",
                tail(&log, BUILD_LOG_LINES)
            )));
        }

        self.save_output(
            &["image", "inspect", &names.image],
            &facts.join("image.json"),
        )?;
        self.save_output(
            &[
                "history",
                "--no-trunc",
                "--format",
                "{{json .}}",
                &names.image,
            ],
            &facts.join("history.jsonl"),
        )?;
        let mut create = vec!["create", "--name", &names.container];
        create.extend(LEARNER_FLAGS);
        create.push(&names.image);
        let created = self.ask(&create)?;
        if !created.success() {
            return Ok(Prepared::Failed(format!(
                "error: the container cannot be created\n{}",
                created.stderr
            )));
        }
        if !self.save_file_list(&names.container, &facts.join("files.txt"), deadline)? {
            return Ok(Prepared::TimedOut("listing the image files"));
        }
        if !self.run_commands(staging, facts, names, deadline)? {
            return Ok(Prepared::TimedOut("running tests/commands.txt"));
        }

        self.ask(&["start", &names.container])?;
        let running = self.wait_until_settled(&names.container, deadline);
        self.save_output(
            &["inspect", &names.container],
            &facts.join("container.json"),
        )?;
        let logs = self.ask(&["logs", &names.container])?;
        fs::write(facts.join("logs.txt"), logs.stdout + &logs.stderr)?;
        Ok(Prepared::Ready { running })
    }

    /// Runs each line of the commands files (`tests/commands.txt`, then each
    /// `tests/*.commands.txt`) in a fresh container of the image.
    /// False when the deadline passed.
    fn run_commands(
        &self,
        staging: &Path,
        facts: &Path,
        names: &Names,
        deadline: Instant,
    ) -> Result<bool, RunnerError> {
        let text = commands_text(&staging.join("tests"));
        if text.is_empty() {
            return Ok(true);
        }
        let dir = facts.join("commands");
        fs::create_dir_all(&dir)?;
        for (index, (name, args)) in parse_commands(&text).into_iter().enumerate() {
            let container = format!("{}-cmd{index}", names.base);
            let mut command = self.docker_command();
            command
                .args(["run", "--rm", "--name", &container])
                .args(LEARNER_FLAGS)
                .arg(&names.image)
                .args(&args);
            let until = deadline.min(Instant::now() + COMMAND_TIMEOUT);
            let run = self.run_captured(&mut command, until, Some(&container))?;
            let status = match &run {
                Some(Captured {
                    code: Some(code), ..
                }) => code.to_string(),
                Some(_) => "signal".to_string(),
                None => "timeout".to_string(),
            };
            let (stdout, stderr) = run.map(|run| (run.stdout, run.stderr)).unwrap_or_default();
            fs::write(dir.join(format!("{name}.out")), stdout)?;
            fs::write(dir.join(format!("{name}.err")), stderr)?;
            fs::write(dir.join(format!("{name}.status")), status)?;
            if Instant::now() >= deadline {
                return Ok(false);
            }
        }
        Ok(true)
    }

    /// Polls the container until it stopped, its health check decided, or it has run
    /// long enough. True when it is still running.
    fn wait_until_settled(&self, container: &str, deadline: Instant) -> bool {
        let started = Instant::now();
        loop {
            let state = self
                .ask(&[
                    "inspect",
                    "--format",
                    "{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}",
                    container,
                ])
                .map(|found| found.stdout.trim().to_string())
                .unwrap_or_default();
            let (status, health) = state.split_once(' ').unwrap_or((state.as_str(), ""));
            match settle(status, health, started.elapsed()) {
                Settled::Running => return true,
                Settled::Stopped => return false,
                Settled::Wait if Instant::now() >= deadline => return status == "running",
                Settled::Wait => thread::sleep(POLL_INTERVAL * 2),
            }
        }
    }

    fn save_output(&self, args: &[&str], file: &Path) -> Result<(), RunnerError> {
        fs::write(file, self.ask(args)?.stdout)?;
        Ok(())
    }

    /// Every path in the container's file system, one per line. False when the deadline
    /// passed.
    fn save_file_list(
        &self,
        container: &str,
        file: &Path,
        deadline: Instant,
    ) -> Result<bool, RunnerError> {
        let mut export = self
            .docker_command()
            .args(["export", container])
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::null())
            .spawn()?;
        let stdout = export.stdout.take().ok_or("cannot read the image files")?;
        // Read on a thread: a Docker that stops answering would block it forever.
        let (sender, receiver) = mpsc::channel();
        thread::spawn(move || sender.send(tar_paths(stdout)));
        let paths = loop {
            if let Ok(paths) = receiver.recv_timeout(POLL_INTERVAL) {
                break Some(paths);
            }
            if self.is_cancelled() || Instant::now() >= deadline {
                break None;
            }
        };
        // The list is complete or no longer wanted, so nothing is lost by stopping here.
        let _ = export.kill();
        export.wait()?;
        let Some(paths) = paths else {
            return Ok(false);
        };
        let paths = paths.map_err(|error| format!("cannot list the image files: {error}"))?;
        fs::write(file, paths.join("\n") + "\n")?;
        Ok(true)
    }
}

#[derive(Debug, PartialEq, Eq)]
enum Settled {
    Running,
    Stopped,
    Wait,
}

/// `status` and `health` as `docker inspect` reports them; `health` is empty when the
/// image has no health check.
fn settle(status: &str, health: &str, waited: Duration) -> Settled {
    if status != "running" {
        return Settled::Stopped;
    }
    let done = match health {
        "" => waited >= SETTLE,
        "starting" => waited >= HEALTH_WAIT,
        _ => true,
    };
    if done {
        Settled::Running
    } else {
        Settled::Wait
    }
}

/// The commands files of a tests folder, joined: `commands.txt` first, then every
/// `*.commands.txt` by name. Sidequest stages each bring their own file, because
/// stages cannot share a test file.
fn commands_text(tests: &Path) -> String {
    let mut extra: Vec<_> = fs::read_dir(tests)
        .into_iter()
        .flatten()
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| {
            path.is_file()
                && path
                    .file_name()
                    .and_then(|name| name.to_str())
                    .is_some_and(|name| name.ends_with(".commands.txt"))
        })
        .collect();
    extra.sort();
    std::iter::once(tests.join("commands.txt"))
        .chain(extra)
        .filter_map(|path| fs::read_to_string(path).ok())
        .map(|text| text + "\n")
        .collect()
}

/// `name: args...` lines; blank lines and `#` comments are skipped, and so are lines
/// whose name is not made of lower-case letters, digits, `-` and `_`.
fn parse_commands(text: &str) -> Vec<(String, Vec<String>)> {
    text.lines()
        .map(str::trim)
        .filter(|line| !line.is_empty() && !line.starts_with('#'))
        .filter_map(|line| {
            let (name, args) = line.split_once(':')?;
            let name = name.trim();
            let valid = !name.is_empty()
                && name
                    .chars()
                    .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-' || c == '_');
            valid.then(|| {
                (
                    name.to_string(),
                    args.split_whitespace().map(str::to_string).collect(),
                )
            })
        })
        .collect()
}

/// The image a Dockerfile's `syntax` line names, unless it is Docker's own. BuildKit runs
/// that image as the builder, with network and outside every limit of the check. The line
/// counts only among the comments at the top, written `# syntax=` or `// syntax=`, and
/// a Dockerfile may also open with a JSON object that has a `syntax` field.
fn foreign_frontend(dockerfile: &str) -> Option<String> {
    let text = dockerfile.trim_start_matches('\u{feff}').trim_start();
    if text.starts_with('{') {
        return Some("a JSON header".to_string());
    }
    text.lines()
        .map(str::trim)
        .take_while(|line| line.is_empty() || line.starts_with('#') || line.starts_with("//"))
        .filter_map(|line| {
            let (key, value) = line.trim_start_matches(['#', '/']).split_once('=')?;
            key.trim()
                .eq_ignore_ascii_case("syntax")
                .then(|| value.trim().to_string())
        })
        .find(|image| {
            let name = image.strip_prefix("docker.io/").unwrap_or(image);
            let own = name.strip_prefix("docker/dockerfile");
            !own.is_some_and(|rest| rest.is_empty() || rest.starts_with([':', '@']))
        })
}

/// BuildKit rules that refuse every image but `BASE_IMAGES` and `FRONTEND`. The last rule
/// that matches wins.
fn source_policy() -> String {
    let rule = |action: &str, image: &str| json!({ "action": action, "selector": { "identifier": format!("docker-image://{image}") } });
    let mut rules = vec![rule("DENY", "*")];
    for image in BASE_IMAGES.iter().chain([&FRONTEND]) {
        rules.push(rule("ALLOW", &format!("{image}:*")));
        rules.push(rule("ALLOW", &format!("{image}@*")));
    }
    json!({ "version": 1, "rules": rules }).to_string()
}

/// The image that `source_policy` refused, read from the log of a failed build.
fn denied_image(log: &str) -> Option<&str> {
    let (before, _) = log.split_once("\" denied by policy")?;
    let (_, image) = before.rsplit_once("docker-image://")?;
    Some(short_name(image))
}

/// An image's name as a Dockerfile usually writes it.
fn short_name(image: &str) -> &str {
    let name = image.strip_prefix("docker.io/").unwrap_or(image);
    name.strip_prefix("library/").unwrap_or(name)
}

fn bind(source: &Path, target: &str) -> String {
    format!(
        "type=bind,source={},target={target},readonly",
        source.display()
    )
}

fn tail(text: &str, lines: usize) -> String {
    let all: Vec<&str> = text.lines().collect();
    all[all.len().saturating_sub(lines)..].join("\n")
}

fn elapsed_ms(started: Instant) -> u64 {
    started.elapsed().as_millis() as u64
}

fn timed_out(kata: &Kata, step: &str, started: Instant) -> CheckReport {
    CheckReport {
        outcome: CheckOutcome::TimedOut,
        tests: Vec::new(),
        details: format!(
            "Stopped after {} s while {step}. Look for a slow or hanging step.",
            kata.runner.timeout_secs
        ),
        duration_ms: elapsed_ms(started),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_grader_keeps_every_sandbox_limit_but_the_network() {
        assert_eq!(&SANDBOX_FLAGS[..2], ["--network", "none"]);
        assert!(SANDBOX_FLAGS[2..].contains(&"--cap-drop"));
        assert_eq!(&LEARNER_FLAGS[..2], ["--network", "none"]);
        assert!(LEARNER_FLAGS.contains(&"--security-opt=no-new-privileges"));
    }

    #[test]
    fn a_stopped_container_is_settled_at_once() {
        assert_eq!(settle("exited", "", Duration::ZERO), Settled::Stopped);
        assert_eq!(settle("created", "", Duration::ZERO), Settled::Stopped);
    }

    #[test]
    fn a_container_without_health_check_settles_after_a_moment() {
        assert_eq!(
            settle("running", "", Duration::from_millis(500)),
            Settled::Wait
        );
        assert_eq!(settle("running", "", SETTLE), Settled::Running);
    }

    #[test]
    fn a_health_check_is_awaited_until_it_decides() {
        assert_eq!(settle("running", "starting", SETTLE * 3), Settled::Wait);
        assert_eq!(
            settle("running", "healthy", Duration::ZERO),
            Settled::Running
        );
        assert_eq!(
            settle("running", "unhealthy", Duration::ZERO),
            Settled::Running
        );
        assert_eq!(settle("running", "starting", HEALTH_WAIT), Settled::Running);
    }

    #[test]
    fn commands_file_lines_become_name_and_arguments() {
        let text = "# probes\n\nversion: --version\ndefault:\ngreet: Ada  Lovelace\nBad Name: x\nno colon\n";

        let commands = parse_commands(text);

        assert_eq!(
            commands,
            [
                ("version".to_string(), vec!["--version".to_string()]),
                ("default".to_string(), vec![]),
                (
                    "greet".to_string(),
                    vec!["Ada".to_string(), "Lovelace".to_string()]
                ),
            ]
        );
    }

    #[test]
    fn every_commands_file_of_the_tests_folder_is_read_in_order() {
        let tests = tempfile::tempdir().unwrap();
        fs::write(tests.path().join("stage2.commands.txt"), "two: b").unwrap();
        fs::write(tests.path().join("commands.txt"), "base: a").unwrap();
        fs::write(tests.path().join("stage1.commands.txt"), "one: c").unwrap();
        fs::write(tests.path().join("notes.txt"), "skipped: d").unwrap();

        let names: Vec<String> = parse_commands(&commands_text(tests.path()))
            .into_iter()
            .map(|(name, _)| name)
            .collect();

        assert_eq!(names, ["base", "one", "two"]);
        assert_eq!(commands_text(&tests.path().join("missing")), "");
    }

    #[test]
    fn only_dockers_own_builder_may_be_named_by_the_syntax_line() {
        for allowed in [
            "FROM alpine\n",
            "# syntax=docker/dockerfile:1\nFROM alpine\n",
            "# syntax = docker.io/docker/dockerfile:1.20@sha256:00\nFROM alpine\n",
            "# a comment\nFROM alpine\n# syntax=evil/builder\n",
        ] {
            assert_eq!(foreign_frontend(allowed), None, "{allowed}");
        }
        for refused in [
            "# syntax=evil/builder\nFROM alpine\n",
            "\u{feff}#Syntax = evil/builder\nFROM alpine\n",
            "#!/usr/bin/env x\n// syntax=evil/builder\nFROM alpine\n",
            "# escape=`\n# syntax=docker/dockerfile-evil\nFROM alpine\n",
            "{\"syntax\": \"evil/builder\"}\n",
        ] {
            assert!(foreign_frontend(refused).is_some(), "{refused}");
        }
    }

    #[test]
    fn the_refused_image_is_read_from_the_build_log() {
        let log = "ERROR: failed to solve: busybox: could not resolve image due to policy: source \"docker-image://docker.io/library/busybox:latest\" denied by policy: source denied by policy";
        assert_eq!(denied_image(log), Some("busybox:latest"));
        assert_eq!(denied_image("ERROR: exit code: 1"), None);
    }

    /// Every `FROM` of the content's Dockerfiles must pass, so a new exercise with a new
    /// image also changes `BASE_IMAGES`.
    #[test]
    fn the_content_only_uses_the_allowed_images() {
        let mut folders = vec![Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content")];
        let mut images = 0;
        while let Some(folder) = folders.pop() {
            for entry in fs::read_dir(folder).unwrap() {
                let path = entry.unwrap().path();
                if path.is_dir() {
                    folders.push(path);
                } else if path.file_name().is_some_and(|name| name == "Dockerfile") {
                    let text = fs::read_to_string(&path).unwrap();
                    let mut stages = vec!["scratch"];
                    for line in text.lines() {
                        let words: Vec<&str> = line.split_whitespace().collect();
                        if words.first() != Some(&"FROM") {
                            continue;
                        }
                        let image = words[1];
                        let name = image.split([':', '@']).next().unwrap();
                        let allowed = BASE_IMAGES.iter().any(|base| short_name(base) == name);
                        assert!(
                            allowed || stages.contains(&image),
                            "{}: {image}",
                            path.display()
                        );
                        images += 1;
                        stages.extend(words.get(3));
                    }
                }
            }
        }
        assert!(images > 0);
    }

    #[test]
    #[ignore = "needs Docker and network"]
    fn docker_refuses_an_image_outside_the_list() {
        let runner = DockerRunner::default();
        let context = tempfile::TempDir::with_prefix("dojo-build-test-").unwrap();
        let policy = context.path().join("policy.json");
        fs::write(&policy, source_policy()).unwrap();
        let build = |recipe: &str| {
            fs::write(context.path().join("Dockerfile"), recipe).unwrap();
            let mut build = runner.docker_command();
            build
                .env(SOURCE_POLICY_VAR, &policy)
                .args(["build", "--network", "none", "--progress", "plain"])
                .arg(context.path());
            let deadline = Instant::now() + Duration::from_secs(120);
            runner
                .run_captured(&mut build, deadline, None)
                .unwrap()
                .expect("the build ends in time")
        };

        for allowed in [
            "FROM alpine\n",
            "# syntax=docker/dockerfile:1\nFROM alpine:3.24 AS base\nFROM base\n",
            "FROM gcr.io/distroless/static-debian13:nonroot\n",
            "FROM scratch\nCOPY Dockerfile /\n",
        ] {
            let built = build(allowed);
            assert!(built.success(), "{allowed}{}", built.stderr);
        }
        for refused in [
            "FROM busybox\n",
            "ARG BASE=busybox\nFROM $BASE\n",
            "FROM alpine\nCOPY --from=busybox /bin/busybox /\n",
            "FROM alpine\nRUN --mount=from=busybox,target=/b true\n",
        ] {
            let built = build(refused);
            assert!(!built.success(), "{refused}");
            assert_eq!(
                denied_image(&built.stderr),
                Some("busybox:latest"),
                "{refused}"
            );
        }
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux image"]
    fn a_build_step_past_the_memory_limit_is_killed() {
        let runner = DockerRunner::default();
        let context = tempfile::TempDir::with_prefix("dojo-build-test-").unwrap();
        // `tail` keeps the whole stream in memory: 3 GB against a limit of 2 GB.
        let recipe = "FROM dojo-linux\nRUN bash -o pipefail -c 'head -c 3G /dev/zero | tail -c 3G | wc -c'\n";
        fs::write(context.path().join("Dockerfile"), recipe).unwrap();
        let mut build = runner.docker_command();
        build
            .args(["build", "--network", "none", "--no-cache"])
            .args(BUILD_RESOURCES)
            .arg(context.path());
        // Filling 2 GB takes over a minute on a busy machine.
        let deadline = Instant::now() + Duration::from_secs(240);
        let built = runner.run_captured(&mut build, deadline, None).unwrap();
        assert!(!built.expect("the build ends in time").success());
    }

    #[test]
    fn the_build_log_keeps_its_last_lines() {
        assert_eq!(tail("a\nb\nc\nd", 2), "c\nd");
        assert_eq!(tail("a", 5), "a");
    }

    #[test]
    fn mounts_are_read_only() {
        assert_eq!(
            bind(Path::new("/tmp/x"), "/work"),
            "type=bind,source=/tmp/x,target=/work,readonly"
        );
    }
}
