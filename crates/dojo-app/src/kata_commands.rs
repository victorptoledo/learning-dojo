//! `dojo runner build`, `dojo content verify-katas`: Docker-backed commands outside the TUI.

use anyhow::{Result, anyhow};
use dojo_core::{CheckOutcome, CheckReport, Kata, KataRunner, Sidequest, Track};
use dojo_runner::{
    DockerRunner, build_images, check_parts, prune_caches, stage_reference, stage_sidequest,
    stage_solution,
};
use std::path::Path;
use std::process::ExitCode;

/// Builds every image in `runner-images/`.
pub fn build_runner_images(images_dir: &Path) -> Result<ExitCode> {
    let built = build_images(images_dir).map_err(|error| anyhow!(error))?;
    println!("\nBuilt: {}", built.join(", "));
    Ok(ExitCode::SUCCESS)
}

/// Removes the build cache volumes the checks leave behind.
pub fn prune_runner_caches() -> Result<ExitCode> {
    let (removed, in_use) = prune_caches().map_err(|error| anyhow!(error))?;
    println!("Removed {removed} build cache volumes.");
    if in_use > 0 {
        println!("{in_use} could not be removed (in use by a running check).");
    }
    Ok(ExitCode::SUCCESS)
}

/// Every kata, and every practice kata attached to a node, must fail with its starter
/// and pass with its reference solution; so must every sidequest stage (see
/// `verify_stages`). `only_track` limits the run to one track, `only` to the katas and
/// sidequests whose id contains it.
pub fn verify_katas(
    content_dir: &Path,
    only_track: Option<&str>,
    only: Option<&str>,
) -> Result<ExitCode> {
    let catalog = dojo_content::load(content_dir)?.catalog;
    let runner = DockerRunner::default();
    let mut problems = 0;
    let tracks = catalog
        .tracks
        .iter()
        .filter(|track| only_track.is_none_or(|id| track.id == id));
    let katas = tracks.flat_map(|track| {
        track.all_nodes().flat_map(move |node| {
            // Every language variant is a kata of its own (D079).
            let main = node
                .kata_variants
                .iter()
                .chain(node.kata.iter().filter(|_| node.kata_variants.is_empty()))
                .map(|kata| (node.id.as_str(), kata));
            let practice = node
                .remedial
                .iter()
                .map(|remedial| (remedial.id.as_str(), &remedial.kata));
            main.chain(practice)
                .map(move |(id, kata)| (track, id, kata))
        })
    });
    let wanted = |id: &str| only.is_none_or(|text| id.contains(text));
    for (track, id, kata) in katas.filter(|(_, id, _)| wanted(id)) {
        problems += verify_kata(&runner, track, id, kata)?;
    }
    let quests = catalog
        .sidequests
        .iter()
        .filter(|quest| only_track.is_none_or(|id| quest.track_id == id))
        .filter(|quest| wanted(&quest.id));
    for quest in quests {
        problems += verify_stages(&runner, quest)?;
    }
    println!("\n{problems} problems");
    Ok(if problems == 0 {
        ExitCode::SUCCESS
    } else {
        ExitCode::FAILURE
    })
}

fn verify_kata(runner: &DockerRunner, track: &Track, id: &str, kata: &Kata) -> Result<usize> {
    let reference = stage_reference(kata)?;
    let with_reference = runner
        .check(kata, reference.path())
        .map_err(|error| anyhow!(error))?;
    let with_starter = runner
        .check(kata, &kata.starter_dir)
        .map_err(|error| anyhow!(error))?;

    let mut problems = 0;
    let reference_ok = with_reference.is_pass();
    let starter_ok = !with_starter.is_pass();
    let label = match &kata.variant {
        Some(language) => format!("{id} [{language}]"),
        None => id.to_string(),
    };
    println!(
        "{} {}/{}: reference {} · starter {}",
        if reference_ok && starter_ok {
            "✓"
        } else {
            "✗"
        },
        track.id,
        label,
        with_reference.summary(),
        with_starter.summary(),
    );
    if !reference_ok {
        problems += 1;
        println!(
            "  the reference solution must pass:\n{}",
            indent(&with_reference.details)
        );
    }
    if !starter_ok {
        problems += 1;
        println!("  the starter must not pass on its own");
    }
    if let Some(naive_dir) = &kata.naive_dir {
        let naive = stage_solution(kata, naive_dir)?;
        let with_naive = runner
            .check(kata, naive.path())
            .map_err(|error| anyhow!(error))?;
        match naive_problem(&with_naive) {
            None => println!(
                "  ✓ naive: {} (caught by the structure tests)",
                with_naive.summary()
            ),
            Some(problem) => {
                problems += 1;
                println!(
                    "  ✗ naive: {problem}
{}",
                    indent(&with_naive.details)
                );
            }
        }
    }
    Ok(problems)
}

/// A naive solution keeps the behaviour and misses the design: it must build, fail, and
/// fail only tests whose name says they check `structure`. `None` when that holds.
fn naive_problem(report: &CheckReport) -> Option<String> {
    match report.outcome {
        CheckOutcome::Passed => {
            return Some("the naive solution passes: the structure tests do not catch it".into());
        }
        CheckOutcome::CompileError => {
            return Some("the naive solution does not compile".into());
        }
        CheckOutcome::TimedOut => return Some("the naive solution timed out".into()),
        CheckOutcome::TestsFailed => {}
    }
    let behaviour: Vec<&str> = report
        .tests
        .iter()
        .filter(|test| !test.passed && !test.name.to_lowercase().contains("structure"))
        .map(|test| test.name.as_str())
        .collect();
    if behaviour.is_empty() {
        None
    } else {
        Some(format!(
            "the naive solution must keep the behaviour, but these tests fail: {}",
            behaviour.join(", ")
        ))
    }
}

/// Each stage, checked with the tests of every stage up to it: the folder a correct
/// learner has when the stage opens (earlier references plus the starters) must fail,
/// and the same folder with the stage's reference must pass.
fn verify_stages(runner: &DockerRunner, quest: &Sidequest) -> Result<usize> {
    let mut problems = 0;
    for (index, stage) in quest.stages.iter().enumerate() {
        let plan = quest.check_plan(index);
        let solved = stage_sidequest(&quest.stages, index, true)?;
        let with_reference =
            check_parts(runner, &plan, solved.path()).map_err(|error| anyhow!(error))?;
        let opening = stage_sidequest(&quest.stages, index, false)?;
        let at_opening =
            check_parts(runner, &plan, opening.path()).map_err(|error| anyhow!(error))?;
        let reference_ok = with_reference.is_pass();
        let opening_ok = !at_opening.is_pass();
        println!(
            "{} {}/{}: reference {} · at opening {}",
            if reference_ok && opening_ok {
                "✓"
            } else {
                "✗"
            },
            quest.track_id,
            stage.id,
            with_reference.summary(),
            at_opening.summary(),
        );
        if !reference_ok {
            problems += 1;
            println!(
                "  the reference must pass every stage up to this one:\n{}",
                indent(&with_reference.details)
            );
        }
        if !opening_ok {
            problems += 1;
            println!("  the stage must fail when it opens (the earlier references alone)");
        }
    }
    Ok(problems)
}

fn indent(text: &str) -> String {
    text.lines()
        .map(|line| format!("    {line}"))
        .collect::<Vec<_>>()
        .join("\n")
}

#[cfg(test)]
mod tests {
    use super::naive_problem;
    use dojo_core::{CheckOutcome, CheckReport, TestCase};

    fn report(outcome: CheckOutcome, tests: &[(&str, bool)]) -> CheckReport {
        CheckReport {
            outcome,
            tests: tests
                .iter()
                .map(|(name, passed)| TestCase {
                    name: (*name).into(),
                    passed: *passed,
                    message: None,
                })
                .collect(),
            details: String::new(),
            duration_ms: 1,
        }
    }

    #[test]
    fn a_naive_solution_must_be_caught_only_by_structure_tests() {
        let caught = report(
            CheckOutcome::TestsFailed,
            &[
                ("GradingTest::prices_do_not_change", true),
                ("GradingTest::structure_no_branch_per_method", false),
                ("test_grading::test_structure_rules_are_callables", false),
            ],
        );
        assert_eq!(naive_problem(&caught), None);

        let passes = report(CheckOutcome::Passed, &[("structure_x", true)]);
        assert!(naive_problem(&passes).unwrap().contains("structure tests"));

        let broken_behaviour = report(
            CheckOutcome::TestsFailed,
            &[("prices_do_not_change", false), ("structure_x", false)],
        );
        let problem = naive_problem(&broken_behaviour).unwrap();
        assert!(problem.contains("prices_do_not_change"), "{problem}");

        let does_not_build = report(CheckOutcome::CompileError, &[]);
        assert!(naive_problem(&does_not_build).unwrap().contains("compile"));
    }
}
