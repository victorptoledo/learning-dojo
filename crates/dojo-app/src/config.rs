use anyhow::{Context, Result};
use serde::Deserialize;
use std::fs;
use std::path::{Path, PathBuf};

/// `~/.dojo/config.toml`. Every key is optional; command-line flags win over it.
#[derive(Debug, Default, Deserialize)]
#[serde(deny_unknown_fields)]
struct ConfigFile {
    /// Folder where kata solutions live (a git repository of its own).
    workspace: Option<PathBuf>,
    /// Command that opens a folder or file, e.g. `code.cmd` or a path to `idea64.exe`.
    editor: Option<String>,
}

#[derive(Debug, Clone)]
pub struct Config {
    pub workspace: PathBuf,
    pub editor: String,
}

impl Config {
    pub fn load(path: &Path) -> Result<Self> {
        let file = if path.is_file() {
            let text = fs::read_to_string(path)
                .with_context(|| format!("cannot read {}", path.display()))?;
            toml::from_str(&text)
                .with_context(|| format!("invalid config in {}", path.display()))?
        } else {
            ConfigFile::default()
        };
        Ok(Self {
            workspace: file.workspace.unwrap_or_else(default_workspace),
            editor: file.editor.unwrap_or_else(crate::editor::detect_default),
        })
    }
}

pub fn dojo_home() -> PathBuf {
    std::env::home_dir().unwrap_or_default().join(".dojo")
}

/// The default on Windows before it moved to the home folder.
const OLD_WINDOWS_WORKSPACE: &str = r"C:\dev\dojo-workspace";

fn default_workspace() -> PathBuf {
    let home = std::env::home_dir().unwrap_or_default();
    let old_default = cfg!(windows).then_some(Path::new(OLD_WINDOWS_WORKSPACE));
    workspace_in(&home, old_default)
}

/// `dojo-workspace` in the home folder, unless the learner already has solutions
/// in the old default: that folder stays in use, so nothing disappears from the app.
fn workspace_in(home: &Path, old_default: Option<&Path>) -> PathBuf {
    match old_default {
        Some(old) if old.is_dir() => old.to_path_buf(),
        _ => home.join("dojo-workspace"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn missing_file_gives_defaults_and_keys_override_them() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("config.toml");
        assert_eq!(
            Config::load(&path).unwrap().editor,
            crate::editor::detect_default()
        );

        fs::write(&path, "workspace = 'D:/katas'\neditor = 'idea64'\n").unwrap();
        let config = Config::load(&path).unwrap();

        assert_eq!(config.workspace, PathBuf::from("D:/katas"));
        assert_eq!(config.editor, "idea64");
    }

    #[test]
    fn the_default_workspace_is_in_the_home_folder_unless_the_old_one_exists() {
        let dir = tempfile::tempdir().unwrap();
        let home = dir.path().join("home");
        let old = dir.path().join("dev/dojo-workspace");
        let in_home = home.join("dojo-workspace");

        assert_eq!(workspace_in(&home, None), in_home);
        assert_eq!(workspace_in(&home, Some(&old)), in_home);

        // Even with both folders on disk, the one with the earlier work wins.
        fs::create_dir_all(&old).unwrap();
        fs::create_dir_all(&in_home).unwrap();
        assert_eq!(workspace_in(&home, Some(&old)), old);
    }

    #[test]
    fn unknown_keys_are_rejected() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("config.toml");
        fs::write(&path, "workspce = 'typo'\n").unwrap();

        assert!(Config::load(&path).is_err());
    }
}
