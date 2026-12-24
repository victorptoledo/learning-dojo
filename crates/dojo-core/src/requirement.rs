//! What a learner's machine needs before starting a node: tools, editor
//! extensions, a running Docker engine, runner images.

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum RequirementKind {
    /// One of the `KNOWN_TOOLS`. Content only names it: what runs on the learner's
    /// machine comes from that list.
    Tool {
        command: String,
        min_version: Option<String>,
        /// Shown when the tool is missing: tools are installed by the learner.
        install_hint: String,
    },
    /// A VS Code extension, installed and updated through the `code` command.
    VsCodeExtension { id: String },
    /// The Docker engine must be running.
    DockerEngine { install_hint: String },
    /// A runner image built from `runner-images/<name>`.
    DockerImage { image: String },
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Requirement {
    /// Human name, e.g. "rust-analyzer".
    pub name: String,
    /// Why this step needs it, in one sentence.
    pub why: String,
    /// Required items block the node until satisfied; optional ones only advise.
    pub required: bool,
    pub kind: RequirementKind,
}

/// A command-line tool the dojo may run on the learner's machine, outside Docker.
#[derive(Debug, PartialEq, Eq)]
pub struct KnownTool {
    pub command: &'static str,
    /// Arguments that print the version.
    pub version_args: &'static [&'static str],
    /// Program and arguments that update the tool.
    pub update: Option<&'static [&'static str]>,
}

const fn known(command: &'static str) -> KnownTool {
    KnownTool {
        command,
        version_args: &["--version"],
        update: None,
    }
}

/// Every program content may ask for (D094). It is code, not content, on purpose: opening
/// a node runs these on the learner's machine, so a content file must not add one.
pub const KNOWN_TOOLS: [KnownTool; 6] = [
    KnownTool {
        update: Some(&["rustup", "update", "stable"]),
        ..known("cargo")
    },
    known("cmake"),
    KnownTool {
        version_args: &["version"],
        ..known("go")
    },
    known("java"),
    known("node"),
    known("uv"),
];

/// Every VS Code extension the dojo may install (D094): an extension runs code on the
/// learner's machine too.
pub const KNOWN_EXTENSIONS: [&str; 10] = [
    "golang.go",
    "ms-python.python",
    "ms-vscode.cmake-tools",
    "ms-vscode.cpptools",
    "rust-lang.rust-analyzer",
    "tamasfe.even-better-toml",
    "typescriptteam.native-preview",
    "vadimcn.vscode-lldb",
    "vmware.vscode-boot-dev-pack",
    "vscjava.vscode-java-pack",
];

pub fn known_tool(command: &str) -> Option<&'static KnownTool> {
    KNOWN_TOOLS.iter().find(|tool| tool.command == command)
}

pub fn is_known_extension(id: &str) -> bool {
    KNOWN_EXTENSIONS.contains(&id)
}

/// Whether `image` has the name of an image built from `runner-images/<name>`.
pub fn is_runner_image(image: &str) -> bool {
    image.strip_prefix("dojo-").is_some_and(|name| {
        !name.is_empty()
            && name
                .bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
    })
}

impl Requirement {
    /// Stable identity used to merge track-wide and node requirements.
    pub fn key(&self) -> String {
        match &self.kind {
            RequirementKind::Tool { command, .. } => format!("tool:{command}"),
            RequirementKind::VsCodeExtension { id } => format!("vscode:{id}"),
            RequirementKind::DockerEngine { .. } => "docker-engine".to_string(),
            RequirementKind::DockerImage { image } => format!("image:{image}"),
        }
    }
}

/// Track-wide requirements followed by the node's own; a node entry with the same
/// key replaces the track's (e.g. to make an optional tool required for one kata).
pub fn merge<'a>(track: &'a [Requirement], node: &'a [Requirement]) -> Vec<&'a Requirement> {
    let node_keys: Vec<String> = node.iter().map(Requirement::key).collect();
    track
        .iter()
        .filter(|requirement| !node_keys.contains(&requirement.key()))
        .chain(node.iter())
        .collect()
}

/// Compares dotted versions numerically: `1.100.0` is newer than `1.85.0`.
pub fn version_at_least(found: &str, minimum: &str) -> bool {
    let parts = |text: &str| -> Vec<u64> {
        text.split('.')
            .map(|part| part.parse().unwrap_or(0))
            .collect()
    };
    let (found, minimum) = (parts(found), parts(minimum));
    let length = found.len().max(minimum.len());
    let at = |list: &[u64], i: usize| list.get(i).copied().unwrap_or(0);
    for i in 0..length {
        match at(&found, i).cmp(&at(&minimum, i)) {
            std::cmp::Ordering::Greater => return true,
            std::cmp::Ordering::Less => return false,
            std::cmp::Ordering::Equal => {}
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;

    fn extension(id: &str, required: bool) -> Requirement {
        Requirement {
            name: id.into(),
            why: String::new(),
            required,
            kind: RequirementKind::VsCodeExtension { id: id.into() },
        }
    }

    #[test]
    fn node_requirements_add_to_and_override_the_track() {
        let track = [
            extension("rust-analyzer", false),
            extension("errorlens", false),
        ];
        let node = [
            extension("rust-analyzer", true),
            extension("codelldb", false),
        ];

        let merged: Vec<(String, bool)> = merge(&track, &node)
            .into_iter()
            .map(|r| (r.name.clone(), r.required))
            .collect();

        assert_eq!(
            merged,
            vec![
                ("errorlens".to_string(), false),
                ("rust-analyzer".to_string(), true),
                ("codelldb".to_string(), false),
            ]
        );
    }

    #[test]
    fn only_listed_programs_and_dojo_images_are_known() {
        assert_eq!(known_tool("go").unwrap().version_args, ["version"]);
        for command in ["", "git", "powershell", "Cargo", "cargo.exe", "./cargo"] {
            assert!(known_tool(command).is_none(), "{command}");
        }
        assert!(is_known_extension("golang.go"));
        assert!(!is_known_extension("someone.golang"));
        assert!(is_runner_image("dojo-rust"));
        for image in [
            "dojo-",
            "rust",
            "dojo-rust:latest",
            "x/dojo-rust",
            "dojo-../x",
        ] {
            assert!(!is_runner_image(image), "{image}");
        }
    }

    #[test]
    fn versions_compare_numerically() {
        assert!(version_at_least("1.100.0", "1.85.0"));
        assert!(version_at_least("1.85", "1.85.0"));
        assert!(!version_at_least("1.84.1", "1.85.0"));
        assert!(version_at_least("2.0", "1.99.99"));
    }
}
