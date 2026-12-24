//! Runs a command with a time limit, a cancel switch and a cap on the output it keeps.

use dojo_core::RunnerError;
use std::io::Read;
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex, PoisonError, mpsc};
use std::thread;
use std::time::{Duration, Instant};

/// How much of the start and of the end of each stream is kept. No real test run comes
/// close; a program that prints in a loop goes far past it.
const KEPT_HEAD: usize = 2 * 1024 * 1024;
const KEPT_TAIL: usize = 2 * 1024 * 1024;

/// How long to wait for the end of the output of a process that has exited. Only a
/// process it left behind, holding the pipe open, takes this long.
const OUTPUT_END: Duration = Duration::from_secs(5);

const FIRST_POLL: Duration = Duration::from_millis(5);
const LAST_POLL: Duration = Duration::from_millis(100);

/// What a finished process printed. `code` is `None` when it was killed by a signal.
#[derive(Debug)]
pub struct Captured {
    pub code: Option<i32>,
    pub stdout: String,
    pub stderr: String,
}

impl Captured {
    pub fn success(&self) -> bool {
        self.code == Some(0)
    }
}

/// Runs `command` for at most `limit`. `None` when it had to be stopped.
pub fn output_within(
    command: &mut Command,
    limit: Duration,
) -> Result<Option<Captured>, RunnerError> {
    run(
        command,
        Instant::now() + limit,
        &AtomicBool::new(false),
        || {},
    )
}

/// Runs `command` until it exits, `deadline` passes (`None`) or `cancelled` is set (an
/// error). A stopped process is killed first, then `clean_up` runs, so it finds nothing
/// that is still being created.
pub(crate) fn run(
    command: &mut Command,
    deadline: Instant,
    cancelled: &AtomicBool,
    clean_up: impl FnOnce(),
) -> Result<Option<Captured>, RunnerError> {
    if cancelled.load(Ordering::Relaxed) {
        return Err(cancelled_error());
    }
    let program = command.get_program().to_string_lossy().into_owned();
    let mut child = command
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|error| match error.kind() {
            std::io::ErrorKind::NotFound => format!("`{program}` was not found: is it installed?"),
            _ => format!("cannot start {program}: {error}"),
        })?;
    // The pipes are drained from the start: a process that writes more than the pipe
    // buffer would otherwise block on a full pipe and never exit.
    let stdout = child.stdout.take().map(OutputReader::start);
    let stderr = child.stderr.take().map(OutputReader::start);
    let mut pause = FIRST_POLL;
    loop {
        if let Some(status) = child.try_wait()? {
            let read = |reader: Option<OutputReader>| {
                reader.map(OutputReader::into_text).unwrap_or_default()
            };
            return Ok(Some(Captured {
                code: status.code(),
                stdout: read(stdout),
                stderr: read(stderr),
            }));
        }
        let stop = cancelled.load(Ordering::Relaxed);
        if stop || Instant::now() >= deadline {
            // The readers are left behind: a grandchild may hold the pipes open.
            stop_tree(&mut child);
            let _ = child.wait();
            clean_up();
            return if stop {
                Err(cancelled_error())
            } else {
                Ok(None)
            };
        }
        thread::sleep(pause);
        pause = (pause * 2).min(LAST_POLL);
    }
}

/// Kills the process and, on Windows, what it started: `docker build` hands the work to
/// `docker-buildx`, which would go on building there. Elsewhere it ends with its parent.
fn stop_tree(child: &mut Child) {
    #[cfg(windows)]
    let _ = Command::new("taskkill")
        .args(["/T", "/F", "/PID", &child.id().to_string()])
        .stdin(Stdio::null())
        .output();
    let _ = child.kill();
}

fn cancelled_error() -> RunnerError {
    "The check was cancelled.".into()
}

/// Reads a pipe on a thread of its own.
struct OutputReader {
    kept: Arc<Mutex<Kept>>,
    /// Disconnected when the pipe closes.
    open: mpsc::Receiver<()>,
}

impl OutputReader {
    fn start(mut pipe: impl Read + Send + 'static) -> Self {
        let kept = Arc::new(Mutex::new(Kept::new(KEPT_HEAD, KEPT_TAIL)));
        let (closed, open) = mpsc::channel::<()>();
        let shared = Arc::clone(&kept);
        thread::spawn(move || {
            let _closed = closed;
            let mut chunk = [0; 64 * 1024];
            loop {
                match pipe.read(&mut chunk) {
                    Ok(0) => break,
                    Ok(read) => shared
                        .lock()
                        .unwrap_or_else(PoisonError::into_inner)
                        .push(&chunk[..read]),
                    Err(error) if error.kind() == std::io::ErrorKind::Interrupted => {}
                    Err(_) => break,
                }
            }
        });
        Self { kept, open }
    }

    fn into_text(self) -> String {
        let _ = self.open.recv_timeout(OUTPUT_END);
        let mut kept = self.kept.lock().unwrap_or_else(PoisonError::into_inner);
        std::mem::replace(&mut *kept, Kept::new(0, 0)).into_text()
    }
}

/// The first `head_limit` and the last `tail_limit` bytes of a stream.
struct Kept {
    head: Vec<u8>,
    tail: Vec<u8>,
    head_limit: usize,
    tail_limit: usize,
    dropped: u64,
}

impl Kept {
    fn new(head_limit: usize, tail_limit: usize) -> Self {
        Self {
            head: Vec::new(),
            tail: Vec::new(),
            head_limit,
            tail_limit,
            dropped: 0,
        }
    }

    fn push(&mut self, bytes: &[u8]) {
        let room = (self.head_limit - self.head.len()).min(bytes.len());
        self.head.extend_from_slice(&bytes[..room]);
        self.tail.extend_from_slice(&bytes[room..]);
        // Trimmed only at twice the limit, so the bytes are not moved on every read.
        if self.tail.len() > self.tail_limit * 2 {
            self.trim_tail();
        }
    }

    fn trim_tail(&mut self) {
        let extra = self.tail.len().saturating_sub(self.tail_limit);
        self.tail.drain(..extra);
        self.dropped += extra as u64;
    }

    /// The text, with a line saying how much is missing when something was left out.
    /// The lines cut in half around the gap go too, so none is misread as a test result.
    fn into_text(mut self) -> String {
        self.trim_tail();
        if self.dropped == 0 {
            self.head.append(&mut self.tail);
            return String::from_utf8_lossy(&self.head).into_owned();
        }
        let head_end = self.head.iter().rposition(|byte| *byte == b'\n');
        let tail_start = self.tail.iter().position(|byte| *byte == b'\n');
        let head = &self.head[..head_end.unwrap_or(self.head.len())];
        let tail = &self.tail[tail_start.map_or(0, |at| at + 1)..];
        format!(
            "{}\n[dojo: about {} KiB of output left out here]\n{}",
            String::from_utf8_lossy(head),
            self.dropped / 1024 + 1,
            String::from_utf8_lossy(tail)
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::Path;

    /// A command that prints the file at `path` to stdout.
    fn print_file(path: &Path) -> Command {
        if cfg!(windows) {
            let mut command = Command::new("cmd");
            command.arg("/C").arg("type").arg(path);
            command
        } else {
            let mut command = Command::new("cat");
            command.arg(path);
            command
        }
    }

    /// A command that runs for about 30 seconds.
    fn slow() -> Command {
        if cfg!(windows) {
            let mut command = Command::new("ping");
            command.args(["-n", "31", "127.0.0.1"]);
            command
        } else {
            let mut command = Command::new("sleep");
            command.arg("30");
            command
        }
    }

    fn printed(lines: usize) -> String {
        let dir = tempfile::tempdir().unwrap();
        let file = dir.path().join("big.txt");
        std::fs::write(&file, ("x".repeat(99) + "\n").repeat(lines)).unwrap();
        let captured = output_within(&mut print_file(&file), Duration::from_secs(30))
            .unwrap()
            .expect("it finishes in time");
        assert!(captured.success());
        captured.stdout
    }

    #[test]
    fn output_larger_than_the_pipe_buffer_is_read_whole() {
        assert!(printed(10_000).len() >= 1_000_000);
    }

    #[test]
    fn output_past_the_cap_is_cut_in_the_middle() {
        let text = printed(100_000);
        assert!(text.len() <= KEPT_HEAD + KEPT_TAIL + 100, "{}", text.len());
        assert!(text.contains("of output left out here"));
    }

    #[test]
    fn a_process_past_its_limit_is_stopped() {
        let started = Instant::now();
        let result = output_within(&mut slow(), Duration::from_millis(200)).unwrap();
        assert!(result.is_none());
        assert!(started.elapsed() < Duration::from_secs(10));
    }

    #[test]
    fn cancelling_stops_the_process_and_cleans_up() {
        let cancelled = std::sync::Arc::new(AtomicBool::new(false));
        let switch = std::sync::Arc::clone(&cancelled);
        thread::spawn(move || {
            thread::sleep(Duration::from_millis(200));
            switch.store(true, Ordering::Relaxed);
        });
        let started = Instant::now();
        let mut cleaned = false;
        let deadline = started + Duration::from_secs(25);
        let result = run(&mut slow(), deadline, &cancelled, || cleaned = true);
        assert!(result.is_err());
        assert!(cleaned);
        assert!(started.elapsed() < Duration::from_secs(10));
        assert!(
            run(&mut slow(), deadline, &cancelled, || {}).is_err(),
            "nothing starts after a cancel"
        );
    }

    #[test]
    fn the_gap_never_leaves_half_a_line() {
        let mut kept = Kept::new(12, 12);
        for line in [
            "one ok\n",
            "two FAILED\n",
            "three ok\n",
            "four FAILED\n",
            "5 ok\n",
        ] {
            kept.push(line.as_bytes());
        }
        let text = kept.into_text();
        let lines: Vec<&str> = text.lines().collect();
        assert_eq!(lines.first(), Some(&"one ok"));
        assert_eq!(lines.last(), Some(&"5 ok"));
        assert_eq!(lines.len(), 3, "{text}");
    }

    #[test]
    fn short_output_is_untouched() {
        let mut kept = Kept::new(4, 4);
        kept.push(b"abcdef");
        assert_eq!(kept.into_text(), "abcdef");
    }
}
