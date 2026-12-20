use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::path::PathBuf;

use crate::placement::PlacementConfig;
use crate::quiz::Quiz;
use crate::requirement::{Requirement, merge};

pub type TrackId = String;
pub type PhaseId = String;
pub type NodeId = String;

/// Source-language key of the bridge shown when the learner's language has none.
pub const GENERIC_BRIDGE: &str = "generic";

/// The languages a kata can come in: the bridge languages, in the order the dojo lists them.
pub const KATA_LANGUAGES: [&str; 5] = ["java", "python", "javascript", "csharp", "go"];

/// How a track is taught and how its katas are checked.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Archetype {
    Language,
    Platform,
    Concept,
    Role,
}

/// Editorial state of a piece of content. Only `Reviewed` content is meant for learners.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum ContentStatus {
    Draft,
    Reviewed,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum NodeKind {
    Lesson,
    Kata,
    Quiz,
    Checkpoint,
    Project,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Belt {
    pub name: String,
    pub required_xp: u32,
    pub title: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Objective {
    pub id: String,
    pub text: String,
    pub skills: Vec<String>,
}

/// Rosetta bridge: the node's concept explained from a given source language.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Bridge {
    pub from: String,
    pub concept: String,
    pub from_way: String,
    pub native_way: String,
    pub sensei_tip: String,
    pub body: String,
}

/// Docker image and limits used to check a kata.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct RunnerSpec {
    pub image: String,
    pub timeout_secs: u32,
}

/// A hands-on exercise: the learner edits a copy of `starter_dir`; `tests_dir`
/// holds the grading tests, copied into the check container only.
///
/// A kata may come in several languages (D079): each variant is a `Kata` of its own
/// with the same behaviour and structure tests, written for its language.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Kata {
    /// The bridge language of this variant (`java`, `python`, `javascript`, `csharp`,
    /// `go`); `None` for a kata written in one language only.
    pub variant: Option<String>,
    /// A naive solution that passes the behaviour tests and must be caught by the
    /// structure tests (checked by `verify-katas`).
    pub naive_dir: Option<PathBuf>,
    /// Markdown statement shown in the TUI.
    pub statement: String,
    pub starter_dir: PathBuf,
    pub tests_dir: PathBuf,
    pub reference_dir: PathBuf,
    pub runner: RunnerSpec,
    /// The hint ladder, opened one level at a time: a question that points the way,
    /// then the concept and where it applies, then a partial skeleton.
    pub hints: Vec<String>,
}

/// The language a kata is written in, known from its runner image.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum KataLanguage {
    Rust,
    Java,
    /// Bash scripts checked with bats and shellcheck in `dojo-linux`.
    Bash,
    /// A Dockerfile (and maybe a compose file) built on the host engine and checked
    /// by `dojo-docker` with hadolint and bats.
    Docker,
    /// SQL files checked against PostgreSQL 19 in `dojo-sql`.
    Sql,
    /// Python modules checked with pytest and ruff in `dojo-python`, or in `dojo-data`
    /// (the same checks with pyarrow and DuckDB installed).
    Python,
    /// Kubernetes manifests (plain, Kustomize or Helm) rendered and checked offline by
    /// `dojo-k8s` with kubeconform and bats.
    Kubernetes,
    /// A Go package checked with go test (race detector on), go vet and gofmt in `dojo-go`.
    Go,
    /// TypeScript modules type-checked by tsc and tested with node:test in `dojo-node`.
    TypeScript,
    /// C++23 sources compiled by GCC 16 and tested with GoogleTest under the sanitizers, plus
    /// compiler warnings, clang-tidy and clang-format, in `dojo-cpp`.
    Cpp,
    /// CloudFormation templates, IAM policies, Guard rules and boto3 code checked offline
    /// by `dojo-aws` with cfn-lint, cfn-guard, an IAM policy evaluator and moto.
    Aws,
    /// GitHub Actions workflows, Terraform modules and Prometheus rules checked offline by
    /// `dojo-devops` with actionlint, terraform, promtool and bats.
    DevOps,
    /// HTML, CSS and JavaScript pages loaded in headless Chromium and tested with node:test,
    /// axe-core and html-validate in `dojo-web`.
    Web,
    /// React components and hooks in TypeScript (.tsx), type-checked by tsc and tested with
    /// Testing Library and node:test in a jsdom document in `dojo-react`.
    React,
    /// A C# project built by the .NET SDK and tested with xUnit in `dojo-dotnet`.
    CSharp,
}

impl Kata {
    pub fn language(&self) -> KataLanguage {
        match self.runner.image.as_str() {
            "dojo-java" => KataLanguage::Java,
            "dojo-linux" => KataLanguage::Bash,
            "dojo-docker" => KataLanguage::Docker,
            "dojo-sql" => KataLanguage::Sql,
            "dojo-python" | "dojo-data" => KataLanguage::Python,
            "dojo-k8s" => KataLanguage::Kubernetes,
            "dojo-go" => KataLanguage::Go,
            "dojo-node" => KataLanguage::TypeScript,
            "dojo-cpp" => KataLanguage::Cpp,
            "dojo-aws" => KataLanguage::Aws,
            "dojo-devops" => KataLanguage::DevOps,
            "dojo-web" => KataLanguage::Web,
            "dojo-react" => KataLanguage::React,
            "dojo-dotnet" => KataLanguage::CSharp,
            _ => KataLanguage::Rust,
        }
    }
}

/// An open question answered in writing and reviewed by an AI the learner chooses.
/// It is feedback only: it never gates progress.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Exercise {
    /// What to write, in Markdown.
    pub task: String,
    /// What a good answer covers; the review prompt grades against these.
    pub criteria: Vec<String>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Node {
    pub id: NodeId,
    pub legacy_id: Option<String>,
    pub kind: NodeKind,
    pub status: ContentStatus,
    pub title: String,
    pub summary: String,
    pub objectives: Vec<Objective>,
    pub prerequisites: Vec<NodeId>,
    pub difficulty: u8,
    pub estimated_minutes: u32,
    pub xp: u32,
    pub lesson: Option<String>,
    /// The lesson document on disk, opened in the editor.
    pub lesson_file: Option<PathBuf>,
    /// Bridges keyed by source language (`java`, `python`, ..., `generic`).
    pub bridges: BTreeMap<String, Bridge>,
    /// The kata, or its primary variant when it comes in several languages.
    pub kata: Option<Kata>,
    /// Every language variant of the kata, the primary one first; empty for a kata
    /// written in one language only.
    pub kata_variants: Vec<Kata>,
    pub quiz: Option<Quiz>,
    /// An optional written exercise reviewed by an AI.
    pub exercise: Option<Exercise>,
    /// What this node needs on top of the track's requirements.
    pub requirements: Vec<Requirement>,
    /// Short practice katas on the same skills, opened on request (`F`). They give
    /// practice XP only and never count towards completion or unlocking.
    pub remedial: Vec<Remedial>,
}

/// A hand-written practice kata attached to a kata or checkpoint node.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Remedial {
    /// `<node id>.practice.<slug>`: unique in the catalogue, used for checks and events.
    pub id: String,
    pub slug: String,
    pub title: String,
    pub summary: String,
    pub skills: Vec<String>,
    pub kata: Kata,
}

/// Practice XP for passing a remedial kata the first time.
pub const REMEDIAL_XP: u32 = 25;

impl Node {
    /// Bridge for the learner's source language, falling back to the generic one.
    pub fn bridge_for(&self, source_language: &str) -> Option<&Bridge> {
        self.bridges
            .get(source_language)
            .or_else(|| self.bridges.get(GENERIC_BRIDGE))
    }

    /// The languages the kata comes in, the primary one first (empty for one language).
    pub fn kata_languages(&self) -> Vec<&str> {
        self.kata_variants
            .iter()
            .filter_map(|kata| kata.variant.as_deref())
            .collect()
    }

    /// The variant in `language`, if the kata comes in it.
    pub fn kata_variant(&self, language: &str) -> Option<&Kata> {
        self.kata_variants
            .iter()
            .find(|kata| kata.variant.as_deref() == Some(language))
    }

    /// The variant in the first of `preferences` the kata comes in, else the primary
    /// one (the only one for a kata written in one language).
    pub fn kata_for(&self, preferences: &[&str]) -> Option<&Kata> {
        preferences
            .iter()
            .find_map(|language| self.kata_variant(language))
            .or(self.kata.as_ref())
    }

    /// True for the kata's primary variant, whose folder keeps the plain node slug.
    pub fn is_primary_kata(&self, kata: &Kata) -> bool {
        self.kata
            .as_ref()
            .is_some_and(|primary| primary.variant == kata.variant)
    }

    /// True while the node lacks what a learner needs to complete it: a lesson
    /// needs its document and quiz, a kata its exercise, a checkpoint both a quiz
    /// and a kata. Standalone quiz and project nodes have no engine yet.
    pub fn under_construction(&self) -> bool {
        match self.kind {
            NodeKind::Lesson => self.lesson.is_none() || self.quiz.is_none(),
            NodeKind::Kata => self.kata.is_none(),
            // A checkpoint reviews the phase with a quiz and an integration kata.
            NodeKind::Checkpoint => self.quiz.is_none() || self.kata.is_none(),
            NodeKind::Quiz | NodeKind::Project => true,
        }
    }

    pub fn skills(&self) -> impl Iterator<Item = &str> {
        self.objectives
            .iter()
            .flat_map(|objective| objective.skills.iter().map(String::as_str))
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Phase {
    pub id: PhaseId,
    pub order: u8,
    pub title: String,
    pub goal: String,
    pub nodes: Vec<Node>,
}

/// The `order` of a version's phase (D091): it never sorts among the track's phases.
pub const VERSION_ORDER: u8 = u8::MAX;

impl Phase {
    /// True for the phase of a version folder (D091).
    pub fn is_version(&self) -> bool {
        self.order == VERSION_ORDER
    }

    /// `P1 Fundamentals` for a phase, `Java 21` for a version.
    pub fn label(&self) -> String {
        if self.is_version() {
            self.title.clone()
        } else {
            format!("{} {}", self.id.to_uppercase(), self.title)
        }
    }

    pub fn checkpoint(&self) -> Option<&Node> {
        self.nodes
            .iter()
            .find(|node| node.kind == NodeKind::Checkpoint)
    }
}

/// How a language names the releases a track has a version folder for (D091).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum VersionSupport {
    /// A long-term support release (Java, Node.js).
    Lts,
    /// A release still supported upstream, for languages without LTS (Python).
    Supported,
    /// A published edition of the language (Rust).
    Edition,
    /// An ISO standard (C++).
    Standard,
}

/// A version folder of a track (D091): content about one release of the language,
/// shown in the Versions section below the phases. The main track teaches the newest
/// release; a version covers what that release added and how to move on from it.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct TrackVersion {
    /// `java21`, `py312`, `cpp20`: the folder under `versions/` and the middle part of
    /// its node ids.
    pub id: String,
    /// `Java 21`.
    pub name: String,
    pub support: VersionSupport,
    /// `YYYY-MM`; versions are listed oldest first.
    pub released: String,
    /// `YYYY-MM`, when upstream has one date for the end of support.
    pub support_until: Option<String>,
    pub status: ContentStatus,
    /// The version's nodes, held as a phase so lessons, katas and workspace folders
    /// work as in any phase: its id is the version id, its title the name and its goal
    /// the summary. It is never one of `Track::phases`.
    pub phase: Phase,
}

impl TrackVersion {
    pub fn summary(&self) -> &str {
        &self.phase.goal
    }
}

#[derive(Debug, Clone, PartialEq)]
pub struct Track {
    pub id: TrackId,
    pub name: String,
    pub archetype: Archetype,
    pub category: String,
    pub icon: String,
    pub description: String,
    pub status: ContentStatus,
    pub belts: Vec<Belt>,
    pub phases: Vec<Phase>,
    /// What every node of the track needs.
    pub requirements: Vec<Requirement>,
    /// The placement test, when the track has one.
    pub placement: Option<PlacementConfig>,
    /// Technical interview questions, when the track has them.
    pub interview: Option<crate::InterviewBank>,
    /// Version folders (D091), oldest first; empty for most tracks.
    pub versions: Vec<TrackVersion>,
}

impl Track {
    /// The nodes of the phases: what completion, placement and belt exams count.
    pub fn nodes(&self) -> impl Iterator<Item = &Node> {
        self.phases.iter().flat_map(|phase| phase.nodes.iter())
    }

    /// The phases, then the phase of every version.
    pub fn all_phases(&self) -> impl Iterator<Item = &Phase> {
        self.phases
            .iter()
            .chain(self.versions.iter().map(|version| &version.phase))
    }

    /// Phase `index` of `all_phases`: the phases first, then the versions.
    pub fn phase_at(&self, index: usize) -> Option<&Phase> {
        match index.checked_sub(self.phases.len()) {
            None => self.phases.get(index),
            Some(version) => self.versions.get(version).map(|version| &version.phase),
        }
    }

    /// The nodes of the phases and of the versions.
    pub fn all_nodes(&self) -> impl Iterator<Item = &Node> {
        self.all_phases().flat_map(|phase| phase.nodes.iter())
    }

    /// A node of a phase or of a version.
    pub fn node(&self, node_id: &str) -> Option<&Node> {
        self.all_nodes().find(|node| node.id == node_id)
    }

    /// The phase or version phase that holds `node_id`.
    pub fn container_of(&self, node_id: &str) -> Option<&Phase> {
        self.all_phases()
            .find(|phase| phase.nodes.iter().any(|node| node.id == node_id))
    }

    /// The version that holds `node_id`; `None` for a node of a phase.
    pub fn version_of(&self, node_id: &str) -> Option<&TrackVersion> {
        self.versions
            .iter()
            .find(|version| version.phase.nodes.iter().any(|node| node.id == node_id))
    }

    pub fn phase_of(&self, node_id: &str) -> Option<&Phase> {
        self.phases
            .iter()
            .find(|phase| phase.nodes.iter().any(|node| node.id == node_id))
    }

    pub fn node_count(&self) -> usize {
        self.phases.iter().map(|phase| phase.nodes.len()).sum()
    }

    /// Everything `node` needs: the track's requirements plus the node's own.
    pub fn requirements_for<'a>(&'a self, node: &'a Node) -> Vec<&'a Requirement> {
        merge(&self.requirements, &node.requirements)
    }

    /// What `node` needs to work on its variant `kata`: the runner images of the other
    /// variants are left out, so a learner coding in Go never waits for `dojo-java`.
    pub fn requirements_for_kata<'a>(
        &'a self,
        node: &'a Node,
        kata: &Kata,
    ) -> Vec<&'a Requirement> {
        let other_images: Vec<&str> = node
            .kata_variants
            .iter()
            .map(|variant| variant.runner.image.as_str())
            .filter(|image| *image != kata.runner.image)
            .collect();
        self.requirements_for(node)
            .into_iter()
            .filter(|requirement| match &requirement.kind {
                crate::requirement::RequirementKind::DockerImage { image } => {
                    !other_images.contains(&image.as_str())
                }
                _ => true,
            })
            .collect()
    }

    pub fn total_xp(&self) -> u32 {
        self.nodes().map(|node| node.xp).sum()
    }
}

#[cfg(test)]
pub(crate) mod fixtures {
    use super::*;

    pub fn node(id: &str, prerequisites: &[&str], xp: u32) -> Node {
        Node {
            id: id.to_string(),
            legacy_id: None,
            kind: NodeKind::Kata,
            status: ContentStatus::Draft,
            title: id.to_string(),
            summary: String::new(),
            objectives: vec![],
            prerequisites: prerequisites.iter().map(|p| p.to_string()).collect(),
            difficulty: 1,
            estimated_minutes: 10,
            xp,
            lesson: None,
            lesson_file: None,
            bridges: BTreeMap::new(),
            kata: None,
            kata_variants: vec![],
            quiz: None,
            exercise: None,
            requirements: vec![],
            remedial: vec![],
        }
    }

    pub fn bridge(from: &str) -> Bridge {
        Bridge {
            from: from.to_string(),
            concept: format!("concept from {from}"),
            from_way: String::new(),
            native_way: String::new(),
            sensei_tip: String::new(),
            body: String::new(),
        }
    }

    pub fn track(phases: Vec<Vec<Node>>) -> Track {
        Track {
            id: "rust".to_string(),
            name: "Rust".to_string(),
            archetype: Archetype::Language,
            category: "Programming Languages".to_string(),
            icon: "🦀".to_string(),
            description: String::new(),
            status: ContentStatus::Draft,
            belts: vec![
                Belt {
                    name: "White Belt".into(),
                    required_xp: 0,
                    title: "Novice".into(),
                },
                Belt {
                    name: "Yellow Belt".into(),
                    required_xp: 300,
                    title: "Apprentice".into(),
                },
                Belt {
                    name: "Green Belt".into(),
                    required_xp: 800,
                    title: "Adept".into(),
                },
            ],
            phases: phases
                .into_iter()
                .enumerate()
                .map(|(order, nodes)| Phase {
                    id: format!("p{order}"),
                    order: order as u8,
                    title: format!("Phase {order}"),
                    goal: String::new(),
                    nodes,
                })
                .collect(),
            requirements: vec![],
            placement: None,
            interview: None,
            versions: vec![],
        }
    }

    pub fn version(id: &str, nodes: Vec<Node>) -> TrackVersion {
        TrackVersion {
            id: id.to_string(),
            name: id.to_string(),
            support: VersionSupport::Lts,
            released: "2023-09".to_string(),
            support_until: None,
            status: ContentStatus::Draft,
            phase: Phase {
                id: id.to_string(),
                order: VERSION_ORDER,
                title: id.to_string(),
                goal: String::new(),
                nodes,
            },
        }
    }
}

#[cfg(test)]
mod tests {
    use super::fixtures::{bridge, node, track};
    use super::*;

    #[test]
    fn kata_language_follows_the_runner_image() {
        let kata = |image: &str| Kata {
            runner: RunnerSpec {
                image: image.into(),
                timeout_secs: 60,
            },
            ..Kata::default()
        };

        assert_eq!(kata("dojo-docker").language(), KataLanguage::Docker);
        assert_eq!(kata("dojo-k8s").language(), KataLanguage::Kubernetes);
        assert_eq!(kata("dojo-aws").language(), KataLanguage::Aws);
        assert_eq!(kata("dojo-devops").language(), KataLanguage::DevOps);
        assert_eq!(kata("dojo-linux").language(), KataLanguage::Bash);
        assert_eq!(kata("dojo-rust").language(), KataLanguage::Rust);
        assert_eq!(kata("dojo-data").language(), KataLanguage::Python);
        assert_eq!(kata("dojo-web").language(), KataLanguage::Web);
    }

    fn variant(language: &str, image: &str) -> Kata {
        Kata {
            variant: Some(language.into()),
            runner: RunnerSpec {
                image: image.into(),
                timeout_secs: 60,
            },
            ..Kata::default()
        }
    }

    fn with_variants(languages: &[(&str, &str)]) -> Node {
        let mut node = node("design-patterns.p1.rules", &[], 200);
        node.kata_variants = languages
            .iter()
            .map(|(language, image)| variant(language, image))
            .collect();
        node.kata = node.kata_variants.first().cloned();
        node
    }

    #[test]
    fn csharp_katas_run_in_the_dotnet_image() {
        assert_eq!(
            variant("csharp", "dojo-dotnet").language(),
            KataLanguage::CSharp
        );
    }

    #[test]
    fn a_kata_with_variants_picks_the_first_preferred_language() {
        let rules = with_variants(&[
            ("java", "dojo-java"),
            ("python", "dojo-python"),
            ("go", "dojo-go"),
        ]);

        assert_eq!(rules.kata_languages(), vec!["java", "python", "go"]);
        let chosen = |preferences: &[&str]| {
            rules
                .kata_for(preferences)
                .and_then(|kata| kata.variant.clone())
        };
        assert_eq!(chosen(&["go", "python"]), Some("go".into()));
        assert_eq!(chosen(&["csharp", "python"]), Some("python".into()));
        // No preferred language has a variant: the primary one.
        assert_eq!(chosen(&["csharp"]), Some("java".into()));
        assert_eq!(chosen(&[]), Some("java".into()));
        assert_eq!(
            rules.kata_variant("python").unwrap().runner.image,
            "dojo-python"
        );
        assert!(rules.kata_variant("csharp").is_none());
    }

    #[test]
    fn a_kata_without_variants_ignores_the_preferences() {
        let mut single = node("rust.p1.loops", &[], 100);
        single.kata = Some(Kata::default());

        assert!(single.kata_languages().is_empty());
        assert_eq!(single.kata_for(&["python"]), single.kata.as_ref());
        assert!(single.is_primary_kata(single.kata.as_ref().unwrap()));
    }

    #[test]
    fn only_the_primary_variant_is_primary() {
        let rules = with_variants(&[("java", "dojo-java"), ("python", "dojo-python")]);

        assert!(rules.is_primary_kata(rules.kata_variant("java").unwrap()));
        assert!(!rules.is_primary_kata(rules.kata_variant("python").unwrap()));
    }

    #[test]
    fn a_variant_needs_only_its_own_runner_image() {
        let image = |name: &str| Requirement {
            name: name.into(),
            why: String::new(),
            required: true,
            kind: crate::requirement::RequirementKind::DockerImage { image: name.into() },
        };
        let mut rules = with_variants(&[("java", "dojo-java"), ("python", "dojo-python")]);
        rules.requirements = vec![image("dojo-java"), image("dojo-python"), image("dojo-sql")];
        let mut owner = track(vec![vec![rules]]);
        owner.requirements = vec![image("dojo-rust")];
        let rules = &owner.phases[0].nodes[0];

        let needed = |language: &str| -> Vec<String> {
            owner
                .requirements_for_kata(rules, rules.kata_variant(language).unwrap())
                .into_iter()
                .map(|requirement| requirement.name.clone())
                .collect()
        };
        assert_eq!(
            needed("python"),
            vec!["dojo-rust", "dojo-python", "dojo-sql"]
        );
        assert_eq!(needed("java"), vec!["dojo-rust", "dojo-java", "dojo-sql"]);
    }

    #[test]
    fn bridge_prefers_the_learner_language() {
        let mut loops = node("rust.p1.loops", &[], 100);
        loops.bridges.insert("java".into(), bridge("java"));
        loops
            .bridges
            .insert(GENERIC_BRIDGE.into(), bridge(GENERIC_BRIDGE));

        assert_eq!(loops.bridge_for("java").unwrap().from, "java");
    }

    #[test]
    fn bridge_falls_back_to_generic_then_to_none() {
        let mut loops = node("rust.p1.loops", &[], 100);
        assert!(loops.bridge_for("python").is_none());

        loops
            .bridges
            .insert(GENERIC_BRIDGE.into(), bridge(GENERIC_BRIDGE));
        assert_eq!(loops.bridge_for("python").unwrap().from, GENERIC_BRIDGE);
    }

    #[test]
    fn track_finds_nodes_and_their_phase_across_phases() {
        let rust = track(vec![
            vec![node("rust.p0.setup", &[], 100)],
            vec![node("rust.p1.loops", &["rust.p0.setup"], 150)],
        ]);

        assert_eq!(rust.node_count(), 2);
        assert_eq!(rust.total_xp(), 250);
        assert_eq!(rust.phase_of("rust.p1.loops").unwrap().id, "p1");
        assert!(rust.node("rust.p9.missing").is_none());
    }

    #[test]
    fn version_nodes_are_found_but_not_counted_as_phase_nodes() {
        let mut rust = track(vec![vec![node("rust.p0.setup", &[], 100)]]);
        rust.versions = vec![super::fixtures::version(
            "edition2021",
            vec![node("rust.edition2021.closures", &["rust.p0.setup"], 80)],
        )];

        assert_eq!(rust.node_count(), 1);
        assert_eq!(rust.total_xp(), 100);
        assert_eq!(rust.all_nodes().count(), 2);
        assert!(rust.node("rust.edition2021.closures").is_some());
        assert!(rust.phase_of("rust.edition2021.closures").is_none());
        assert_eq!(
            rust.container_of("rust.edition2021.closures").unwrap().id,
            "edition2021"
        );
        assert_eq!(
            rust.version_of("rust.edition2021.closures").unwrap().id,
            "edition2021"
        );
        assert!(rust.version_of("rust.p0.setup").is_none());
        assert_eq!(rust.phase_at(0).unwrap().id, "p0");
        assert_eq!(rust.phase_at(1).unwrap().id, "edition2021");
        assert!(rust.phase_at(2).is_none());
        assert_eq!(rust.phase_at(0).unwrap().label(), "P0 Phase 0");
        assert_eq!(rust.phase_at(1).unwrap().label(), "edition2021");
    }
}
