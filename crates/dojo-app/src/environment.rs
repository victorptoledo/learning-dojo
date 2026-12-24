//! Checks, installs and updates what a node needs on this machine.

use crate::editor::Editor;
use dojo_core::{
    KnownTool, Requirement, RequirementKind, is_known_extension, is_runner_image, known_tool,
    version_at_least,
};
use dojo_runner::output_within;
use regex::Regex;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::LazyLock;
use std::time::Duration;

static VERSION: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\d+\.\d+(\.\d+)?").expect("valid regex"));

const DOCKER_DESKTOP: &str = r"C:\Program Files\Docker\Docker\Docker Desktop.exe";

/// Longest wait for a check, such as a tool printing its version.
const CHECK_LIMIT: Duration = Duration::from_secs(60);
/// Longest wait for an install or an update: an image build downloads a lot.
const INSTALL_LIMIT: Duration = Duration::from_secs(60 * 60);

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Status {
    Ready {
        detail: String,
    },
    Missing {
        hint: String,
    },
    Outdated {
        found: String,
        needed: String,
    },
    /// The requirement does not apply here (e.g. a VS Code extension with another editor).
    NotApplicable {
        reason: String,
    },
}

impl Status {
    /// Good enough to start the node.
    pub fn is_satisfied(&self) -> bool {
        matches!(self, Status::Ready { .. } | Status::NotApplicable { .. })
    }
}

/// The machine as the dojo sees it: which editor and where the runner images live.
#[derive(Debug, Clone)]
pub struct Environment {
    editor: Editor,
    images_dir: PathBuf,
}

impl Environment {
    pub fn new(editor: Editor, images_dir: &Path) -> Self {
        Self {
            editor,
            images_dir: images_dir.to_path_buf(),
        }
    }

    pub fn check(&self, requirement: &Requirement) -> Status {
        match &requirement.kind {
            RequirementKind::Tool {
                command,
                min_version,
                install_hint,
            } => match known_tool(command) {
                Some(tool) => check_tool(tool, min_version.as_deref(), install_hint),
                None => Status::Missing {
                    hint: install_hint.clone(),
                },
            },
            RequirementKind::VsCodeExtension { id } => self.check_extension(id),
            RequirementKind::DockerEngine { install_hint } => check_docker_engine(install_hint),
            RequirementKind::DockerImage { image } => check_image(image),
        }
    }

    /// Whether `install` can do the job itself, or only point the learner to it.
    pub fn can_install(&self, requirement: &Requirement) -> bool {
        match &requirement.kind {
            RequirementKind::VsCodeExtension { .. } => self.editor.is_vscode_like(),
            RequirementKind::DockerImage { .. } => true,
            RequirementKind::DockerEngine { .. } => Path::new(DOCKER_DESKTOP).is_file(),
            RequirementKind::Tool { .. } => false,
        }
    }

    pub fn install(&self, requirement: &Requirement) -> Result<String, String> {
        match &requirement.kind {
            RequirementKind::VsCodeExtension { id } => self
                .install_extension(id, &[])
                .map(|()| format!("installed {id}")),
            RequirementKind::DockerImage { image } => self.build_image(image, false),
            RequirementKind::DockerEngine { install_hint } => start_docker_desktop(install_hint),
            RequirementKind::Tool { install_hint, .. } => Err(install_hint.clone()),
        }
    }

    pub fn update(&self, requirement: &Requirement) -> Result<String, String> {
        match &requirement.kind {
            RequirementKind::Tool { command, .. } => {
                match known_tool(command).and_then(|tool| tool.update) {
                    Some([program, args @ ..]) => run(program, args, INSTALL_LIMIT)
                        .map(|_| format!("updated with `{program} {}`", args.join(" "))),
                    _ => Ok(nothing_to_update(requirement)),
                }
            }
            RequirementKind::VsCodeExtension { id } if self.editor.is_vscode_like() => self
                .install_extension(id, &["--force"])
                .map(|()| format!("updated {id}")),
            RequirementKind::DockerImage { image } => self.build_image(image, true),
            _ => Ok(nothing_to_update(requirement)),
        }
    }

    fn install_extension(&self, id: &str, more: &[&str]) -> Result<(), String> {
        if !is_known_extension(id) {
            return Err(format!("{id} is not an extension the dojo installs"));
        }
        let args = [&["--install-extension", id], more].concat();
        run(self.editor.command(), &args, INSTALL_LIMIT).map(|_| ())
    }

    fn check_extension(&self, id: &str) -> Status {
        if !self.editor.is_vscode_like() {
            return Status::NotApplicable {
                reason: "your editor is not VS Code".to_string(),
            };
        }
        match run(
            self.editor.command(),
            &["--list-extensions", "--show-versions"],
            CHECK_LIMIT,
        ) {
            Ok(listing) => extension_status(&listing, id),
            Err(error) => Status::Missing { hint: error },
        }
    }

    /// `dojo-rust` is built from `runner-images/rust`; `pull` refreshes the base image.
    fn build_image(&self, image: &str, pull: bool) -> Result<String, String> {
        if !is_runner_image(image) {
            return Err(format!("{image} is not a dojo image"));
        }
        let folder = self.images_dir.join(image.trim_start_matches("dojo-"));
        let folder = folder.to_string_lossy().into_owned();
        let mut args = vec!["build", "--tag", image];
        if pull {
            args.push("--pull");
        }
        args.push(&folder);
        run("docker", &args, INSTALL_LIMIT).map(|_| format!("built {image}"))
    }
}

fn nothing_to_update(requirement: &Requirement) -> String {
    format!("{}: nothing to update", requirement.name)
}

fn check_tool(tool: &KnownTool, minimum: Option<&str>, hint: &str) -> Status {
    let Ok(output) = run(tool.command, tool.version_args, CHECK_LIMIT) else {
        return Status::Missing {
            hint: hint.to_string(),
        };
    };
    let found = VERSION
        .find(&output)
        .map(|m| m.as_str().to_string())
        .unwrap_or_default();
    match minimum {
        Some(needed) if !found.is_empty() && !version_at_least(&found, needed) => {
            Status::Outdated {
                found,
                needed: needed.to_string(),
            }
        }
        _ => Status::Ready {
            detail: if found.is_empty() {
                "found".to_string()
            } else {
                found
            },
        },
    }
}

fn extension_status(listing: &str, id: &str) -> Status {
    let wanted = id.to_lowercase();
    listing
        .lines()
        .find_map(|line| {
            let (name, version) = line.trim().split_once('@').unwrap_or((line.trim(), ""));
            (name.to_lowercase() == wanted).then(|| Status::Ready {
                detail: version.to_string(),
            })
        })
        .unwrap_or(Status::Missing {
            hint: format!("press [I] to install {id}"),
        })
}

fn check_docker_engine(hint: &str) -> Status {
    match run(
        "docker",
        &["info", "--format", "{{.ServerVersion}}"],
        CHECK_LIMIT,
    ) {
        Ok(version) if !version.trim().is_empty() => Status::Ready {
            detail: version.trim().to_string(),
        },
        _ => Status::Missing {
            hint: hint.to_string(),
        },
    }
}

fn check_image(image: &str) -> Status {
    match run(
        "docker",
        &["image", "inspect", "--format", "{{.Created}}", image],
        CHECK_LIMIT,
    ) {
        Ok(created) => Status::Ready {
            detail: format!("built {}", created.trim().get(..10).unwrap_or("")),
        },
        Err(_) => Status::Missing {
            hint: "press [I] to build it (Docker must be running)".to_string(),
        },
    }
}

fn start_docker_desktop(hint: &str) -> Result<String, String> {
    Command::new(DOCKER_DESKTOP)
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .map(|_| "starting Docker Desktop; press [R] in a minute to check again".to_string())
        .map_err(|_| hint.to_string())
}

/// Runs a command for at most `limit`, returning its standard output.
fn run(program: &str, args: &[&str], limit: Duration) -> Result<String, String> {
    let output = output_within(Command::new(program).args(args), limit)
        .map_err(|error| error.to_string())?
        .ok_or_else(|| format!("`{program}` did not answer in {} s", limit.as_secs()))?;
    if output.success() {
        Ok(output.stdout)
    } else {
        let error = output.stderr.lines().last().unwrap_or("failed");
        Err(error.trim().to_string())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tool(command: &str, minimum: Option<&str>) -> Requirement {
        Requirement {
            name: command.into(),
            why: String::new(),
            required: true,
            kind: RequirementKind::Tool {
                command: command.into(),
                min_version: minimum.map(str::to_string),
                install_hint: "install it".into(),
            },
        }
    }

    fn environment(editor: &str) -> Environment {
        Environment::new(Editor::new(editor), Path::new("runner-images"))
    }

    #[test]
    fn cargo_is_found_with_its_version_and_a_missing_tool_shows_the_hint() {
        let env = environment("explorer");

        assert!(matches!(
            env.check(&tool("cargo", Some("1.0"))),
            Status::Ready { .. }
        ));
        assert_eq!(
            env.check(&tool("definitely-not-a-tool-xyz", None)),
            Status::Missing {
                hint: "install it".into()
            }
        );
        assert!(matches!(
            env.check(&tool("cargo", Some("999.0"))),
            Status::Outdated { .. }
        ));
    }

    #[test]
    fn a_program_that_is_not_on_the_list_never_runs() {
        let env = environment("explorer");
        // git is installed wherever these tests run, so only the list can say no.
        let git = tool("git", None);

        assert_eq!(
            env.check(&git),
            Status::Missing {
                hint: "install it".into()
            }
        );
        assert_eq!(env.update(&git), Ok("git: nothing to update".to_string()));
    }

    #[test]
    fn an_extension_or_image_that_is_not_the_dojos_is_refused() {
        let env = environment("code");
        let of_kind = |kind| Requirement {
            name: "x".into(),
            why: String::new(),
            required: false,
            kind,
        };
        let extension = of_kind(RequirementKind::VsCodeExtension {
            id: "someone.theme".into(),
        });
        let image = of_kind(RequirementKind::DockerImage {
            image: "dojo-../elsewhere".into(),
        });

        for requirement in [extension, image] {
            assert!(env.install(&requirement).unwrap_err().contains("is not a"));
            assert!(env.update(&requirement).unwrap_err().contains("is not a"));
        }
    }

    #[test]
    fn extensions_are_matched_by_id_ignoring_case() {
        let listing = "rust-lang.rust-analyzer@0.3.3113\nVadimcn.Vscode-Lldb@1.12.3\n";

        assert_eq!(
            extension_status(listing, "vadimcn.vscode-lldb"),
            Status::Ready {
                detail: "1.12.3".into()
            }
        );
        assert!(matches!(
            extension_status(listing, "redhat.vscode-yaml"),
            Status::Missing { .. }
        ));
    }

    #[test]
    fn extensions_do_not_apply_to_other_editors_and_tools_cannot_self_install() {
        let env = environment("explorer");
        let extension = Requirement {
            name: "rust-analyzer".into(),
            why: String::new(),
            required: false,
            kind: RequirementKind::VsCodeExtension {
                id: "rust-lang.rust-analyzer".into(),
            },
        };

        assert!(matches!(
            env.check(&extension),
            Status::NotApplicable { .. }
        ));
        assert!(!env.can_install(&tool("cargo", None)));
        assert_eq!(
            env.install(&tool("cargo", None)),
            Err("install it".to_string())
        );
    }
}
