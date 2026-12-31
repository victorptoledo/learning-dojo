use crate::libtest::parse_cargo_test;
use crate::process::{self, Captured};
use crate::staging::stage_check;
use dojo_core::{
    CheckOutcome, CheckReport, Kata, KataLanguage, KataRunner, RunnerError, is_runner_image,
};
use std::collections::hash_map::DefaultHasher;
use std::hash::{Hash, Hasher};
use std::path::Path;
use std::process::Command;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

pub(crate) const POLL_INTERVAL: Duration = Duration::from_millis(100);

/// Longest wait for a `docker` command that should answer at once.
const DOCKER_ANSWER: Duration = Duration::from_secs(60);
/// The same for removing what a check leaves behind, which also runs while the app closes.
const CLEAN_UP_ANSWER: Duration = Duration::from_secs(10);
/// A container stops itself this long after the dojo should have stopped it.
const CONTAINER_GRACE: Duration = Duration::from_secs(10);
/// What a check created counts as left behind this long after its time limit.
const LEFTOVER_GRACE: Duration = Duration::from_secs(120);
/// No check runs longer than this, whatever the content says.
pub(crate) const MAX_LIMIT_SECS: u32 = 600;

/// Limits applied to every check container. The output is read while the container runs,
/// so Docker keeps no copy of it on disk.
pub(crate) const SANDBOX_FLAGS: [&str; 13] = [
    "--network",
    "none",
    "--cpus",
    "2",
    "--memory",
    "1g",
    "--pids-limit",
    "256",
    "--cap-drop",
    "ALL",
    "--security-opt=no-new-privileges",
    "--log-driver",
    "none",
];

/// Runs checks with the local `docker` CLI.
pub struct DockerRunner {
    docker: String,
    cancelled: AtomicBool,
}

impl Default for DockerRunner {
    fn default() -> Self {
        Self {
            docker: "docker".to_string(),
            cancelled: AtomicBool::new(false),
        }
    }
}

impl KataRunner for DockerRunner {
    fn check(&self, kata: &Kata, solution_dir: &Path) -> Result<CheckReport, RunnerError> {
        if kata.language() == KataLanguage::Docker {
            return self.check_image_kata(kata, solution_dir);
        }
        let image_command = self.image_command(&kata.runner.image)?;
        let staging = stage_check(kata, solution_dir)?;
        let limit = time_limit(kata);
        let container = check_name(limit);
        let started = Instant::now();
        let mut command = self.docker_command();
        command
            .args(["run", "--rm", "--name", &container])
            .args(SANDBOX_FLAGS)
            .arg("--mount")
            .arg(format!(
                "type=bind,source={},target=/work",
                staging.path().display()
            ))
            .arg("--mount")
            .arg(format!(
                "type=volume,source={},target=/target",
                cache_volume(kata)
            ))
            .args(self_stopping(&kata.runner.image, &image_command, limit));
        let finished = self.run_captured(&mut command, started + limit, Some(&container))?;
        let duration_ms = started.elapsed().as_millis() as u64;
        Ok(match finished {
            Some(run) => parse_cargo_test(
                &format!("{}\n{}\n", run.stdout, run.stderr),
                run.success(),
                duration_ms,
            ),
            None => CheckReport {
                outcome: CheckOutcome::TimedOut,
                tests: Vec::new(),
                details: format!(
                    "Stopped after {} s. Look for an infinite loop.",
                    kata.runner.timeout_secs
                ),
                duration_ms,
            },
        })
    }
}

impl DockerRunner {
    pub(crate) fn is_cancelled(&self) -> bool {
        self.cancelled.load(Ordering::Relaxed)
    }

    pub(crate) fn docker_command(&self) -> Command {
        Command::new(&self.docker)
    }

    /// Stops the running check and every later one: its container is removed and `check`
    /// returns an error. For when the app closes.
    pub fn cancel(&self) {
        self.cancelled.store(true, Ordering::Relaxed);
    }

    /// Runs a docker command until `deadline` (`None` when it passes) or a cancel. When it
    /// runs a named container, stopping it removes the container too.
    pub(crate) fn run_captured(
        &self,
        command: &mut Command,
        deadline: Instant,
        container: Option<&str>,
    ) -> Result<Option<Captured>, RunnerError> {
        process::run(command, deadline, &self.cancelled, || {
            if let Some(name) = container {
                self.remove_container(name);
            }
        })
    }

    /// Runs a docker command that should answer at once.
    pub(crate) fn ask(&self, args: &[&str]) -> Result<Captured, RunnerError> {
        let mut command = self.docker_command();
        command.args(args);
        self.run_captured(&mut command, Instant::now() + DOCKER_ANSWER, None)?
            .ok_or_else(|| {
                "Docker is not answering. Wait for Docker Desktop to finish starting, or restart it."
                    .into()
            })
    }

    /// Removes something a check created. It runs after a cancel too, and a failure only
    /// means there was nothing to remove.
    fn clean_up(&self, args: &[&str]) {
        let _ = process::output_within(self.docker_command().args(args), CLEAN_UP_ANSWER);
    }

    pub(crate) fn remove_container(&self, name: &str) {
        self.clean_up(&["rm", "--force", "--volumes", name]);
    }

    pub(crate) fn remove_image(&self, name: &str) {
        self.clean_up(&["image", "rm", "--force", name]);
    }

    /// The command the kata image runs. Fails with an actionable message when Docker or
    /// the image is missing.
    pub(crate) fn image_command(&self, image: &str) -> Result<Vec<String>, RunnerError> {
        if !is_runner_image(image) {
            return Err(format!("`{image}` is not a dojo image.").into());
        }
        let found = self.ask(&[
            "image",
            "inspect",
            "--format",
            "{{json .Config.Entrypoint}}\n{{json .Config.Cmd}}",
            image,
        ])?;
        if found.success() {
            return parse_image_command(&found.stdout)
                .ok_or_else(|| format!("The image `{image}` has no command to run.").into());
        }
        Err(inspect_problem(image, &found.stderr).into())
    }

    /// Removes the containers and images of checks whose dojo is gone (closed window,
    /// killed process, power cut). Only names this runner gave are looked at, and only
    /// well after their check's time limit, so another dojo's running check is safe.
    /// Returns how many were removed.
    pub fn remove_leftovers(&self) -> Result<usize, RunnerError> {
        let now = unix_now().as_secs();
        let containers = self.ask(&[
            "ps",
            "--all",
            "--filter",
            &format!("name={CHECK_PREFIX}"),
            "--format",
            "{{.Names}}",
        ])?;
        let images = self.ask(&[
            "image",
            "ls",
            "--filter",
            &format!("reference={CHECK_PREFIX}*"),
            "--format",
            "{{.Repository}}:{{.Tag}}",
        ])?;
        let containers = leftovers(&containers.stdout, now);
        let images = leftovers(&images.stdout, now);
        for name in &containers {
            self.remove_container(name);
        }
        for name in &images {
            self.remove_image(name);
        }
        Ok(containers.len() + images.len())
    }
}

/// How long the check of `kata` may take.
pub(crate) fn time_limit(kata: &Kata) -> Duration {
    Duration::from_secs(kata.runner.timeout_secs.min(MAX_LIMIT_SECS).into())
}

/// `docker run` arguments from the image on: the image's own command under `timeout`, so
/// the container ends by itself even when no dojo is left to stop it. `--init` puts a small
/// init process first: `timeout` does not collect orphans, so a background process that
/// ended would still look alive to a script.
pub(crate) fn self_stopping(image: &str, command: &[String], limit: Duration) -> Vec<String> {
    let seconds = (limit + CONTAINER_GRACE).as_secs().to_string();
    [
        "--init",
        "--entrypoint",
        "timeout",
        image,
        "-s",
        "KILL",
        &seconds,
    ]
    .into_iter()
    .map(str::to_string)
    .chain(command.iter().cloned())
    .collect()
}

/// Why `docker image inspect` failed. A missing image is also an "error from daemon".
fn inspect_problem(image: &str, stderr: &str) -> String {
    let missing = stderr.to_lowercase().contains("no such image");
    if !missing && (stderr.contains("failed to connect") || stderr.contains("daemon")) {
        return "Docker is not running. Start Docker Desktop and try again.".to_string();
    }
    format!("The image `{image}` is not built yet. Run `dojo runner build`.")
}

/// The entry point and command of an image, from two lines of JSON (`null` or a list).
fn parse_image_command(text: &str) -> Option<Vec<String>> {
    let mut command = Vec::new();
    for line in text.lines().filter(|line| !line.trim().is_empty()) {
        let part: Option<Vec<String>> = serde_json::from_str(line).ok()?;
        command.extend(part.unwrap_or_default());
    }
    (!command.is_empty()).then_some(command)
}

/// Prefix of everything a check creates in Docker.
const CHECK_PREFIX: &str = "dojo-check-";

/// A unique name that also says until when it may be in use:
/// `dojo-check-<pid>-<nanos>-x<unix seconds>`.
pub(crate) fn check_name(limit: Duration) -> String {
    let now = unix_now();
    format!(
        "{CHECK_PREFIX}{}-{}-x{}",
        std::process::id(),
        now.as_nanos(),
        (now + limit + LEFTOVER_GRACE).as_secs()
    )
}

/// The names in a docker listing that `check_name` made (with or without a suffix) and
/// whose time has passed.
fn leftovers(listing: &str, now: u64) -> Vec<String> {
    let expired = |name: &str| {
        name.strip_prefix(CHECK_PREFIX)
            .and_then(|rest| rest.split(['-', ':']).nth(2))
            .and_then(|part| part.strip_prefix('x'))
            .and_then(|seconds| seconds.parse::<u64>().ok())
            .is_some_and(|until| until < now)
    };
    listing
        .lines()
        .map(str::trim)
        .filter(|name| expired(name))
        .map(str::to_string)
        .collect()
}

fn unix_now() -> Duration {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
}

/// Prefix of the build cache volumes, one per kata.
const CACHE_VOLUME_PREFIX: &str = "dojo-target-";

/// One build cache per kata, so re-checks only recompile the learner's crate. The name
/// comes from the starter's path, so a moved repository starts new caches; `prune_caches`
/// removes the old ones.
fn cache_volume(kata: &Kata) -> String {
    let mut hasher = DefaultHasher::new();
    kata.starter_dir.hash(&mut hasher);
    format!("{CACHE_VOLUME_PREFIX}{:016x}", hasher.finish())
}

/// The cache volumes among the lines of `docker volume ls --quiet`. Docker's name filter
/// matches anywhere in the name, so the prefix is checked again here.
fn cache_volumes(listing: &str) -> Vec<String> {
    listing
        .lines()
        .map(str::trim)
        .filter(|name| name.starts_with(CACHE_VOLUME_PREFIX))
        .map(str::to_string)
        .collect()
}

/// Removes every build cache volume (`dojo runner prune`). Nothing else is kept in them:
/// the next check of a kata rebuilds its cache. Returns how many were removed and how many
/// are in use by a running check.
pub fn prune_caches() -> Result<(usize, usize), RunnerError> {
    let listing = Command::new("docker")
        .args(["volume", "ls", "--quiet", "--filter"])
        .arg(format!("name={CACHE_VOLUME_PREFIX}"))
        .output()
        .map_err(|error| format!("cannot start docker: {error}"))?;
    if !listing.status.success() {
        return Err(format!(
            "cannot list the Docker volumes: {}",
            String::from_utf8_lossy(&listing.stderr).trim()
        )
        .into());
    }
    let (mut removed, mut in_use) = (0, 0);
    for volume in cache_volumes(&String::from_utf8_lossy(&listing.stdout)) {
        let gone = Command::new("docker")
            .args(["volume", "rm", &volume])
            .output()
            .is_ok_and(|output| output.status.success());
        if gone {
            removed += 1;
        } else {
            in_use += 1;
        }
    }
    Ok((removed, in_use))
}

/// Builds every image under `images_dir/<name>/Dockerfile` as `dojo-<name>`.
/// Docker's own progress output goes straight to the terminal.
pub fn build_images(images_dir: &Path) -> Result<Vec<String>, RunnerError> {
    let mut built = Vec::new();
    let mut dirs: Vec<_> = std::fs::read_dir(images_dir)
        .map_err(|error| format!("cannot read {}: {error}", images_dir.display()))?
        .filter_map(|entry| entry.ok().map(|e| e.path()))
        .filter(|path| path.join("Dockerfile").is_file())
        .collect();
    dirs.sort();
    for dir in dirs {
        let name = dir
            .file_name()
            .map(|n| n.to_string_lossy().into_owned())
            .unwrap_or_default();
        let tag = format!("dojo-{name}");
        let status = Command::new("docker")
            .args(["build", "--tag", &tag])
            .arg(&dir)
            .status()
            .map_err(|error| format!("cannot start docker: {error}"))?;
        if !status.success() {
            return Err(format!("building `{tag}` failed").into());
        }
        built.push(tag);
    }
    Ok(built)
}

#[cfg(test)]
mod tests {
    #[test]
    fn only_volumes_with_the_cache_prefix_are_pruned() {
        let listing = "dojo-target-00ff\nmy-dojo-target-1\n  dojo-target-ab12  \npgdata\n";
        assert_eq!(
            super::cache_volumes(listing),
            ["dojo-target-00ff", "dojo-target-ab12"]
        );
    }

    use super::*;

    #[test]
    fn the_container_stops_itself_after_the_dojo_would_have() {
        let command = ["/opt/dojo/check.sh".to_string()];
        assert_eq!(
            self_stopping("dojo-sql", &command, Duration::from_secs(60)),
            [
                "--init",
                "--entrypoint",
                "timeout",
                "dojo-sql",
                "-s",
                "KILL",
                "70",
                "/opt/dojo/check.sh"
            ]
        );
    }

    #[test]
    fn the_image_command_is_its_entry_point_and_arguments() {
        assert_eq!(
            parse_image_command("null\n[\"cargo\",\"test\"]\n").unwrap(),
            ["cargo", "test"]
        );
        assert_eq!(
            parse_image_command("[\"tini\"]\n[\"run\"]\n").unwrap(),
            ["tini", "run"]
        );
        assert!(parse_image_command("null\nnull\n").is_none());
    }

    #[test]
    fn a_missing_image_is_not_mistaken_for_a_stopped_docker() {
        let missing = "Error response from daemon: No such image: dojo-sql:latest";
        assert!(inspect_problem("dojo-sql", missing).contains("not built yet"));
        let stopped = "failed to connect to the docker API; check if the daemon is running";
        assert!(inspect_problem("dojo-sql", stopped).contains("not running"));
    }

    #[test]
    fn only_expired_names_of_checks_are_leftovers() {
        let running = check_name(Duration::from_secs(60));
        let listing = format!(
            "{running}\ndojo-check-12-345-x100\ndojo-check-12-345-x100-app\ndojo-check-12-345-x100:kata\ndojo-check-12-345\nmy-dojo-check-1-2-x100\ndojo-check-mine\npostgres\n"
        );
        assert_eq!(
            leftovers(&listing, unix_now().as_secs()),
            [
                "dojo-check-12-345-x100",
                "dojo-check-12-345-x100-app",
                "dojo-check-12-345-x100:kata"
            ]
        );
    }

    /// `docker run` of a dojo image with every limit of a check.
    fn sandboxed(name: &str, image: &str, command: &[&str], limit: Duration) -> Command {
        let command: Vec<String> = command.iter().map(|part| part.to_string()).collect();
        let mut run = DockerRunner::default().docker_command();
        run.args(["run", "--name", name])
            .args(SANDBOX_FLAGS)
            .args(self_stopping(image, &command, limit));
        run
    }

    fn exists(runner: &DockerRunner, container: &str) -> bool {
        runner.ask(&["inspect", container]).unwrap().success()
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux and dojo-java images"]
    fn a_container_nobody_stops_ends_by_itself() {
        for image in ["dojo-linux", "dojo-java"] {
            let name = check_name(Duration::ZERO);
            let started = Instant::now();
            let forever = ["sh", "-c", "while :; do :; done"];
            let run = process::output_within(
                &mut sandboxed(&name, image, &forever, Duration::ZERO),
                Duration::from_secs(40),
            );
            DockerRunner::default().remove_container(&name);
            let run = run.unwrap().expect("the container ended by itself");
            assert!(!run.success());
            assert!(started.elapsed() >= CONTAINER_GRACE);
        }
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux image"]
    fn an_orphan_that_ended_does_not_look_alive() {
        let name = check_name(Duration::from_secs(10));
        // The subshell ends first, so its `sleep` is left to the container's first process.
        let script = "pid=$( (sleep 1 >/dev/null & echo $!) ); sleep 2; ! kill -0 \"$pid\"";
        let mut command = sandboxed(
            &name,
            "dojo-linux",
            &["bash", "-c", script],
            Duration::from_secs(10),
        );
        let run = process::output_within(&mut command, Duration::from_secs(60));
        DockerRunner::default().remove_container(&name);
        assert!(run.unwrap().expect("it ends in time").success());
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux image"]
    fn cancelling_removes_the_running_container() {
        let runner = std::sync::Arc::new(DockerRunner::default());
        let name = check_name(Duration::from_secs(30));
        let canceller = std::sync::Arc::clone(&runner);
        std::thread::spawn(move || {
            std::thread::sleep(Duration::from_secs(4));
            canceller.cancel();
        });
        let mut command = sandboxed(
            &name,
            "dojo-linux",
            &["sleep", "30"],
            Duration::from_secs(30),
        );
        let deadline = Instant::now() + Duration::from_secs(30);
        assert!(
            runner
                .run_captured(&mut command, deadline, Some(&name))
                .is_err()
        );
        assert!(!exists(&DockerRunner::default(), &name));
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux image"]
    fn a_build_past_its_deadline_stops() {
        let runner = DockerRunner::default();
        let context = tempfile::TempDir::with_prefix("dojo-build-test-").unwrap();
        let recipe = "FROM dojo-linux\nRUN sleep 60\n";
        std::fs::write(context.path().join("Dockerfile"), recipe).unwrap();
        let mut build = runner.docker_command();
        build
            .args(["build", "--network", "none", "--no-cache"])
            .arg(context.path());
        let deadline = Instant::now() + Duration::from_secs(5);
        assert!(
            runner
                .run_captured(&mut build, deadline, None)
                .unwrap()
                .is_none()
        );
        std::thread::sleep(Duration::from_secs(3));
        let builds = runner.ask(&["buildx", "history", "ls"]).unwrap().stdout;
        let name = context.path().file_name().unwrap().to_string_lossy();
        let ours = builds.lines().find(|line| line.contains(&*name)).unwrap();
        assert!(!ours.contains("Running"), "{ours}");
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux image"]
    fn a_program_that_prints_forever_is_capped() {
        let name = check_name(Duration::from_secs(10));
        let mut command = sandboxed(
            &name,
            "dojo-linux",
            &["timeout", "3", "yes", "one more line"],
            Duration::from_secs(10),
        );
        let run = process::output_within(&mut command, Duration::from_secs(30));
        DockerRunner::default().remove_container(&name);
        let run = run.unwrap().expect("it ends in time");
        assert!(run.stdout.contains("of output left out here"));
        assert!(run.stdout.len() < 5 * 1024 * 1024);
    }

    #[test]
    #[ignore = "needs Docker with the dojo-linux image"]
    fn only_expired_containers_are_removed() {
        let runner = DockerRunner::default();
        let expired = format!("dojo-check-{}-1-x100", std::process::id());
        let live = check_name(Duration::from_secs(60));
        for name in [&expired, &live] {
            let mut create = vec!["create", "--name", name];
            create.extend(SANDBOX_FLAGS);
            create.push("dojo-linux");
            assert!(runner.ask(&create).unwrap().success());
        }
        let removed = runner.remove_leftovers();
        let (expired_left, live_left) = (exists(&runner, &expired), exists(&runner, &live));
        runner.remove_container(&expired);
        runner.remove_container(&live);
        assert!(removed.unwrap() >= 1);
        assert!(!expired_left);
        assert!(live_left);
    }

    #[test]
    fn an_image_that_is_not_the_dojos_never_reaches_docker() {
        let error = DockerRunner::default()
            .image_command("someone/else:latest")
            .unwrap_err();
        assert!(error.to_string().contains("is not a dojo image"));
    }
}
