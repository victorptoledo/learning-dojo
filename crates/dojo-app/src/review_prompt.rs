//! Review prompts for an AI of the learner's choice. The dojo does not call any AI: it writes
//! a prompt the learner pastes into a chat, with the written answer (lessons) or a list of
//! files to attach (katas and sidequests). The review is feedback only and never changes progress.

use crate::interview_sim::Rating;
use dojo_core::{Exercise, KataLanguage, Node, Phase, Sidequest, Track};
use std::path::{Path, PathBuf};

/// The marker in ANSWER.md; everything after it is the learner's answer.
pub const ANSWER_MARKER: &str = "<!-- Write your answer below this line. -->";

/// The ANSWER.md a lesson exercise starts with. The criteria are left out on purpose: the
/// dojo shows them after the answer is written, to check it rather than to dictate it.
pub fn answer_template(node: &Node, exercise: &Exercise) -> String {
    format!(
        "# {}\n\n{}\n\nAnswer in your own words, without rereading the lesson first. Save the file, then press [A] in the dojo to compare your answer with what a good answer covers.\n\n{ANSWER_MARKER}\n\n",
        node.title,
        exercise.task.trim(),
    )
}

/// The learner's answer in an ANSWER.md, or `None` when nothing was written yet.
pub fn answer_from(file_text: &str) -> Option<String> {
    let answer = match file_text.split_once(ANSWER_MARKER) {
        Some((_, after)) => after,
        None => file_text,
    }
    .trim();
    (!answer.is_empty()).then(|| answer.to_string())
}

pub fn lesson_prompt(
    track: &Track,
    phase: &Phase,
    node: &Node,
    exercise: &Exercise,
    answer: &str,
    ratings: &[Rating],
) -> String {
    format!(
        r#"You are a senior {domain} mentor reviewing a learner's written answer in the Learning Dojo, a self-study course.
Grade the answer only against the criteria below. Be specific and kind. Do not write a model answer before giving your feedback.

## Context
- Track: {track} · Phase {phase_id} ({phase_title}: {phase_goal})
- Lesson: {lesson}
- Objectives:
{objectives}

## Exercise
{task}

## Criteria
{criteria}
{self_check}
## The learner's answer
{answer}

## How to reply
1. For each criterion: ✅ met, 🟡 partly or ❌ missing, with one sentence that quotes or points to the answer. Where the learner rated themself, say if the rating was too generous or too harsh.
2. Mistakes or misconceptions, if any, and why they are wrong.
3. The single improvement that matters most.
4. A score from 0 to 10, and whether the answer is ready (7 or more).
Reply in the language the answer is written in, in under 300 words.
"#,
        domain = track.name,
        track = track.name,
        phase_id = phase.id.to_uppercase(),
        phase_title = phase.title,
        phase_goal = phase.goal,
        lesson = node.title,
        objectives = objectives(node),
        task = exercise.task.trim(),
        criteria = numbered_list(&exercise.criteria),
        self_check = self_check(&exercise.criteria, ratings),
        answer = answer.trim(),
    )
}

/// How the learner rated their answer against each criterion, when they did.
fn self_check(criteria: &[String], ratings: &[Rating]) -> String {
    if ratings.is_empty() {
        return String::new();
    }
    let mut text = String::from("\n## The learner's self-check\n");
    for (number, (criterion, rating)) in criteria.iter().zip(ratings).enumerate() {
        let verdict = match rating {
            Rating::Covered => "covered",
            Rating::Partly => "partly covered",
            Rating::Missed => "missed",
        };
        text.push_str(&format!("{}. {criterion}: {verdict}\n", number + 1));
    }
    text
}

/// What the learner writes in a Docker kata, in the order a reviewer reads it.
const DOCKER_FILES: [&str; 5] = [
    "Dockerfile",
    ".dockerignore",
    "compose.yaml",
    "compose.yml",
    "docker-compose.yml",
];

/// An AWS kata mixes templates, policies, Guard rules and Python modules.
const AWS_EXTENSIONS: [&str; 5] = ["yaml", "yml", "json", "guard", "py"];

/// The learner's source files in a kata folder, relative to it: the files to attach.
pub fn kata_files(kata_dir: &Path, language: KataLanguage) -> Vec<PathBuf> {
    let (root, extension) = match language {
        KataLanguage::Rust => (kata_dir.join("src"), "rs"),
        KataLanguage::Java => (kata_dir.join("src").join("main"), "java"),
        KataLanguage::Bash => (kata_dir.to_path_buf(), "sh"),
        KataLanguage::Docker => {
            return DOCKER_FILES
                .iter()
                .map(PathBuf::from)
                .filter(|file| kata_dir.join(file).is_file())
                .collect();
        }
        KataLanguage::DevOps => return devops_files(kata_dir),
        KataLanguage::Sql => (kata_dir.to_path_buf(), "sql"),
        KataLanguage::Python => (kata_dir.to_path_buf(), "py"),
        KataLanguage::Kubernetes => (kata_dir.to_path_buf(), "yaml"),
        KataLanguage::Go => (kata_dir.to_path_buf(), "go"),
        KataLanguage::TypeScript => (kata_dir.to_path_buf(), "ts"),
        KataLanguage::Cpp => return cpp_sources(kata_dir),
        KataLanguage::Aws => (kata_dir.to_path_buf(), ""),
        KataLanguage::Web => {
            let mut found = Vec::new();
            for extension in ["html", "css", "js"] {
                collect(kata_dir, extension, &mut found);
            }
            return learner_files(kata_dir, found);
        }
        KataLanguage::React => (kata_dir.to_path_buf(), "tsx"),
        KataLanguage::CSharp => (kata_dir.to_path_buf(), "cs"),
    };
    let mut found = Vec::new();
    if language == KataLanguage::Aws {
        for extension in AWS_EXTENSIONS {
            collect(&root, extension, &mut found);
        }
    } else {
        collect(&root, extension, &mut found);
    }
    if language == KataLanguage::React {
        // Hooks and helpers live in .ts files next to the components.
        collect(&root, "ts", &mut found);
    }
    learner_files(kata_dir, found)
}

/// `found` relative to the kata folder, without tests, fixtures and tool folders, sorted.
fn learner_files(kata_dir: &Path, found: Vec<PathBuf>) -> Vec<PathBuf> {
    let mut files: Vec<PathBuf> = found
        .into_iter()
        .filter_map(|path| path.strip_prefix(kata_dir).ok().map(Path::to_path_buf))
        .filter(|path| !path.starts_with("tests") && !path.starts_with("fixture"))
        .filter(|path| !in_tool_folder(path))
        .filter(|path| !path.to_string_lossy().ends_with("_test.go"))
        .collect();
    files.sort();
    files
}

/// The `.cpp`, `.hpp` and `.h` files at the top of a C++ kata: its tests live in `tests/`
/// and a local CMake build in `build/`.
fn cpp_sources(kata_dir: &Path) -> Vec<PathBuf> {
    let Ok(entries) = std::fs::read_dir(kata_dir) else {
        return Vec::new();
    };
    let mut files: Vec<PathBuf> = entries
        .flatten()
        .map(|entry| entry.path())
        .filter(|path| path.is_file() && is_cpp_source(path))
        .filter_map(|path| path.file_name().map(PathBuf::from))
        .collect();
    files.sort();
    files
}

/// What the learner writes in a DevOps kata: workflows under `.github/workflows`, and the
/// Terraform, YAML (rules, configuration) and shell files elsewhere, tests left out.
fn devops_files(kata_dir: &Path) -> Vec<PathBuf> {
    let mut found = Vec::new();
    for extension in ["tf", "tfvars", "yml", "yaml", "sh"] {
        collect(kata_dir, extension, &mut found);
    }
    let mut files: Vec<PathBuf> = found
        .into_iter()
        .filter_map(|path| path.strip_prefix(kata_dir).ok().map(Path::to_path_buf))
        .filter(|path| !path.starts_with("tests"))
        .filter(|path| path.starts_with(".github/workflows") || !in_tool_folder(path))
        .collect();
    files.sort();
    files
}

/// A C++ header or source file.
pub fn is_cpp_source(path: &Path) -> bool {
    path.extension()
        .is_some_and(|ext| ext == "cpp" || ext == "hpp" || ext == "h")
}

/// Virtual environments, caches and packages (`.venv`, `__pycache__`, `node_modules`) are
/// not the learner's code.
fn in_tool_folder(path: &Path) -> bool {
    path.components().any(|part| {
        let part = part.as_os_str().to_string_lossy();
        part.starts_with('.')
            || part == "__pycache__"
            || part == "node_modules"
            || part == "bin"
            || part == "obj"
    })
}

fn collect(dir: &Path, extension: &str, found: &mut Vec<PathBuf>) {
    let Ok(entries) = std::fs::read_dir(dir) else {
        return;
    };
    for path in entries.flatten().map(|entry| entry.path()) {
        if path.is_dir() {
            collect(&path, extension, found);
        } else if path.extension().is_some_and(|ext| ext == extension) {
            found.push(path);
        }
    }
}

pub struct KataContext<'a> {
    pub track: &'a Track,
    pub phase: &'a Phase,
    pub node: &'a Node,
    pub statement: &'a str,
    pub language: KataLanguage,
    pub kata_dir: &'a Path,
    pub files: &'a [PathBuf],
    /// "9/9 tests passed", or what the last check said.
    pub last_check: Option<String>,
}

pub fn kata_prompt(kata: &KataContext) -> String {
    let language = language_name(kata.language);
    let files = kata
        .files
        .iter()
        .map(|file| format!("- `{}`", file.display().to_string().replace('\\', "/")))
        .collect::<Vec<_>>()
        .join("\n");
    format!(
        r#"You are a senior {language} engineer reviewing a learner's solution to a kata in the Learning Dojo, a self-study course.
Automated tests already check the behaviour. Review the quality of the code, as in a careful code review.

## Context
- Track: {track} · Phase {phase_id} ({phase_title}: {phase_goal})
- Kata: {kata}
- Objectives:
{objectives}
- Last automated check: {last_check}

## The challenge
{statement}

## The code
I am attaching these files from the kata folder (`{dir}`):
{files}
If the files are not attached, ask me for them before reviewing.

## Review criteria
1. Correctness beyond the tests: edge cases, error handling, input validation, concurrency where it applies.
2. Readability: names, function size, clear control flow, comments only where they add something.
3. Idiomatic {language} for this phase. Do not demand features or patterns from later phases.
4. Design: responsibilities, duplication, simplicity; nothing speculative.
5. The kata's objectives above: is each one met?

## How to reply
- Start with what is done well (two or three points).
- Then the issues, each with `file:line`, the quoted code, why it matters, and its weight: must fix, should fix or nice to have.
- Never paste a full solution; a short snippet to illustrate one point is fine.
- End with the three changes that matter most and a score from 0 to 10.
Reply in the language I write to you in, in under 500 words.
"#,
        track = kata.track.name,
        phase_id = kata.phase.id.to_uppercase(),
        phase_title = kata.phase.title,
        phase_goal = kata.phase.goal,
        kata = kata.node.title,
        objectives = objectives(kata.node),
        last_check = kata.last_check.as_deref().unwrap_or("not run yet"),
        statement = kata.statement.trim(),
        dir = kata.kata_dir.display(),
    )
}

pub struct SidequestContext<'a> {
    pub quest: &'a Sidequest,
    /// The name of the sidequest's own track.
    pub track: &'a str,
    /// 0-based: the open stage, or the last one once every stage passed.
    pub stage: usize,
    pub done: bool,
    pub kata_dir: &'a Path,
    pub files: &'a [PathBuf],
    pub last_check: Option<String>,
}

/// The languages a sidequest is written in, in stage order, each once.
pub fn sidequest_languages(quest: &Sidequest) -> Vec<KataLanguage> {
    let mut languages = Vec::new();
    for stage in &quest.stages {
        let language = stage.kata.language();
        if !languages.contains(&language) {
            languages.push(language);
        }
    }
    languages
}

/// The learner's files of a sidequest: those of every language its stages use.
pub fn sidequest_files(quest: &Sidequest, dir: &Path) -> Vec<PathBuf> {
    let mut files = Vec::new();
    for language in sidequest_languages(quest) {
        for file in kata_files(dir, language) {
            if !files.contains(&file) {
                files.push(file);
            }
        }
    }
    files.sort();
    files
}

/// The design review of a sidequest (D028): the brief, the stages reached and the files.
pub fn sidequest_prompt(context: &SidequestContext) -> String {
    let quest = context.quest;
    let languages = sidequest_languages(quest)
        .into_iter()
        .map(language_name)
        .collect::<Vec<_>>()
        .join(", ");
    let stages = quest
        .stages
        .iter()
        .enumerate()
        .take(context.stage + 1)
        .map(|(index, stage)| {
            let mark = if context.done || index < context.stage {
                "passed"
            } else {
                "open"
            };
            format!("  {}. {} ({mark})", index + 1, stage.title)
        })
        .collect::<Vec<_>>()
        .join("\n");
    let stage_statement = quest
        .stages
        .get(context.stage)
        .map(|stage| stage.kata.statement.trim())
        .unwrap_or_default();
    let files = context
        .files
        .iter()
        .map(|file| format!("- `{}`", file.display().to_string().replace('\\', "/")))
        .collect::<Vec<_>>()
        .join("\n");
    format!(
        r#"You are a senior engineer ({languages}) reviewing a learner's project in the Learning Dojo, a self-study course.
It is a sidequest: an optional project built in stages, each graded by contract tests that check visible behaviour only. The tests already check what it does; review how it is built.

## Context
- Track: {track} · Sidequest N{level}: {title}
- {summary}
- Stages reached, of {total}:
{stages}
- Last automated check: {last_check}

## The brief
{brief}

## The {stage_label} stage
{stage_statement}

## The code
I am attaching these files from the project folder (`{dir}`):
{files}
If the files are not attached, ask me for them before reviewing.

## Review criteria
1. Design: how responsibilities are split, how easy the next stage or a new requirement would be, duplication, nothing speculative.
2. Correctness beyond the tests: edge cases, failures, concurrency and resources where they apply.
3. Readability and idiomatic code for the languages above.
4. The question the brief asks at its end ("When you are done..."), if it has one: answer it about this code.

## How to reply
- Start with what is done well (two or three points).
- Then the issues, each with `file:line`, the quoted code, why it matters, and its weight: must fix, should fix or nice to have.
- Never paste a full solution; a short snippet to illustrate one point is fine.
- End with the three changes that matter most and a score from 0 to 10.
Reply in the language I write to you in, in under 600 words.
"#,
        track = context.track,
        level = quest.level,
        total = quest.stages.len(),
        title = quest.title,
        summary = quest.summary.trim(),
        last_check = context.last_check.as_deref().unwrap_or("not run yet"),
        brief = quest.statement.trim(),
        stage_label = if context.done { "last" } else { "open" },
        dir = context.kata_dir.display(),
    )
}

fn language_name(language: KataLanguage) -> &'static str {
    match language {
        KataLanguage::Rust => "Rust",
        KataLanguage::Java => "Java",
        KataLanguage::Bash => "Bash and Linux",
        KataLanguage::Docker => "Dockerfile and Docker Compose",
        KataLanguage::Sql => "SQL (PostgreSQL 19)",
        KataLanguage::Python => "Python",
        KataLanguage::Kubernetes => "Kubernetes manifests, Kustomize and Helm",
        KataLanguage::DevOps => "GitHub Actions, Terraform and Prometheus rules",
        KataLanguage::Go => "Go",
        KataLanguage::TypeScript => "TypeScript",
        KataLanguage::Cpp => "modern C++ (C++23)",
        KataLanguage::Aws => "AWS (CloudFormation, IAM policies, cfn-guard rules and boto3)",
        KataLanguage::Web => "HTML, CSS and JavaScript in the browser",
        KataLanguage::React => "React with TypeScript",
        KataLanguage::CSharp => "C# (.NET 10)",
    }
}

fn objectives(node: &Node) -> String {
    node.objectives
        .iter()
        .map(|objective| format!("  - {}", objective.text))
        .collect::<Vec<_>>()
        .join("\n")
}

fn numbered_list(items: &[String]) -> String {
    items
        .iter()
        .enumerate()
        .map(|(index, item)| format!("{}. {item}", index + 1))
        .collect::<Vec<_>>()
        .join("\n")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_answer_is_what_follows_the_marker() {
        assert_eq!(
            answer_from("# Title\n\ntask\n\n<!-- Write your answer below this line. -->\n\n"),
            None
        );
        assert_eq!(
            answer_from(
                "# T\n<!-- Write your answer below this line. -->\n\nRecords are values.\n"
            )
            .as_deref(),
            Some("Records are values.")
        );
        assert_eq!(
            answer_from("No marker at all").as_deref(),
            Some("No marker at all")
        );
    }

    #[test]
    fn kata_files_lists_the_learner_sources_only() {
        let dir = tempfile::TempDir::new().unwrap();
        let main = dir.path().join("src/main/java/dojo");
        let test = dir.path().join("src/test/java/dojo");
        std::fs::create_dir_all(&main).unwrap();
        std::fs::create_dir_all(&test).unwrap();
        std::fs::write(main.join("Greeter.java"), "class Greeter {}").unwrap();
        std::fs::write(main.join("notes.txt"), "x").unwrap();
        std::fs::write(test.join("GreeterTest.java"), "class GreeterTest {}").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Java);
        assert_eq!(
            files,
            vec![PathBuf::from("src/main/java/dojo/Greeter.java")]
        );
    }

    #[test]
    fn kata_files_lists_bash_scripts_but_not_their_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        std::fs::create_dir_all(dir.path().join("tests")).unwrap();
        std::fs::write(dir.path().join("worker.sh"), "#!/usr/bin/env bash").unwrap();
        std::fs::write(dir.path().join("sample.log"), "x").unwrap();
        std::fs::write(dir.path().join("tests/helper.sh"), "x").unwrap();
        std::fs::write(dir.path().join("tests/visible.bats"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Bash);
        assert_eq!(files, vec![PathBuf::from("worker.sh")]);
    }

    #[test]
    fn kata_files_lists_the_dockerfile_and_compose_file() {
        let dir = tempfile::TempDir::new().unwrap();
        std::fs::create_dir_all(dir.path().join("tests")).unwrap();
        std::fs::write(dir.path().join("Dockerfile"), "FROM alpine").unwrap();
        std::fs::write(dir.path().join(".dockerignore"), ".git").unwrap();
        std::fs::write(dir.path().join("compose.yaml"), "services: {}").unwrap();
        std::fs::write(dir.path().join("main.go"), "package main").unwrap();
        std::fs::write(dir.path().join("tests/visible.bats"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Docker);
        assert_eq!(
            files,
            ["Dockerfile", ".dockerignore", "compose.yaml"].map(PathBuf::from)
        );
    }

    #[test]
    fn kata_files_lists_sql_queries_but_not_the_fixture_or_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        std::fs::create_dir_all(dir.path().join("tests")).unwrap();
        std::fs::create_dir_all(dir.path().join("fixture")).unwrap();
        std::fs::write(dir.path().join("top_customers.sql"), "SELECT 1").unwrap();
        std::fs::write(dir.path().join("fixture/01_shop.sql"), "CREATE TABLE t ()").unwrap();
        std::fs::write(dir.path().join("tests/visible.sql"), "SELECT 1").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Sql);
        assert_eq!(files, vec![PathBuf::from("top_customers.sql")]);
    }

    #[test]
    fn kata_files_lists_kubernetes_manifests_and_overlays_but_not_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in ["tests", "base", "overlays/prod"] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join("base/deployment.yaml"), "kind: Deployment").unwrap();
        std::fs::write(dir.path().join("overlays/prod/kustomization.yaml"), "x").unwrap();
        std::fs::write(dir.path().join("tests/render.txt"), "x").unwrap();
        std::fs::write(dir.path().join("tests/fixture.yaml"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Kubernetes);
        assert_eq!(
            files,
            ["base/deployment.yaml", "overlays/prod/kustomization.yaml"].map(PathBuf::from)
        );
    }

    #[test]
    fn kata_files_lists_devops_workflows_terraform_and_rules_but_not_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in [
            "tests",
            ".github/workflows",
            ".terraform/modules",
            "modules/naming",
        ] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join(".github/workflows/ci.yml"), "on: push").unwrap();
        std::fs::write(dir.path().join("main.tf"), "x").unwrap();
        std::fs::write(dir.path().join("modules/naming/main.tf"), "x").unwrap();
        std::fs::write(dir.path().join("alerts.rules.yml"), "x").unwrap();
        std::fs::write(dir.path().join(".terraform/modules/modules.json"), "x").unwrap();
        std::fs::write(dir.path().join(".terraform/modules/x.tf"), "x").unwrap();
        std::fs::write(dir.path().join("tests/main.tftest.hcl"), "x").unwrap();
        std::fs::write(dir.path().join("tests/alerts.test.yml"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::DevOps);
        assert_eq!(
            files,
            [
                ".github/workflows/ci.yml",
                "alerts.rules.yml",
                "main.tf",
                "modules/naming/main.tf"
            ]
            .map(PathBuf::from)
        );
    }

    #[test]
    fn kata_files_lists_python_modules_but_not_tests_or_the_virtual_environment() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in ["tests", ".venv/lib", "__pycache__"] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join("cart.py"), "x = 1").unwrap();
        std::fs::write(dir.path().join("pyproject.toml"), "x").unwrap();
        std::fs::write(dir.path().join("tests/test_visible.py"), "x").unwrap();
        std::fs::write(dir.path().join(".venv/lib/site.py"), "x").unwrap();
        std::fs::write(dir.path().join("__pycache__/cart.py"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Python);
        assert_eq!(files, vec![PathBuf::from("cart.py")]);
    }

    #[test]
    fn kata_files_lists_aws_templates_policies_rules_and_modules_but_not_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in ["tests", "policies", "__pycache__"] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join("template.yaml"), "Resources: {}").unwrap();
        std::fs::write(dir.path().join("policies/app.json"), "{}").unwrap();
        std::fs::write(dir.path().join("security.guard"), "rule x {}").unwrap();
        std::fs::write(dir.path().join("handler.py"), "x = 1").unwrap();
        std::fs::write(dir.path().join("README.md"), "x").unwrap();
        std::fs::write(dir.path().join("tests/test_visible.py"), "x").unwrap();
        std::fs::write(dir.path().join("__pycache__/handler.py"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Aws);
        assert_eq!(
            files,
            [
                "handler.py",
                "policies/app.json",
                "security.guard",
                "template.yaml"
            ]
            .map(PathBuf::from)
        );
    }

    #[test]
    fn kata_files_lists_go_sources_but_not_test_files() {
        let dir = tempfile::TempDir::new().unwrap();
        std::fs::write(dir.path().join("ledger.go"), "package ledger").unwrap();
        std::fs::write(dir.path().join("ledger_test.go"), "package ledger_test").unwrap();
        std::fs::write(dir.path().join("go.mod"), "module dojo/ledger").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Go);
        assert_eq!(files, vec![PathBuf::from("ledger.go")]);
    }

    #[test]
    fn kata_files_lists_typescript_modules_but_not_tests_or_node_modules() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in ["tests", "node_modules/zod"] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join("shapes.ts"), "export {}").unwrap();
        std::fs::write(dir.path().join("tsconfig.json"), "{}").unwrap();
        std::fs::write(dir.path().join("tests/visible.test.ts"), "x").unwrap();
        std::fs::write(dir.path().join("node_modules/zod/index.d.ts"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::TypeScript);
        assert_eq!(files, vec![PathBuf::from("shapes.ts")]);
    }

    #[test]
    fn kata_files_lists_cpp_sources_at_the_top_only() {
        let dir = tempfile::TempDir::new().unwrap();
        std::fs::write(dir.path().join("buffer.hpp"), "#pragma once").unwrap();
        std::fs::write(dir.path().join("buffer.cpp"), "#include \"buffer.hpp\"").unwrap();
        std::fs::write(dir.path().join("CMakeLists.txt"), "project(kata)").unwrap();
        std::fs::create_dir_all(dir.path().join("tests")).unwrap();
        std::fs::write(dir.path().join("tests/visible_test.cpp"), "TEST").unwrap();
        std::fs::create_dir_all(dir.path().join("build/_deps")).unwrap();
        std::fs::write(dir.path().join("build/_deps/gtest.cpp"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Cpp);
        assert_eq!(
            files,
            vec![PathBuf::from("buffer.cpp"), PathBuf::from("buffer.hpp")]
        );
    }

    #[test]
    fn kata_files_lists_pages_styles_and_scripts_but_not_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in ["tests", "node_modules/x", "js"] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join("index.html"), "<!doctype html>").unwrap();
        std::fs::write(dir.path().join("style.css"), "body {}").unwrap();
        std::fs::write(dir.path().join("js/app.js"), "export {}").unwrap();
        std::fs::write(dir.path().join("package.json"), "{}").unwrap();
        std::fs::write(dir.path().join("tests/visible.test.js"), "x").unwrap();
        std::fs::write(dir.path().join("node_modules/x/index.js"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::Web);
        assert_eq!(
            files,
            vec![
                PathBuf::from("index.html"),
                PathBuf::from("js").join("app.js"),
                PathBuf::from("style.css"),
            ]
        );
    }

    #[test]
    fn kata_files_lists_react_components_and_hooks_but_not_tests() {
        let dir = tempfile::TempDir::new().unwrap();
        for folder in ["tests", "node_modules/react"] {
            std::fs::create_dir_all(dir.path().join(folder)).unwrap();
        }
        std::fs::write(dir.path().join("Tabs.tsx"), "export {}").unwrap();
        std::fs::write(dir.path().join("useTabs.ts"), "export {}").unwrap();
        std::fs::write(dir.path().join("tests/visible.test.tsx"), "x").unwrap();
        std::fs::write(dir.path().join("node_modules/react/index.d.ts"), "x").unwrap();
        let files = kata_files(dir.path(), KataLanguage::React);
        assert_eq!(
            files,
            vec![PathBuf::from("Tabs.tsx"), PathBuf::from("useTabs.ts")]
        );
    }
}
