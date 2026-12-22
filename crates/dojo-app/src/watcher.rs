//! Watches the workspace and reports which kata folder changed, debounced.

use notify::{Event, RecommendedWatcher, RecursiveMode, Watcher};
use std::path::{Component, Path, PathBuf};
use std::sync::mpsc::{self, Receiver};
use std::time::{Duration, Instant};

/// Wait this long after the last save before checking, so one save = one check.
const DEBOUNCE: Duration = Duration::from_millis(700);
const IGNORED_DIRS: [&str; 4] = ["target", "build", ".git", "node_modules"];

pub struct WorkspaceWatcher {
    _watcher: RecommendedWatcher,
    events: Receiver<notify::Result<Event>>,
    root: PathBuf,
    /// One changed path per kata folder, and when the last change of any of them came.
    pending: Vec<PathBuf>,
    last_change: Option<Instant>,
}

impl WorkspaceWatcher {
    pub fn start(root: &Path) -> notify::Result<Self> {
        let (sender, events) = mpsc::channel();
        let mut watcher = notify::recommended_watcher(sender)?;
        watcher.watch(root, RecursiveMode::Recursive)?;
        Ok(Self {
            _watcher: watcher,
            events,
            root: root.to_path_buf(),
            pending: Vec::new(),
            last_change: None,
        })
    }

    /// Once the workspace has been quiet for the debounce period: one changed path per
    /// kata folder that changed, so saves in two katas check both.
    pub fn settled_changes(&mut self) -> Vec<PathBuf> {
        while let Ok(Ok(event)) = self.events.try_recv() {
            for path in event.paths.into_iter().filter(|path| !is_ignored(path)) {
                remember(&mut self.pending, &self.root, path);
                self.last_change = Some(Instant::now());
            }
        }
        match self.last_change {
            Some(changed_at) if changed_at.elapsed() >= DEBOUNCE => {
                self.last_change = None;
                std::mem::take(&mut self.pending)
            }
            _ => Vec::new(),
        }
    }
}

/// `<root>/<track>/<phase>/<slug>`: the folder a check belongs to.
fn kata_folder(root: &Path, path: &Path) -> PathBuf {
    match path.strip_prefix(root) {
        Ok(relative) => root.join(relative.components().take(3).collect::<PathBuf>()),
        Err(_) => path.to_path_buf(),
    }
}

/// Keeps `path` unless a path of the same kata folder is already waiting.
fn remember(pending: &mut Vec<PathBuf>, root: &Path, path: PathBuf) {
    let folder = kata_folder(root, &path);
    if !pending
        .iter()
        .any(|known| kata_folder(root, known) == folder)
    {
        pending.push(path);
    }
}

fn is_ignored(path: &Path) -> bool {
    path.components().any(|component| match component {
        Component::Normal(name) => IGNORED_DIRS.iter().any(|ignored| name == *ignored),
        _ => false,
    })
}

#[cfg(test)]
mod tests {
    use super::{is_ignored, remember};
    use std::path::{Path, PathBuf};

    #[test]
    fn saves_in_two_katas_are_both_kept_and_a_kata_is_kept_once() {
        let root = Path::new("ws");
        let mut pending = Vec::new();
        for path in [
            "ws/rust/p0/hello/src/lib.rs",
            "ws/rust/p0/hello/Cargo.toml",
            "ws/go/p1/maps/maps.go",
        ] {
            remember(&mut pending, root, PathBuf::from(path));
        }
        assert_eq!(
            pending,
            [
                PathBuf::from("ws/rust/p0/hello/src/lib.rs"),
                PathBuf::from("ws/go/p1/maps/maps.go")
            ]
        );
    }

    #[test]
    fn build_output_and_git_changes_are_ignored() {
        assert!(is_ignored(Path::new("ws/rust/p0/hello/target/debug/x")));
        assert!(is_ignored(Path::new("ws/.git/index")));
        assert!(is_ignored(Path::new("ws/cpp/p2/buffer/build/kata_tests")));
        assert!(!is_ignored(Path::new("ws/rust/p0/hello/src/lib.rs")));
    }
}
