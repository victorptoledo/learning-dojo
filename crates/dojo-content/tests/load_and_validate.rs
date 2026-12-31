use dojo_content::{LoadedContent, Severity, load};
use std::fs;
use std::path::{Path, PathBuf};
use tempfile::TempDir;

/// Builds a throwaway `content/` tree that uses the real schemas of the repository.
struct Fixture {
    dir: TempDir,
}

impl Fixture {
    fn new() -> Self {
        let fixture = Self {
            dir: TempDir::new().unwrap(),
        };
        let schemas = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content/schemas");
        for entry in fs::read_dir(schemas).unwrap() {
            let path = entry.unwrap().path();
            fixture.write(
                &format!("schemas/{}", path.file_name().unwrap().to_string_lossy()),
                &fs::read_to_string(&path).unwrap(),
            );
        }
        fixture.write(
            "skills/demo.yaml",
            "namespace: demo\nskills:\n  - { id: demo.basics, title: Basics }\n  - { id: demo.more, title: More }\n",
        );
        fixture.write("tracks/demo/track.yaml", &track_yaml("draft"));
        fixture
    }

    fn root(&self) -> PathBuf {
        self.dir.path().to_path_buf()
    }

    fn write(&self, relative: &str, text: &str) {
        let path = self.dir.path().join(relative);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }

    fn node(&self, folder: &str, yaml: &str) {
        self.write(&format!("tracks/demo/{folder}/node.yaml"), yaml);
        self.write(&format!("tracks/demo/{folder}/lesson.md"), "# Lesson\n");
    }

    fn load(&self) -> LoadedContent {
        load(&self.root()).unwrap()
    }
}

fn track_yaml(status: &str) -> String {
    format!(
        r#"schema_version: 2
id: demo
name: Demo
archetype: language
category: Programming Languages
icon: "🧪"
description: A demo track.
status: {status}
belts:
  - {{ name: White Belt, required_xp: 0, title: Novice }}
  - {{ name: Yellow Belt, required_xp: 300, title: Apprentice }}
phases:
  - {{ id: p0, dir: p0-first-steps, title: First Steps, goal: Start }}
  - {{ id: p1, dir: p1-fundamentals, title: Fundamentals, goal: Basics }}
  - {{ id: p2, dir: p2-intermediate, title: Intermediate, goal: More }}
  - {{ id: p3, dir: p3-advanced, title: Advanced, goal: Hard }}
  - {{ id: p4, dir: p4-mastery, title: Mastery, goal: Production }}
"#
    )
}

fn node_yaml(id: &str, prerequisites: &[&str], skill: &str) -> String {
    format!(
        r#"id: {id}
kind: lesson
status: draft
title: Title of {id}
summary: Summary.
objectives:
  - {{ id: o1, text: Learn it, skills: [{skill}] }}
prerequisites: [{}]
difficulty: 1
estimated_minutes: 10
xp: 100
lesson: lesson.md
"#,
        prerequisites.join(", ")
    )
}

fn errors(content: &LoadedContent) -> Vec<String> {
    content
        .report
        .issues()
        .iter()
        .filter(|issue| issue.severity == Severity::Error)
        .map(ToString::to_string)
        .collect()
}

#[test]
fn valid_draft_track_loads_with_warnings_only() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &[], "demo.basics"),
    );
    fixture.node(
        "p1-fundamentals/01-loops",
        &node_yaml("demo.p1.loops", &["demo.p0.setup"], "demo.more"),
    );
    fixture.write(
        "tracks/demo/p1-fundamentals/01-loops/bridges/java.md",
        "---\nfrom: java\nstatus: draft\nconcept: Loops\nfrom_way: for (int i...)\nnative_way: for x in v\nsensei_tip: Prefer iterators.\n---\n\nMore text.\n",
    );
    fixture.write(
        "tracks/demo/p1-fundamentals/01-loops/node.yaml",
        &format!(
            "{}bridges: bridges\n",
            node_yaml("demo.p1.loops", &["demo.p0.setup"], "demo.more")
        ),
    );

    let content = fixture.load();

    assert!(errors(&content).is_empty(), "{:?}", errors(&content));
    assert!(
        content.report.count(Severity::Warning) > 0,
        "a 2-node draft must warn about completeness"
    );
    let track = content.catalog.track("demo").unwrap();
    assert_eq!(track.node_count(), 2);
    let loops = track.node("demo.p1.loops").unwrap();
    assert_eq!(loops.bridge_for("java").unwrap().body, "More text.");
    assert_eq!(loops.lesson.as_deref(), Some("# Lesson\n"));
}

#[test]
fn schema_violations_are_reported_and_the_node_skipped() {
    let fixture = Fixture::new();
    let invalid =
        node_yaml("demo.p0.setup", &[], "demo.basics").replace("difficulty: 1", "difficulty: 9");
    fixture.node("p0-first-steps/01-setup", &invalid);

    let content = fixture.load();

    assert!(
        errors(&content)
            .iter()
            .any(|e| e.contains("schema") && e.contains("difficulty")),
        "{:?}",
        errors(&content)
    );
    assert_eq!(content.catalog.track("demo").unwrap().node_count(), 0);
}

#[test]
fn node_id_must_match_track_phase_and_folder() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.install", &[], "demo.basics"),
    );

    assert!(
        errors(&fixture.load())
            .iter()
            .any(|e| e.contains("must be `demo.p0.setup`"))
    );
}

#[test]
fn badly_named_node_folder_is_rejected() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/setup",
        &node_yaml("demo.p0.setup", &[], "demo.basics"),
    );

    assert!(
        errors(&fixture.load())
            .iter()
            .any(|e| e.contains("NN-slug"))
    );
}

#[test]
fn missing_prerequisite_and_unknown_skill_are_errors() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &["demo.p0.ghost"], "demo.unknown"),
    );

    let found = errors(&fixture.load());

    assert!(
        found
            .iter()
            .any(|e| e.contains("`demo.p0.ghost` does not exist")),
        "{found:?}"
    );
    assert!(
        found
            .iter()
            .any(|e| e.contains("unknown skill `demo.unknown`")),
        "{found:?}"
    );
}

#[test]
fn prerequisite_in_a_later_phase_is_an_error() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &["demo.p1.loops"], "demo.basics"),
    );
    fixture.node(
        "p1-fundamentals/01-loops",
        &node_yaml("demo.p1.loops", &[], "demo.basics"),
    );

    assert!(
        errors(&fixture.load())
            .iter()
            .any(|e| e.contains("later phase"))
    );
}

#[test]
fn prerequisite_cycle_is_an_error() {
    let fixture = Fixture::new();
    fixture.node(
        "p1-fundamentals/01-a",
        &node_yaml("demo.p1.a", &["demo.p1.b"], "demo.basics"),
    );
    fixture.node(
        "p1-fundamentals/02-b",
        &node_yaml("demo.p1.b", &["demo.p1.a"], "demo.basics"),
    );

    assert!(errors(&fixture.load()).iter().any(|e| e.contains("cycle")));
}

#[test]
fn reviewed_track_turns_completeness_gaps_into_errors() {
    let fixture = Fixture::new();
    fixture.write("tracks/demo/track.yaml", &track_yaml("reviewed"));
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &[], "demo.basics"),
    );

    let found = errors(&fixture.load());

    assert!(
        found
            .iter()
            .any(|e| e.contains("must end with a checkpoint")),
        "{found:?}"
    );
    assert!(
        found.iter().any(|e| e.contains("phase `p1` has no nodes")),
        "{found:?}"
    );
    // D046: every phase from P1 on needs its checkpoint, the advanced ones included.
    for phase in ["p3", "p4"] {
        let expected = format!("phase `{phase}` must end with a checkpoint");
        assert!(found.iter().any(|e| e.contains(&expected)), "{found:?}");
    }
}

#[test]
fn bridge_file_name_must_match_its_language() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &format!(
            "{}bridges: bridges\n",
            node_yaml("demo.p0.setup", &[], "demo.basics")
        ),
    );
    fixture.write(
        "tracks/demo/p0-first-steps/01-setup/bridges/java.md",
        "---\nfrom: python\nstatus: draft\nconcept: C\nfrom_way: F\nnative_way: N\nsensei_tip: T\n---\n",
    );

    assert!(
        errors(&fixture.load())
            .iter()
            .any(|e| e.contains("must match the file name"))
    );
}

const QUIZ: &str = "pass_percent: 75
questions:
  - id: q1
    prompt: Pick b.
    options: [a, b]
    answer: 1
    explanation: It is b.
  - id: q2
    prompt: What does it print?
    code: |
      println!(\"{}\", 1 + 1);
    answers: [\"2\"]
    explanation: One plus one.
  - id: q3
    prompt: Type yes.
    answers: [yes, y]
    explanation: Yes.
";

fn lesson_with_quiz(fixture: &Fixture, quiz: &str) {
    fixture.node(
        "p0-first-steps/01-setup",
        &format!(
            "{}quiz: quiz.yaml\n",
            node_yaml("demo.p0.setup", &[], "demo.basics")
        ),
    );
    fixture.write("tracks/demo/p0-first-steps/01-setup/quiz.yaml", quiz);
}

#[test]
fn a_lesson_with_document_and_quiz_is_ready_for_learners() {
    let fixture = Fixture::new();
    lesson_with_quiz(&fixture, QUIZ);

    let content = fixture.load();

    assert!(errors(&content).is_empty(), "{:?}", errors(&content));
    let node = content
        .catalog
        .track("demo")
        .unwrap()
        .node("demo.p0.setup")
        .unwrap();
    let quiz = node.quiz.as_ref().unwrap();
    assert_eq!(quiz.pass_percent, 75);
    assert_eq!(quiz.questions.len(), 3);
    assert_eq!(
        quiz.questions[1].code.as_deref(),
        Some("println!(\"{}\", 1 + 1);\n")
    );
    assert!(!node.under_construction());
}

#[test]
fn a_lesson_without_quiz_is_reported_as_under_construction() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &[], "demo.basics"),
    );

    let content = fixture.load();

    assert!(
        content
            .report
            .issues()
            .iter()
            .any(|issue| issue.message.contains("under construction"))
    );
}

#[test]
fn quiz_answer_out_of_range_is_an_error() {
    let fixture = Fixture::new();
    lesson_with_quiz(
        &fixture,
        "questions:\n  - { id: q1, prompt: P, options: [a, b], answer: 2, explanation: E }\n",
    );

    let found = errors(&fixture.load());

    assert!(
        found.iter().any(|e| e.contains("out of range")),
        "{found:?}"
    );
}

#[test]
fn question_with_both_options_and_typed_answers_breaks_the_schema() {
    let fixture = Fixture::new();
    lesson_with_quiz(
        &fixture,
        "questions:\n  - { id: q1, prompt: P, options: [a, b], answer: 0, answers: [a], explanation: E }\n",
    );

    let found = errors(&fixture.load());

    assert!(found.iter().any(|e| e.contains("schema")), "{found:?}");
}

#[test]
fn repository_content_has_no_errors() {
    let content = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content");
    let loaded = load(&content).unwrap();

    assert!(errors(&loaded).is_empty(), "{:#?}", errors(&loaded));
    assert_eq!(loaded.catalog.tracks.len(), 32);
}

#[test]
fn every_rust_kata_has_a_practice_kata_on_its_own_skills() {
    let content = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content");
    let catalog = load(&content).unwrap().catalog;
    let rust = catalog.track("rust").unwrap();

    for node in rust.nodes().filter(|node| node.kata.is_some()) {
        assert!(
            !node.remedial.is_empty(),
            "{} has no practice kata",
            node.id
        );
        for practice in &node.remedial {
            assert_eq!(
                practice.id,
                format!("{}.practice.{}", node.id, practice.slug)
            );
            assert!(practice.kata.starter_dir.is_dir());
            let own: Vec<&str> = node.skills().collect();
            assert!(
                practice
                    .skills
                    .iter()
                    .all(|skill| own.contains(&skill.as_str()))
            );
        }
    }
}

#[test]
fn every_rust_node_is_ready_for_learners() {
    let content = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content");
    let catalog = load(&content).unwrap().catalog;
    let rust = catalog.track("rust").unwrap();

    let unfinished: Vec<&str> = rust
        .nodes()
        .filter(|node| node.under_construction())
        .map(|node| node.id.as_str())
        .collect();

    assert!(unfinished.is_empty(), "{unfinished:?}");
}

// ---- sidequests ---------------------------------------------------------------

fn sidequest_yaml(id: &str, level: u8, requires: &str, stages: &[&str]) -> String {
    let stages: String = stages
        .iter()
        .map(|stage| format!("  - {{ id: {stage}, title: Stage {stage} }}\n"))
        .collect();
    format!(
        "id: {id}\nlevel: {level}\ntitle: A project\nsummary: Build it.\nstatement: README.md\nrequires: [{requires}]\nskills: [demo.basics]\nrunner: {{ image: dojo-rust, timeout_secs: 60 }}\nstages:\n{stages}"
    )
}

/// A sidequest with stages `one`, `two`, `three`; `test_names` gives each stage's test file.
fn write_sidequest(fixture: &Fixture, slug: &str, yaml: &str, test_names: [&str; 3]) {
    let dir = format!("tracks/demo/sidequests/{slug}");
    fixture.write(&format!("{dir}/sidequest.yaml"), yaml);
    fixture.write(&format!("{dir}/README.md"), "# Project\n");
    for (index, (stage, test)) in ["one", "two", "three"].iter().zip(test_names).enumerate() {
        let stage_dir = format!("{dir}/stages/{:02}-{stage}", index + 1);
        fixture.write(&format!("{stage_dir}/README.md"), &format!("## {stage}\n"));
        fixture.write(&format!("{stage_dir}/tests/{test}"), "#[test] fn t() {}\n");
        fixture.write(
            &format!("{stage_dir}/reference/src/main.rs"),
            "fn main() {}\n",
        );
    }
    fixture.write(
        &format!("{dir}/stages/01-one/starter/Cargo.toml"),
        "[package]\n",
    );
}

/// A node in phase p1, so `demo:P1` has evidence (a phase without a checkpoint).
fn track_with_p1(fixture: &Fixture) {
    fixture.node(
        "p1-fundamentals/01-loops",
        &node_yaml("demo.p1.loops", &[], "demo.basics"),
    );
}

#[test]
fn a_sidequest_loads_with_its_stages_in_order() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    write_sidequest(
        &fixture,
        "calculator",
        &sidequest_yaml(
            "demo.sidequest.calculator",
            1,
            "demo:P1",
            &["one", "two", "three"],
        ),
        ["one.rs", "two.rs", "three.rs"],
    );

    let content = fixture.load();
    let errors = errors(&content);
    assert!(errors.is_empty(), "{errors:?}");
    let quest = content
        .catalog
        .sidequest("demo.sidequest.calculator")
        .unwrap();
    assert_eq!(quest.track_id, "demo");
    assert_eq!(quest.level, 1);
    assert_eq!(quest.statement, "# Project\n");
    let ids: Vec<&str> = quest.stages.iter().map(|stage| stage.id.as_str()).collect();
    assert_eq!(
        ids,
        [
            "demo.sidequest.calculator.one",
            "demo.sidequest.calculator.two",
            "demo.sidequest.calculator.three"
        ]
    );
    assert!(quest.stages[0].kata.starter_dir.is_dir());
    assert!(
        !quest.stages[1].kata.starter_dir.exists(),
        "later starters are optional"
    );
    assert_eq!(quest.stages[2].kata.statement, "## three\n");
    assert_eq!(quest.requires[0].to_string(), "demo:P1");
}

#[test]
fn sidequest_rules_catch_ids_levels_requirements_and_clashing_tests() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    write_sidequest(
        &fixture,
        "first",
        &sidequest_yaml(
            "demo.sidequest.wrong",
            2,
            "demo:P1, nope:P1, demo:P2",
            &["one", "two", "three"],
        ),
        ["same.rs", "same.rs", "three.rs"],
    );

    let errors = errors(&fixture.load()).join("\n");
    for expected in [
        "must be `demo.sidequest.first`",
        "the first requirement must be `demo:P2`",
        "`nope:P1`: unknown track",
        "track `demo` is required twice",
        "`demo:P2`: the track has no node for it",
        "stages `one` and `two` both have tests/same.rs",
    ] {
        assert!(
            errors.contains(expected),
            "missing {expected:?} in:\n{errors}"
        );
    }
}

#[test]
fn a_sidequest_may_ask_its_own_track_at_a_later_phase() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    write_sidequest(
        &fixture,
        "later",
        &sidequest_yaml(
            "demo.sidequest.later",
            1,
            "demo:P2",
            &["one", "two", "three"],
        ),
        ["one.rs", "two.rs", "three.rs"],
    );

    let errors = errors(&fixture.load()).join("\n");
    assert!(
        !errors.contains("sidequests/later/sidequest.yaml: the first requirement"),
        "{errors}"
    );
    assert!(!errors.contains("`demo:P2` is above"), "{errors}");
}

#[test]
fn a_sidequest_needs_every_stage_folder_and_a_first_starter() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    let dir = "tracks/demo/sidequests/broken";
    fixture.write(
        &format!("{dir}/sidequest.yaml"),
        &sidequest_yaml(
            "demo.sidequest.broken",
            1,
            "demo:P1",
            &["one", "two", "three"],
        ),
    );
    fixture.write(&format!("{dir}/README.md"), "# Project\n");
    fixture.write(&format!("{dir}/stages/01-one/README.md"), "one\n");
    fixture.write(&format!("{dir}/stages/01-one/tests/a.rs"), "x\n");
    fixture.write(&format!("{dir}/stages/01-one/reference/a.rs"), "x\n");

    let content = fixture.load();
    let errors = errors(&content).join("\n");
    assert!(
        errors.contains("kata starter folder is missing"),
        "{errors}"
    );
    assert!(
        errors.contains("stages/02-two: stage folder is missing"),
        "{errors}"
    );
    assert!(
        content.catalog.sidequests.is_empty(),
        "a broken sidequest is skipped"
    );
}

#[test]
fn several_sidequests_may_share_a_level() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    for slug in ["calculator", "converter"] {
        write_sidequest(
            &fixture,
            slug,
            &sidequest_yaml(
                &format!("demo.sidequest.{slug}"),
                1,
                "demo:P1",
                &["one", "two", "three"],
            ),
            ["one.rs", "two.rs", "three.rs"],
        );
    }

    let content = fixture.load();
    let errors = errors(&content);
    assert!(errors.is_empty(), "{errors:?}");
    assert_eq!(content.catalog.sidequests_of("demo").len(), 2);
}

#[test]
fn a_phase_without_a_sidequest_is_a_warning() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    fixture.node(
        "p2-intermediate/01-traits",
        &node_yaml("demo.p2.traits", &[], "demo.basics"),
    );
    write_sidequest(
        &fixture,
        "calculator",
        &sidequest_yaml(
            "demo.sidequest.calculator",
            1,
            "demo:P1",
            &["one", "two", "three"],
        ),
        ["one.rs", "two.rs", "three.rs"],
    );

    let content = fixture.load();
    let warnings: Vec<String> = content
        .report
        .issues()
        .iter()
        .filter(|issue| issue.severity == Severity::Warning)
        .map(ToString::to_string)
        .collect();
    assert!(
        warnings.iter().any(
            |w| w.contains("tracks/demo/sidequests") && w.contains("phase P2 has no sidequest")
        ),
        "{warnings:?}"
    );
    assert!(
        !warnings
            .iter()
            .any(|w| w.contains("phase P1 has no sidequest")),
        "{warnings:?}"
    );
}

#[test]
fn sidequest_tracks_cover_every_level_with_contract_stages() {
    let content = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content");
    let catalog = load(&content).unwrap().catalog;
    for track in ["rust", "java", "python", "go"] {
        let quests = catalog.sidequests_of(track);
        for level in 1..=4u8 {
            assert!(
                quests.iter().any(|quest| quest.level == level),
                "{track} has no level {level} sidequest"
            );
        }
        for quest in &quests {
            let expected = [3, 4, 4, 5][usize::from(quest.level) - 1];
            assert_eq!(quest.stages.len(), expected, "{}", quest.id);
        }
        for quest in quests {
            assert_eq!(quest.requires[0].track, track);
            for stage in &quest.stages {
                assert!(stage.kata.tests_dir.is_dir(), "{}", stage.id);
                assert!(stage.kata.reference_dir.is_dir(), "{}", stage.id);
            }
        }
    }
}

// ---- kata variants by language (D079) ----------------------------------------

/// A kata node in `p0-first-steps/02-rules` whose `kata:` block is `kata_yaml`.
fn kata_node_yaml(kata_yaml: &str) -> String {
    format!(
        r#"id: demo.p0.rules
kind: kata
status: draft
title: Rules
summary: Refactor the rules.
objectives:
  - {{ id: o1, text: Refactor, skills: [demo.basics] }}
prerequisites: []
difficulty: 1
estimated_minutes: 10
xp: 100
kata:
{kata_yaml}"#
    )
}

fn variant_yaml(language: &str, image: &str, hints: usize) -> String {
    let hints: String = (1..=hints)
        .map(|level| format!("        - hint {level}\n"))
        .collect();
    format!(
        "    {language}:\n      statement: kata/{language}/README.md\n      starter: kata/{language}/starter\n      tests: kata/{language}/tests\n      reference: kata/{language}/reference\n      naive: kata/{language}/naive\n      runner: {{ image: {image}, timeout_secs: 60 }}\n      hints:\n{hints}"
    )
}

/// Writes the folders of a variant; `skip` leaves one of them out.
fn write_variant(fixture: &Fixture, language: &str, skip: Option<&str>) {
    let base = format!("tracks/demo/p0-first-steps/02-rules/kata/{language}");
    fixture.write(
        &format!("{base}/README.md"),
        &format!("# Rules in {language}\n"),
    );
    for folder in ["starter", "tests", "reference", "naive"] {
        if skip != Some(folder) {
            fixture.write(&format!("{base}/{folder}/file.txt"), folder);
        }
    }
}

fn variants_yaml(primary: &str, variants: &[(&str, &str, usize)]) -> String {
    let body: String = variants
        .iter()
        .map(|(language, image, hints)| variant_yaml(language, image, *hints))
        .collect();
    format!("  primary: {primary}\n  variants:\n{body}")
}

#[test]
fn a_kata_loads_every_language_variant_with_the_primary_first() {
    let fixture = Fixture::new();
    for language in ["java", "python", "go"] {
        write_variant(&fixture, language, None);
    }
    fixture.write(
        "tracks/demo/p0-first-steps/02-rules/node.yaml",
        &kata_node_yaml(&variants_yaml(
            "java",
            &[
                ("go", "dojo-go", 2),
                ("python", "dojo-python", 2),
                ("java", "dojo-java", 2),
            ],
        )),
    );

    let content = fixture.load();

    assert!(errors(&content).is_empty(), "{:?}", errors(&content));
    let track = content.catalog.track("demo").unwrap();
    let rules = track.node("demo.p0.rules").unwrap();
    // Primary first, then the order of the bridges (java, python, javascript, csharp, go).
    assert_eq!(rules.kata_languages(), vec!["java", "python", "go"]);
    let primary = rules.kata.as_ref().unwrap();
    assert_eq!(primary.variant.as_deref(), Some("java"));
    assert_eq!(primary.runner.image, "dojo-java");
    let go = rules.kata_variant("go").unwrap();
    assert_eq!(go.statement, "# Rules in go\n");
    assert!(go.starter_dir.ends_with("kata/go/starter"));
    assert!(go.naive_dir.as_ref().unwrap().ends_with("kata/go/naive"));
    assert_eq!(go.hints.len(), 2);
    assert!(!rules.under_construction());
}

#[test]
fn the_primary_language_must_be_one_of_the_variants() {
    let fixture = Fixture::new();
    write_variant(&fixture, "python", None);
    fixture.write(
        "tracks/demo/p0-first-steps/02-rules/node.yaml",
        &kata_node_yaml(&variants_yaml("java", &[("python", "dojo-python", 1)])),
    );

    let content = fixture.load();

    assert!(
        errors(&content)
            .iter()
            .any(|e| e.contains("primary") && e.contains("java")),
        "{:?}",
        errors(&content)
    );
}

#[test]
fn every_variant_needs_its_whole_kata() {
    let fixture = Fixture::new();
    write_variant(&fixture, "java", None);
    write_variant(&fixture, "go", Some("reference"));
    fixture.write(
        "tracks/demo/p0-first-steps/02-rules/node.yaml",
        &kata_node_yaml(&variants_yaml(
            "java",
            &[("java", "dojo-java", 1), ("go", "dojo-go", 1)],
        )),
    );

    let content = fixture.load();

    assert!(
        errors(&content)
            .iter()
            .any(|e| e.contains("kata/go/reference") && e.contains("reference")),
        "{:?}",
        errors(&content)
    );
    let rules = content.catalog.track("demo").unwrap().node("demo.p0.rules");
    assert!(rules.is_some_and(|rules| rules.kata_variant("go").is_none()));
}

#[test]
fn variants_offer_the_same_number_of_hints() {
    let fixture = Fixture::new();
    write_variant(&fixture, "java", None);
    write_variant(&fixture, "python", None);
    fixture.write(
        "tracks/demo/p0-first-steps/02-rules/node.yaml",
        &kata_node_yaml(&variants_yaml(
            "java",
            &[("java", "dojo-java", 3), ("python", "dojo-python", 2)],
        )),
    );

    let content = fixture.load();

    assert!(
        errors(&content)
            .iter()
            .any(|e| e.contains("python") && e.contains("hints")),
        "{:?}",
        errors(&content)
    );
}

#[test]
fn a_variant_language_must_be_a_bridge_language() {
    let fixture = Fixture::new();
    write_variant(&fixture, "java", None);
    write_variant(&fixture, "rust", None);
    fixture.write(
        "tracks/demo/p0-first-steps/02-rules/node.yaml",
        &kata_node_yaml(&variants_yaml(
            "java",
            &[("java", "dojo-java", 1), ("rust", "dojo-rust", 1)],
        )),
    );

    let content = fixture.load();

    assert!(
        errors(&content)
            .iter()
            .any(|e| e.contains("schema") && e.contains("rust")),
        "{:?}",
        errors(&content)
    );
}

// ---- version folders (D091) ---------------------------------------------------

fn version_yaml(id: &str, released: &str, until: Option<&str>) -> String {
    let until = until
        .map(|until| format!("support_until: \"{until}\"\n"))
        .unwrap_or_default();
    format!(
        "id: {id}\nname: Demo {id}\nsupport: lts\nreleased: \"{released}\"\n{until}summary: What {id} added.\nstatus: draft\n"
    )
}

#[test]
fn versions_load_oldest_first_with_their_nodes() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &[], "demo.basics"),
    );
    fixture.write(
        "tracks/demo/versions/v25/version.yaml",
        &version_yaml("v25", "2025-09", None),
    );
    fixture.write(
        "tracks/demo/versions/v21/version.yaml",
        &version_yaml("v21", "2023-09", Some("2031-09")),
    );
    fixture.node(
        "versions/v21/01-whats-new",
        &node_yaml("demo.v21.whats-new", &["demo.p0.setup"], "demo.basics"),
    );

    let content = fixture.load();

    assert!(errors(&content).is_empty(), "{:?}", errors(&content));
    let track = &content.catalog.tracks[0];
    let ids: Vec<&str> = track.versions.iter().map(|v| v.id.as_str()).collect();
    assert_eq!(ids, ["v21", "v25"], "oldest release first");
    assert_eq!(track.versions[0].support_until.as_deref(), Some("2031-09"));
    assert_eq!(track.versions[0].summary(), "What v21 added.");
    assert!(
        track.versions[1].phase.nodes.is_empty(),
        "an empty version is fine"
    );
    assert!(track.node("demo.v21.whats-new").is_some());
    assert_eq!(track.node_count(), 1, "version nodes are not phase nodes");
}

#[test]
fn version_rules_catch_ids_dates_and_phases_that_wait_for_a_version() {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &node_yaml("demo.p0.setup", &["demo.v21.whats-new"], "demo.basics"),
    );
    fixture.write(
        "tracks/demo/versions/v21/version.yaml",
        &version_yaml("v21", "2023-09", Some("2023-01")),
    );
    fixture.node(
        "versions/v21/01-whats-new",
        &node_yaml("demo.v21.whats-new", &["demo.p0.ghost"], "demo.basics"),
    );
    fixture.write(
        "tracks/demo/versions/p9/version.yaml",
        &version_yaml("p9", "2024-01", None),
    );
    fixture.write(
        "tracks/demo/versions/other/version.yaml",
        &version_yaml("wrong", "2024-01", None),
    );

    let found = errors(&fixture.load());

    let has = |text: &str| found.iter().any(|e| e.contains(text));
    assert!(has("support_until must come after released"), "{found:?}");
    assert!(has("phases may not depend on versions"), "{found:?}");
    assert!(has("`demo.p0.ghost` does not exist"), "{found:?}");
    assert!(has("version id `p9` is taken"), "{found:?}");
    assert!(
        has("version id `wrong` must match its folder name"),
        "{found:?}"
    );
}

#[test]
fn a_right_option_much_longer_than_the_wrong_ones_is_reported() {
    let fixture = Fixture::new();
    lesson_with_quiz(
        &fixture,
        r#"questions:
  - id: giveaway
    prompt: P
    options: ["No", "A long and careful answer that explains everything", "Yes"]
    answer: 1
    explanation: E
  - id: balanced
    prompt: P
    options: ["One plausible answer", "Another plausible one", "A third plausible one"]
    answer: 1
    explanation: E
  - id: two-options
    prompt: P
    options: ["No", "A much longer right answer"]
    answer: 1
    explanation: E
"#,
    );

    let content = fixture.load();

    let warnings: Vec<&str> = content
        .report
        .issues()
        .iter()
        .filter(|issue| issue.message.contains("longer than every wrong one"))
        .map(|issue| issue.message.as_str())
        .collect();
    assert_eq!(warnings.len(), 1, "{warnings:?}");
    assert!(warnings[0].contains("giveaway"));
    assert!(!warnings[0].contains("balanced"));
    assert!(!warnings[0].contains("two-options"));
}

#[test]
fn short_code_answers_are_not_reported_for_length() {
    let fixture = Fixture::new();
    lesson_with_quiz(
        &fixture,
        "questions:\n  - { id: fixture, prompt: P, options: [tmp_path, capsys, monkeypatch, caplog], answer: 2, explanation: E }\n",
    );

    let content = fixture.load();

    assert!(
        !content
            .report
            .issues()
            .iter()
            .any(|issue| issue.message.contains("longer than every wrong one"))
    );
}

#[test]
fn a_portfolio_block_loads_and_is_refused_below_level_three() {
    let fixture = Fixture::new();
    track_with_p1(&fixture);
    let yaml = sidequest_yaml(
        "demo.sidequest.showcase",
        1,
        "demo:P1",
        &["one", "two", "three"],
    ) + "portfolio:\n  pitch: \"A calculator worth showing\"\n  run: \"cargo run\"\n  ideas: [\"A web front end\"]\n";
    write_sidequest(
        &fixture,
        "showcase",
        &yaml,
        ["one.rs", "two.rs", "three.rs"],
    );

    let content = fixture.load();
    let quest = content
        .catalog
        .sidequest("demo.sidequest.showcase")
        .unwrap();
    let portfolio = quest.portfolio.as_ref().unwrap();
    assert_eq!(portfolio.pitch, "A calculator worth showing");
    assert_eq!(portfolio.run, "cargo run");
    assert_eq!(portfolio.ideas, ["A web front end"]);
    let errors = errors(&content).join("\n");
    assert!(
        errors.contains("a level 1 sidequest cannot be a portfolio project"),
        "{errors}"
    );
}

/// The errors of a node whose only requirement has these fields.
fn requirement_errors(fields: &str) -> (Vec<String>, usize) {
    let fixture = Fixture::new();
    fixture.node(
        "p0-first-steps/01-setup",
        &format!(
            "{}requirements:\n  - {{ name: Tool, why: Needed, {fields} }}\n",
            node_yaml("demo.p0.setup", &[], "demo.basics")
        ),
    );
    let content = fixture.load();
    let kept = content.catalog.track("demo").unwrap().phases[0].nodes[0]
        .requirements
        .len();
    (errors(&content), kept)
}

#[test]
fn content_cannot_add_a_program_or_an_extension_to_run() {
    let known = "kind: tool, command: cargo, install_hint: H, update: [rustup, update, stable]";
    assert_eq!(requirement_errors(known), (vec![], 1));

    for (fields, problem) in [
        (
            "kind: tool, command: git, install_hint: H",
            "`git` is not a known tool",
        ),
        (
            "kind: tool, command: cargo, version_args: [run], install_hint: H",
            "must be the ones KNOWN_TOOLS has",
        ),
        (
            "kind: tool, command: node, install_hint: H, update: [node, setup.js]",
            "must be the ones KNOWN_TOOLS has",
        ),
        (
            "kind: vscode-extension, id: someone.theme",
            "is not a known extension",
        ),
    ] {
        let (errors, kept) = requirement_errors(fields);
        assert_eq!(kept, 0, "{fields}");
        assert!(errors.join("\n").contains(problem), "{errors:?}");
    }
}

#[test]
fn an_editor_folder_anywhere_stops_the_content_from_loading() {
    for folder in [
        "tracks/.vscode",
        "tracks/demo/p0-first-steps/01-setup/kata/starter/deep/.VSCode",
        ".devcontainer",
    ] {
        let fixture = Fixture::new();
        fixture.write(&format!("{folder}/tasks.json"), "{}");

        let error = load(&fixture.root()).unwrap_err().to_string();

        assert!(error.contains("is not allowed"), "{error}");
    }
}

#[test]
fn a_path_that_leaves_its_folder_is_refused() {
    for path in ["../other/quiz.yaml", "/etc/quiz.yaml", "..\\\\quiz.yaml"] {
        let fixture = Fixture::new();
        let node = node_yaml("demo.p0.setup", &[], "demo.basics");
        fixture.node(
            "p0-first-steps/01-setup",
            &format!("{node}quiz: \"{path}\"\n"),
        );
        fixture.write("tracks/demo/p0-first-steps/other/quiz.yaml", QUIZ);

        let found = errors(&fixture.load());

        assert!(
            found
                .iter()
                .any(|e| e.contains("must stay inside this folder")),
            "{path}: {found:?}"
        );
    }
}

/// Notes about a quiz of `answers.len()` three-option questions with these right answers.
fn position_notes(answers: &[usize]) -> Vec<String> {
    let fixture = Fixture::new();
    let mut quiz = "questions:\n".to_string();
    for (index, answer) in answers.iter().enumerate() {
        quiz += &format!(
            "  - {{ id: q{index}, prompt: P, options: [One, Two, Three], answer: {answer}, explanation: E }}\n"
        );
    }
    lesson_with_quiz(&fixture, &quiz);
    fixture
        .load()
        .report
        .issues()
        .iter()
        .filter(|issue| issue.severity == Severity::Note)
        .map(ToString::to_string)
        .collect()
}

#[test]
fn right_answers_at_one_position_are_noted() {
    let mut answers = vec![1; 12];
    answers.extend([0, 2, 0, 2, 0, 2, 0, 2]);

    let notes = position_notes(&answers);

    assert_eq!(notes.len(), 1, "{notes:?}");
    assert!(
        notes[0].contains("12 of 20 right answers are `answer: 1`"),
        "{notes:?}"
    );
}

#[test]
fn spread_answers_and_small_quizzes_get_no_position_note() {
    let mut spread = vec![1; 11];
    spread.extend([0, 2, 0, 2, 0, 2, 0, 2, 0]);
    assert!(position_notes(&spread).is_empty());
    assert!(position_notes(&[1; 19]).is_empty());
}
