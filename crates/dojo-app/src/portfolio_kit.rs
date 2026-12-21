//! The publish kit of a portfolio sidequest (D093): a copy of the learner's finished
//! solution, ready to become its own repository. It holds a README to finish, a GitHub
//! Actions workflow that runs the dojo's contract tests in the dojo's own runner images,
//! the tests themselves and a checklist. The dojo writes files only: it never creates a
//! repository or pushes anything, and the kit changes no progress.

use anyhow::{Context, Result, bail};
use dojo_core::{Catalog, KataLanguage, Portfolio, Sidequest};
use dojo_runner::copy_dir;
use std::fs;
use std::path::{Path, PathBuf};

/// `<workspace>/portfolio/<slug>`: next to the tracks, never inside a sidequest folder, so
/// saving a file there does not start a check.
pub const PORTFOLIO_FOLDER: &str = "portfolio";

/// Where the CI looks for the dojo's contract tests, one folder per runner image.
pub const CHECKS_FOLDER: &str = ".dojo-checks";

/// The public repository the workflow builds the runner images from.
const DOJO_REPOSITORY: &str = "victorptoledo/learning-dojo";

/// The guide the checklist points to.
const GUIDE_URL: &str =
    "https://github.com/victorptoledo/learning-dojo/blob/main/docs/portfolio-guide.md";

/// What was written, for the status line and the tests.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Kit {
    pub dir: PathBuf,
    /// The runner images the workflow runs, in stage order.
    pub ci_images: Vec<String>,
    /// Stages the workflow cannot run (they build a Docker image), as `N. title`.
    pub dojo_only: Vec<String>,
}

/// Writes the kit of `quest` from the solution in `solution_dir` into `out_dir`, which
/// must not exist yet: a kit is written once, so the learner's edits are never lost.
pub fn write_kit(
    catalog: &Catalog,
    quest: &Sidequest,
    solution_dir: &Path,
    out_dir: &Path,
) -> Result<Kit> {
    let Some(portfolio) = &quest.portfolio else {
        bail!("{} is not a portfolio sidequest", quest.title);
    };
    if out_dir.exists() {
        bail!(
            "a kit is already at {}; delete or move it to write a new one",
            out_dir.display()
        );
    }
    copy_dir(solution_dir, out_dir)
        .with_context(|| format!("cannot copy the solution to {}", out_dir.display()))?;

    let mut ci_images = Vec::new();
    let mut dojo_only = Vec::new();
    let Some(last) = quest.stages.len().checked_sub(1) else {
        bail!("{} has no stages", quest.title);
    };
    for part in quest.check_plan(last) {
        if part.kata.language() == KataLanguage::Docker {
            continue;
        }
        let image = part.kata.runner.image.clone();
        let tests = out_dir.join(CHECKS_FOLDER).join(&image);
        for dir in &part.tests_dirs {
            copy_dir(dir, &tests)
                .with_context(|| format!("cannot copy the tests of {}", dir.display()))?;
        }
        ci_images.push(image);
    }
    for (index, stage) in quest.stages.iter().enumerate() {
        if stage.kata.language() == KataLanguage::Docker {
            dojo_only.push(format!("{}. {}", index + 1, stage.title));
        }
    }

    let track = catalog
        .track(&quest.track_id)
        .map_or(quest.track_id.as_str(), |track| track.name.as_str());
    write(
        out_dir,
        "README.md",
        &readme(catalog, quest, portfolio, track, &ci_images),
    )?;
    write(
        out_dir,
        "PUBLISH.md",
        &checklist(quest, portfolio, &dojo_only),
    )?;
    write(out_dir, ".github/workflows/ci.yml", &workflow(&ci_images))?;
    merge_gitignore(out_dir)?;
    Ok(Kit {
        dir: out_dir.to_path_buf(),
        ci_images,
        dojo_only,
    })
}

fn write(dir: &Path, relative: &str, text: &str) -> Result<()> {
    let path = dir.join(relative);
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)
            .with_context(|| format!("cannot create {}", parent.display()))?;
    }
    fs::write(&path, text).with_context(|| format!("cannot write {}", path.display()))
}

/// The README to finish: what it is, how to run it, the stages as features, the skills,
/// and the sections only the learner can write.
pub fn readme(
    catalog: &Catalog,
    quest: &Sidequest,
    portfolio: &Portfolio,
    track: &str,
    ci_images: &[String],
) -> String {
    let features: String = quest
        .stages
        .iter()
        .map(|stage| format!("- {}\n", stage.title))
        .collect();
    let skills: String = quest
        .skills
        .iter()
        .map(|id| {
            let title = catalog
                .skills
                .get(id)
                .map_or(id.as_str(), |skill| skill.title.as_str());
            format!("- {title}\n")
        })
        .collect();
    let ideas: String = if portfolio.ideas.is_empty() {
        "- <!-- One or two things you would do with more time. -->\n".to_string()
    } else {
        portfolio
            .ideas
            .iter()
            .map(|idea| format!("- {idea}\n"))
            .collect()
    };
    let images = ci_images
        .iter()
        .map(|image| format!("`{image}`"))
        .collect::<Vec<_>>()
        .join(", ");
    format!(
        r#"# {title}

{pitch}

[![CI](https://github.com/<you>/<repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<you>/<repo>/actions/workflows/ci.yml)

## Run it

```sh
{run}
```

<!-- Say what the reader should see when it works. -->

## What it does

{features}
## What it shows

{skills}
## Design decisions

<!-- Two to four choices you made, why, and what each one costs. This is what you will be asked about in an interview. -->

- **<Choice>.** <Why, and what it costs.>

## Tests

The contract tests in `{checks}/` come from the Learning Dojo. The CI runs them on every push in the dojo's own runner image ({images}), the same way the dojo graded this project.

<!-- Add your own tests and say how to run them. -->

## What I would do next

{ideas}
---

Started as the "{title}" sidequest of the {track} track in the [Learning Dojo](https://github.com/{repository}); the brief is the dojo's, the code is mine.
"#,
        title = quest.title,
        pitch = portfolio.pitch,
        run = portfolio.run,
        checks = CHECKS_FOLDER,
        repository = DOJO_REPOSITORY,
    )
}

/// PUBLISH.md: the steps, in order, with the commands to run.
pub fn checklist(quest: &Sidequest, portfolio: &Portfolio, dojo_only: &[String]) -> String {
    let ideas: String = portfolio
        .ideas
        .iter()
        .map(|idea| format!("   - {idea}\n"))
        .collect();
    let dojo_only = if dojo_only.is_empty() {
        String::new()
    } else {
        format!(
            "\nThe CI does not run these stages, because they build a Docker image: {}. Say in the README that they were checked in the dojo.\n",
            dojo_only.join("; ")
        )
    };
    format!(
        r#"# Publish {title}

This folder is a copy of your finished solution, ready to become its own repository.
It is optional and never graded, and the dojo never pushes anything: the repository is yours.
Guide: {guide}

1. [ ] Move this folder out of your solutions workspace, for example next to it.
2. [ ] Finish `README.md`: write "Design decisions", check "Run it", and replace `<you>/<repo>` in the badge.
3. [ ] Add at least one test of your own.
4. [ ] Check for secrets: no `.env`, keys, tokens or personal data in any file. `gitleaks detect` finds most of them.
5. [ ] Delete this file, then start a fresh history:

   ```sh
   git init -b main
   git add .
   git commit -m "feat: {title}"
   ```

6. [ ] Create the repository as private and push (GitHub CLI):

   ```sh
   gh repo create <repo> --private --source . --push
   ```

7. [ ] Wait for the CI in the Actions tab to go green, read the repository once as a stranger would, then make it public in Settings.
8. [ ] Optional: go one step beyond the dojo.
{ideas}{dojo_only}"#,
        title = quest.title,
        guide = GUIDE_URL,
    )
}

/// One job per runner image: build the image from the dojo's repository, put the contract
/// tests where the dojo puts them (`/work/tests`) and run the image as the dojo does.
pub fn workflow(ci_images: &[String]) -> String {
    let jobs: String = ci_images.iter().map(|image| job(image)).collect();
    format!(
        r#"# Runs the Learning Dojo's contract tests in the dojo's own runner images.
name: CI

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
{jobs}"#
    )
}

fn job(image: &str) -> String {
    let folder = image.trim_start_matches("dojo-");
    format!(
        r#"  {image}:
    name: Contract tests ({image})
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - name: Get the runner image from the Learning Dojo
        uses: actions/checkout@v4
        with:
          repository: {repository}
          ref: main
          path: .learning-dojo
          sparse-checkout: runner-images/{folder}
      - name: Build {image}
        run: docker build --tag {image} .learning-dojo/runner-images/{folder}
      - name: Run the contract tests
        run: |
          work="$(mktemp -d)"
          tar --exclude=./.git --exclude=./.learning-dojo --exclude=./{checks} -cf - . | tar -xf - -C "$work"
          mkdir -p "$work/tests"
          cp -R {checks}/{image}/. "$work/tests/"
          chmod -R a+rwX "$work"
          docker run --rm --network none --mount "type=bind,source=$work,target=/work" {image} 2>&1 | tee check.log
          grep -q "test result: ok" check.log
          ! grep -q "test result: FAILED" check.log
"#,
        repository = DOJO_REPOSITORY,
        checks = CHECKS_FOLDER,
    )
}

/// A prompt that reviews the kit's README the way a hiring engineer would read it.
pub fn readme_review_prompt(quest: &Sidequest) -> String {
    format!(
        r#"You are a senior engineer who reviews candidates' GitHub repositories before an interview.
Read the attached README.md of "{title}", a project the candidate built as a sidequest of the Learning Dojo, a self-study course.

## How to reply
1. In one sentence: what you understood the project is, from the first screen only.
2. What is missing or unclear in "Run it", "Design decisions" and "Tests", one line each.
3. Two questions you would ask the candidate in an interview, based on this README.
4. The single change that would make the README most convincing.
Do not rewrite the README. Reply in the language the README is written in, in under 250 words.
"#,
        title = quest.title
    )
}

/// Lines every published project ignores; added to the solution's own `.gitignore`.
const IGNORED: [&str; 12] = [
    ".env",
    ".env.*",
    "target/",
    "build/",
    "node_modules/",
    ".venv/",
    "__pycache__/",
    ".pytest_cache/",
    ".ruff_cache/",
    ".idea/",
    ".learning-dojo/",
    "check.log",
];

fn merge_gitignore(dir: &Path) -> Result<()> {
    let path = dir.join(".gitignore");
    let mut text = fs::read_to_string(&path).unwrap_or_default();
    let missing: Vec<&str> = IGNORED
        .iter()
        .copied()
        .filter(|line| !text.lines().any(|existing| existing.trim() == *line))
        .collect();
    if missing.is_empty() {
        return Ok(());
    }
    if !text.is_empty() && !text.ends_with('\n') {
        text.push('\n');
    }
    for line in missing {
        text.push_str(line);
        text.push('\n');
    }
    fs::write(&path, text).with_context(|| format!("cannot write {}", path.display()))
}

#[cfg(test)]
mod tests {
    use super::*;
    use dojo_core::{Kata, RunnerSpec, SidequestStage};

    fn write_file(path: &Path, text: &str) {
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }

    fn stage(root: &Path, slug: &str, image: &str) -> SidequestStage {
        let dir = root.join("content").join(slug);
        write_file(&dir.join("tests").join(format!("{slug}_test.go")), slug);
        SidequestStage {
            id: format!("go.sidequest.proxy.{slug}"),
            slug: slug.to_string(),
            title: format!("Stage {slug}"),
            kata: Kata {
                variant: None,
                naive_dir: None,
                statement: String::new(),
                starter_dir: dir.join("starter"),
                tests_dir: dir.join("tests"),
                reference_dir: dir.join("reference"),
                runner: RunnerSpec {
                    image: image.to_string(),
                    timeout_secs: 60,
                },
                hints: vec![],
            },
        }
    }

    fn quest(root: &Path) -> Sidequest {
        Sidequest {
            id: "go.sidequest.proxy".to_string(),
            slug: "proxy".to_string(),
            track_id: "go".to_string(),
            level: 4,
            title: "Proxy".to_string(),
            summary: String::new(),
            statement: String::new(),
            skills: vec!["go.http".to_string()],
            requires: vec![],
            stages: vec![
                stage(root, "one", "dojo-go"),
                stage(root, "two", "dojo-docker"),
                stage(root, "three", "dojo-go"),
                stage(root, "four", "dojo-k8s"),
            ],
            portfolio: Some(Portfolio {
                pitch: "A proxy worth showing".to_string(),
                run: "go run .".to_string(),
                ideas: vec!["A benchmark".to_string()],
            }),
        }
    }

    #[test]
    fn the_kit_copies_the_solution_and_groups_the_tests_by_image() {
        let root = tempfile::tempdir().unwrap();
        let solution = root.path().join("solution");
        write_file(&solution.join("proxy.go"), "package proxy");
        write_file(&solution.join("README.md"), "the dojo's brief");
        write_file(&solution.join(".gitignore"), "*.log");
        write_file(&solution.join("target/junk"), "build output");
        let quest = quest(root.path());
        let out = root.path().join("portfolio").join("proxy");

        let kit = write_kit(&Catalog::default(), &quest, &solution, &out).unwrap();

        assert_eq!(kit.ci_images, ["dojo-go", "dojo-k8s"]);
        assert_eq!(kit.dojo_only, ["2. Stage two"]);
        assert!(out.join("proxy.go").is_file());
        assert!(!out.join("target").exists(), "build output is skipped");
        let checks = out.join(CHECKS_FOLDER);
        assert!(checks.join("dojo-go/one_test.go").is_file());
        assert!(checks.join("dojo-go/three_test.go").is_file());
        assert!(checks.join("dojo-k8s/four_test.go").is_file());
        assert!(!checks.join("dojo-docker").exists());
        let readme = fs::read_to_string(out.join("README.md")).unwrap();
        assert!(readme.starts_with("# Proxy\n\nA proxy worth showing\n"));
        assert!(!readme.contains("the dojo's brief"));
        assert!(readme.contains("go run ."));
        assert!(readme.contains("- A benchmark"));
        let workflow = fs::read_to_string(out.join(".github/workflows/ci.yml")).unwrap();
        assert!(workflow.contains("docker build --tag dojo-go .learning-dojo/runner-images/go"));
        assert!(workflow.contains("sparse-checkout: runner-images/k8s"));
        assert!(!workflow.contains("dojo-docker"));
        let publish = fs::read_to_string(out.join("PUBLISH.md")).unwrap();
        assert!(publish.contains("gh repo create <repo> --private"));
        assert!(publish.contains("2. Stage two"));
        let gitignore = fs::read_to_string(out.join(".gitignore")).unwrap();
        assert!(gitignore.starts_with("*.log\n"));
        assert!(gitignore.contains(".env\n"));
    }

    #[test]
    fn an_existing_kit_is_never_overwritten() {
        let root = tempfile::tempdir().unwrap();
        let solution = root.path().join("solution");
        write_file(&solution.join("proxy.go"), "package proxy");
        let out = root.path().join("kit");
        write_file(&out.join("README.md"), "my edits");

        let error = write_kit(&Catalog::default(), &quest(root.path()), &solution, &out)
            .unwrap_err()
            .to_string();

        assert!(error.contains("already"), "{error}");
        assert_eq!(
            fs::read_to_string(out.join("README.md")).unwrap(),
            "my edits"
        );
    }

    #[test]
    fn a_sidequest_without_a_portfolio_block_has_no_kit() {
        let root = tempfile::tempdir().unwrap();
        let mut quest = quest(root.path());
        quest.portfolio = None;
        let error = write_kit(
            &Catalog::default(),
            &quest,
            root.path(),
            &root.path().join("kit"),
        )
        .unwrap_err()
        .to_string();
        assert!(error.contains("not a portfolio sidequest"), "{error}");
    }
}
