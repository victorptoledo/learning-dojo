//! Runs kata checks on a background thread so the TUI stays responsive.

use dojo_core::{CheckPart, CheckReport, Kata, KataRunner};
use std::path::PathBuf;
use std::sync::Arc;
use std::sync::mpsc::{self, Receiver, Sender, TryRecvError};
use std::thread;
use std::time::Duration;

/// Which node a check belongs to and where its solution lives.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CheckTarget {
    pub track_id: String,
    /// The node id, the practice kata id or the sidequest stage id, by `kind`.
    pub node_id: String,
    pub kata_dir: PathBuf,
    pub kind: TargetKind,
}

/// What a passing check earns.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TargetKind {
    /// A track node: completion and track XP.
    Node,
    /// A practice (remedial) kata: practice XP, never a completion.
    Practice,
    /// A sidequest stage: sidequest XP and the next stage, never a completion.
    Stage,
}

pub struct FinishedCheck {
    pub target: CheckTarget,
    /// `Err` when the checks could not run at all (no Docker, image missing).
    pub result: Result<CheckReport, String>,
}

pub struct CheckQueue {
    runner: Arc<dyn KataRunner + Send + Sync>,
    sender: Sender<FinishedCheck>,
    receiver: Receiver<FinishedCheck>,
    running: Option<CheckTarget>,
    /// Checks asked for while another one ran, oldest first: each starts when the one
    /// before it finishes, so a save made during a check is never lost. A folder waits
    /// once: a newer request for it replaces the older one.
    pending: Vec<(CheckTarget, Vec<CheckPart>)>,
}

impl CheckQueue {
    pub fn new(runner: Arc<dyn KataRunner + Send + Sync>) -> Self {
        let (sender, receiver) = mpsc::channel();
        Self {
            runner,
            sender,
            receiver,
            running: None,
            pending: Vec::new(),
        }
    }

    pub fn running(&self) -> Option<&CheckTarget> {
        self.running.as_ref()
    }

    /// Starts a check, or queues it when one is already running. Returns whether it started.
    pub fn start(&mut self, target: CheckTarget, kata: Kata) -> bool {
        let tests_dirs = vec![kata.tests_dir.clone()];
        self.start_parts(target, vec![CheckPart { kata, tests_dirs }])
    }

    /// Starts a check made of several runs (a sidequest stage). While another check runs
    /// it is queued instead and starts when that one finishes; returns whether it started now.
    pub fn start_parts(&mut self, target: CheckTarget, parts: Vec<CheckPart>) -> bool {
        if self.running.is_some() {
            self.pending
                .retain(|(waiting, _)| waiting.kata_dir != target.kata_dir);
            self.pending.push((target, parts));
            return false;
        }
        self.running = Some(target.clone());
        let runner = Arc::clone(&self.runner);
        let sender = self.sender.clone();
        thread::spawn(move || {
            // A panic in the runner must still report back, or `running` would stay set
            // and no check could start again until the app restarts.
            let outcome = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                match parts.as_slice() {
                    [single] if single.tests_dirs == [single.kata.tests_dir.clone()] => {
                        runner.check(&single.kata, &target.kata_dir)
                    }
                    _ => dojo_runner::check_parts(runner.as_ref(), &parts, &target.kata_dir),
                }
                .map_err(|error| error.to_string())
            }));
            let result = outcome
                .unwrap_or_else(|_| Err("the check stopped unexpectedly; try again".to_string()));
            let _ = sender.send(FinishedCheck { target, result });
        });
        true
    }

    /// How many checks wait for the running one to finish.
    #[cfg(test)]
    pub fn pending(&self) -> usize {
        self.pending.len()
    }

    /// Starts the queued check once nothing is running. Returns its target when it started.
    pub fn start_pending(&mut self) -> Option<CheckTarget> {
        if self.running.is_some() {
            return None;
        }
        if self.pending.is_empty() {
            return None;
        }
        let (target, parts) = self.pending.remove(0);
        self.start_parts(target.clone(), parts);
        Some(target)
    }

    /// The finished check, if the background run completed since the last call.
    pub fn poll(&mut self) -> Option<FinishedCheck> {
        match self.receiver.try_recv() {
            Ok(finished) => {
                self.running = None;
                Some(finished)
            }
            Err(TryRecvError::Empty | TryRecvError::Disconnected) => None,
        }
    }

    /// Drops the queue and waits up to `limit` for the running check, which the caller has
    /// just cancelled, to clean up after itself. Returns whether nothing runs any more.
    pub fn close(&mut self, limit: Duration) -> bool {
        self.pending.clear();
        if self.running.is_some() && self.receiver.recv_timeout(limit).is_ok() {
            self.running = None;
        }
        self.running.is_none()
    }

    /// Blocks until the running check finishes.
    #[cfg(test)]
    pub fn wait(&mut self) -> Option<FinishedCheck> {
        self.running.as_ref()?;
        let finished = self.receiver.recv().ok()?;
        self.running = None;
        Some(finished)
    }
}
