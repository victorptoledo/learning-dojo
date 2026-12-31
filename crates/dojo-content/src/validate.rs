//! Rules that need the whole catalog (cross-file references, graph shape, completeness).

use crate::report::{Report, Severity};
use dojo_core::{
    CareerRequirement, Catalog, ContentStatus, NodeKind, Question, QuestionKind, Track,
};
use std::collections::{BTreeMap, BTreeSet, HashMap};

/// Nodes per phase, the checkpoint included (D046: tracks have as many phases as their
/// subject needs, so the limit is per phase, not per track).
const MIN_NODES_PER_PHASE: usize = 2;
const MAX_NODES_PER_PHASE: usize = 8;
const MIN_QUIZ_QUESTIONS: usize = 3;
/// The right option gives itself away when it is this much longer than every wrong one.
const GIVEAWAY_LENGTH_RATIO: f64 = 1.3;
/// ... and at least this many characters longer, so short code answers such as `caplog` and
/// `monkeypatch` are not reported.
const GIVEAWAY_MIN_EXTRA_CHARS: usize = 8;
/// Right answers are concentrated when at least this share of them, in percent, sits at one
/// position. Spread evenly over three or four options, it would be 25% to 33%.
const SAME_POSITION_PERCENT: usize = 60;
/// ... in a set of at least this many questions; in a smaller one it may be chance.
const SAME_POSITION_MIN_QUESTIONS: usize = 20;

pub fn check_catalog(catalog: &Catalog, report: &mut Report) {
    check_unique_tracks(catalog, report);
    check_unique_nodes(catalog, report);
    check_skill_mappings(catalog, report);
    check_careers(catalog, report);
    check_sidequests(catalog, report);
    check_exams(catalog, report);
    for track in &catalog.tracks {
        check_phases(track, report);
        check_belts(track, report);
        check_prerequisites(track, report);
        check_version_prerequisites(track, report);
        check_prerequisite_cycles(track, report);
        check_node_skills(track, catalog, report);
        check_completeness(track, report);
        check_placement(track, catalog, report);
        check_interview(track, catalog, report);
        check_checkpoint_question_skills(track, catalog, report);
        check_unique_question_ids(track, report);
        check_kata_hints(track, report);
        check_lesson_exercises(track, report);
        check_answer_length_bias(track, report);
        check_answer_positions(track, report);
        check_versions(track, report);
    }
}

/// Workspace folders a track already uses next to its phases; a version may not take them.
const RESERVED_VERSION_IDS: [&str; 3] = ["practice", "sidequests", "versions"];

/// Version folders (D091): unique ids that are not phases, a support date after the
/// release, and no checkpoints, since a version has no belt exam.
fn check_versions(track: &Track, report: &mut Report) {
    let mut seen = BTreeSet::new();
    for version in &track.versions {
        let location = format!("tracks/{}/versions/{}", track.id, version.id);
        if !seen.insert(version.id.as_str()) {
            report.error(&location, format!("duplicate version id `{}`", version.id));
        }
        let looks_like_phase = version
            .id
            .strip_prefix('p')
            .is_some_and(|rest| !rest.is_empty() && rest.chars().all(|c| c.is_ascii_digit()));
        if looks_like_phase || RESERVED_VERSION_IDS.contains(&version.id.as_str()) {
            report.error(
                &location,
                format!(
                    "version id `{}` is taken by a phase or a workspace folder",
                    version.id
                ),
            );
        }
        if version
            .support_until
            .as_deref()
            .is_some_and(|until| until <= version.released.as_str())
        {
            report.error(&location, "support_until must come after released");
        }
        for node in &version.phase.nodes {
            if node.kind == NodeKind::Checkpoint {
                report.error(
                    node_location(track, &node.id),
                    "a version has no checkpoints: checkpoints close the phases of the track",
                );
            }
        }
    }
}

/// Career paths must point at real tracks, phases, skills and careers.
fn check_careers(catalog: &Catalog, report: &mut Report) {
    let mut ids = BTreeSet::new();
    for career in &catalog.careers {
        let location = format!("careers/{}.yaml", career.id);
        if !ids.insert(career.id.as_str()) {
            report.error(&location, format!("duplicate career id `{}`", career.id));
        }
        for stage in &career.stages {
            for requirement in &stage.requires {
                check_career_requirement(catalog, requirement, &location, &stage.id, report);
            }
        }
        for next in &career.next_paths {
            if catalog.career(next).is_none() {
                report.error(&location, format!("next path `{next}` is not a career"));
            }
        }
    }
}

fn check_career_requirement(
    catalog: &Catalog,
    requirement: &CareerRequirement,
    location: &str,
    stage: &str,
    report: &mut Report,
) {
    match requirement {
        CareerRequirement::TrackPhase { track, phase } => match catalog.track(track) {
            None => report.error(
                location,
                format!("stage `{stage}`: unknown track `{track}`"),
            ),
            Some(found) if !found.phases.iter().any(|p| p.id == *phase) => report.error(
                location,
                format!("stage `{stage}`: track `{track}` has no phase `{phase}`"),
            ),
            Some(_) => {}
        },
        CareerRequirement::Skill { skill, .. } => {
            if !catalog.skills.contains_key(skill) {
                report.error(
                    location,
                    format!("stage `{stage}`: unknown skill `{skill}`"),
                );
            }
        }
        CareerRequirement::AnyOf(options) => {
            for option in options {
                check_career_requirement(catalog, option, location, stage, report);
            }
        }
    }
}

fn track_location(track: &Track) -> String {
    format!("tracks/{}", track.id)
}

/// Stages by sidequest level: N1 is small, N2 and N3 medium, N4 large.
const STAGES_BY_LEVEL: [usize; 4] = [3, 4, 4, 5];

/// Sidequests (D030, D089): unlocked by `track:PN` requirements whose main track comes first
/// at the sidequest's own level or a later phase, and the others at most that level. Levels
/// say difficulty, not a quota (D089): a track may have several sidequests of one level.
fn check_sidequests(catalog: &Catalog, report: &mut Report) {
    for quest in &catalog.sidequests {
        let location = format!(
            "tracks/{}/sidequests/{}/sidequest.yaml",
            quest.track_id, quest.slug
        );
        if catalog.track(&quest.track_id).is_none() {
            report.error(&location, format!("unknown track `{}`", quest.track_id));
        }
        check_sidequest_requirements(catalog, quest, &location, report);
        for skill in &quest.skills {
            if !catalog.skills.contains_key(skill) {
                report.error(&location, format!("unknown skill `{skill}`"));
            }
        }
        let expected = STAGES_BY_LEVEL[usize::from(quest.level.clamp(1, 4)) - 1];
        if quest.stages.len() != expected {
            report.warning(
                &location,
                format!(
                    "a level {} sidequest should have {expected} stages, not {}",
                    quest.level,
                    quest.stages.len()
                ),
            );
        }
        check_stage_test_names(quest, &location, report);
        check_portfolio(quest, &location, report);
    }
    check_phase_coverage(catalog, report);
}

/// D093: only N3 and N4 sidequests are portfolio projects, and the pitch is one short sentence.
fn check_portfolio(quest: &dojo_core::Sidequest, location: &str, report: &mut Report) {
    let Some(portfolio) = &quest.portfolio else {
        return;
    };
    if quest.level < 3 {
        report.error(
            location,
            format!(
                "a level {} sidequest cannot be a portfolio project (D093: N3 and N4 only)",
                quest.level
            ),
        );
    }
    let pitch = portfolio.pitch.trim();
    if pitch.is_empty() || pitch.chars().count() > PORTFOLIO_PITCH_MAX {
        report.error(
            location,
            format!(
                "the portfolio pitch must be one sentence of 1 to {PORTFOLIO_PITCH_MAX} characters"
            ),
        );
    }
    if portfolio.run.trim().is_empty() {
        report.error(location, "the portfolio needs a `run` command");
    }
}

/// The longest portfolio pitch, in characters (D093).
const PORTFOLIO_PITCH_MAX: usize = 120;

/// D089: every phase from P1 on has at least one sidequest whose main requirement is that
/// phase, so each stretch of the track ends in a project.
fn check_phase_coverage(catalog: &Catalog, report: &mut Report) {
    for track in &catalog.tracks {
        let covered: BTreeSet<u8> = catalog
            .sidequests_of(&track.id)
            .iter()
            .filter_map(|quest| quest.requires.first())
            .filter(|main| main.track == track.id)
            .map(|main| main.milestone.level())
            .collect();
        for phase in &track.phases {
            let Some(number) = phase
                .id
                .strip_prefix('p')
                .and_then(|n| n.parse::<u8>().ok())
            else {
                continue;
            };
            if number == 0 || phase.nodes.is_empty() || covered.contains(&number) {
                continue;
            }
            report.warning(
                format!("tracks/{}/sidequests", track.id),
                format!("phase P{number} has no sidequest (D089: at least one per phase from P1)"),
            );
        }
    }
}

fn check_sidequest_requirements(
    catalog: &Catalog,
    quest: &dojo_core::Sidequest,
    location: &str,
    report: &mut Report,
) {
    match quest.requires.first() {
        // With N phases (D046) a track may have more phases than sidequest levels, so the main
        // track may be asked at the sidequest's level or at a later phase.
        Some(main) if main.track == quest.track_id && main.milestone.level() >= quest.level => {}
        _ => report.error(
            location,
            format!(
                "the first requirement must be `{}:P{}` or a later phase (the main track at the sidequest's level or above)",
                quest.track_id, quest.level
            ),
        ),
    }
    let mut tracks = BTreeSet::new();
    for requirement in &quest.requires {
        if !tracks.insert(requirement.track.as_str()) {
            report.error(
                location,
                format!("track `{}` is required twice", requirement.track),
            );
        }
        let Some(track) = catalog.track(&requirement.track) else {
            report.error(
                location,
                format!("requirement `{requirement}`: unknown track"),
            );
            continue;
        };
        if requirement.track != quest.track_id && requirement.milestone.level() > quest.level {
            report.error(
                location,
                format!(
                    "requirement `{requirement}` is above the sidequest's level {}",
                    quest.level
                ),
            );
        }
        if requirement.evidence(track).is_empty() {
            report.error(
                location,
                format!("requirement `{requirement}`: the track has no node for it"),
            );
        }
    }
}

/// Stages checked in the same image run their tests together, so two stages must not
/// ship a test file with the same path.
fn check_stage_test_names(quest: &dojo_core::Sidequest, location: &str, report: &mut Report) {
    let mut seen: BTreeMap<(String, std::path::PathBuf), &str> = BTreeMap::new();
    for stage in &quest.stages {
        for file in relative_files(&stage.kata.tests_dir) {
            let key = (stage.kata.runner.image.clone(), file.clone());
            if let Some(other) = seen.insert(key, &stage.slug) {
                report.error(
                    location,
                    format!(
                        "stages `{other}` and `{}` both have tests/{}",
                        stage.slug,
                        file.display()
                    ),
                );
            }
        }
    }
}

fn relative_files(dir: &std::path::Path) -> Vec<std::path::PathBuf> {
    let mut files = Vec::new();
    let mut pending = vec![dir.to_path_buf()];
    while let Some(current) = pending.pop() {
        let Ok(entries) = std::fs::read_dir(&current) else {
            continue;
        };
        for entry in entries.flatten() {
            let path = entry.path();
            if path.is_dir() {
                pending.push(path);
            } else if let Ok(relative) = path.strip_prefix(dir) {
                files.push(relative.to_path_buf());
            }
        }
    }
    files.sort();
    files
}

fn node_location(track: &Track, node_id: &str) -> String {
    format!("tracks/{}/{node_id}", track.id)
}

fn check_unique_tracks(catalog: &Catalog, report: &mut Report) {
    let mut seen = BTreeSet::new();
    for track in &catalog.tracks {
        if !seen.insert(&track.id) {
            report.error(
                track_location(track),
                format!("duplicate track id `{}`", track.id),
            );
        }
    }
}

fn check_unique_nodes(catalog: &Catalog, report: &mut Report) {
    let mut seen = BTreeSet::new();
    for track in &catalog.tracks {
        for node in track.all_nodes() {
            if !seen.insert(&node.id) {
                report.error(node_location(track, &node.id), "duplicate node id");
            }
        }
    }
}

fn check_skill_mappings(catalog: &Catalog, report: &mut Report) {
    for skill in catalog.skills.values() {
        for target in &skill.maps_to {
            if !catalog.skills.contains_key(target) {
                report.error(
                    format!("skills/{}", skill.id),
                    format!("maps_to unknown skill `{target}`"),
                );
            }
        }
    }
}

fn check_phases(track: &Track, report: &mut Report) {
    for (expected_order, phase) in track.phases.iter().enumerate() {
        if usize::from(phase.order) != expected_order {
            report.error(
                track_location(track),
                format!("phases must be listed in order from p0; found `{}` at position {expected_order}", phase.id),
            );
        }
    }
}

fn check_belts(track: &Track, report: &mut Report) {
    if track
        .belts
        .first()
        .is_some_and(|belt| belt.required_xp != 0)
    {
        report.error(track_location(track), "the first belt must require 0 XP");
    }
    let ascending = track
        .belts
        .windows(2)
        .all(|pair| pair[0].required_xp < pair[1].required_xp);
    if !ascending {
        report.error(
            track_location(track),
            "belts must be sorted by strictly increasing required_xp",
        );
    }
}

fn check_prerequisites(track: &Track, report: &mut Report) {
    let phase_by_node: HashMap<&str, u8> = track
        .phases
        .iter()
        .flat_map(|phase| {
            phase
                .nodes
                .iter()
                .map(move |node| (node.id.as_str(), phase.order))
        })
        .collect();

    let version_nodes: BTreeSet<&str> = track
        .versions
        .iter()
        .flat_map(|version| version.phase.nodes.iter().map(|node| node.id.as_str()))
        .collect();
    for phase in &track.phases {
        for node in &phase.nodes {
            for prerequisite in &node.prerequisites {
                match phase_by_node.get(prerequisite.as_str()) {
                    // The phases never wait for a version (D091).
                    None if version_nodes.contains(prerequisite.as_str()) => report.error(
                        node_location(track, &node.id),
                        format!("prerequisite `{prerequisite}` is in a version folder; phases may not depend on versions"),
                    ),
                    None => report.error(
                        node_location(track, &node.id),
                        format!("prerequisite `{prerequisite}` does not exist in this track"),
                    ),
                    Some(&required_phase) if required_phase > phase.order => report.error(
                        node_location(track, &node.id),
                        format!("prerequisite `{prerequisite}` is in a later phase"),
                    ),
                    Some(_) => {}
                }
            }
        }
    }
}

/// A version node may build on any node of the track, its phases or its versions.
fn check_version_prerequisites(track: &Track, report: &mut Report) {
    for version in &track.versions {
        for node in &version.phase.nodes {
            for prerequisite in &node.prerequisites {
                if track.node(prerequisite).is_none() {
                    report.error(
                        node_location(track, &node.id),
                        format!("prerequisite `{prerequisite}` does not exist in this track"),
                    );
                }
            }
        }
    }
}

fn check_prerequisite_cycles(track: &Track, report: &mut Report) {
    let graph: BTreeMap<&str, Vec<&str>> = track
        .all_nodes()
        .map(|node| {
            (
                node.id.as_str(),
                node.prerequisites.iter().map(String::as_str).collect(),
            )
        })
        .collect();
    let mut state: HashMap<&str, Visit> = HashMap::new();
    for &start in graph.keys() {
        if let Some(cycle_node) = find_cycle(start, &graph, &mut state) {
            report.error(
                node_location(track, cycle_node),
                "prerequisites form a cycle",
            );
            return;
        }
    }
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Visit {
    InProgress,
    Done,
}

/// Depth-first search; returns a node that closes a cycle, if any.
fn find_cycle<'a>(
    node: &'a str,
    graph: &BTreeMap<&'a str, Vec<&'a str>>,
    state: &mut HashMap<&'a str, Visit>,
) -> Option<&'a str> {
    match state.get(node) {
        Some(Visit::Done) => return None,
        Some(Visit::InProgress) => return Some(node),
        None => {}
    }
    state.insert(node, Visit::InProgress);
    for &next in graph.get(node).into_iter().flatten() {
        if let Some(found) = find_cycle(next, graph, state) {
            return Some(found);
        }
    }
    state.insert(node, Visit::Done);
    None
}

fn check_node_skills(track: &Track, catalog: &Catalog, report: &mut Report) {
    for node in track.all_nodes() {
        for skill in node.skills() {
            if !catalog.skills.contains_key(skill) {
                report.error(
                    node_location(track, &node.id),
                    format!("unknown skill `{skill}`"),
                );
            }
        }
        // Practice targets the node's own skills, so a stuck learner drills what the
        // node teaches.
        let own: Vec<&str> = node.skills().collect();
        for remedial in &node.remedial {
            for skill in &remedial.skills {
                if !catalog.skills.contains_key(skill) {
                    report.error(
                        node_location(track, &node.id),
                        format!("remedial `{}`: unknown skill `{skill}`", remedial.slug),
                    );
                } else if !own.contains(&skill.as_str()) {
                    report.warning(
                        node_location(track, &node.id),
                        format!(
                            "remedial `{}`: skill `{skill}` is not one of the node's skills",
                            remedial.slug
                        ),
                    );
                }
            }
        }
    }
}

/// Interview questions must have unique ids and point at real skills.
fn check_interview(track: &Track, catalog: &Catalog, report: &mut Report) {
    let Some(bank) = &track.interview else {
        return;
    };
    let location = format!("tracks/{}/interview.yaml", track.id);
    let mut seen = std::collections::HashSet::new();
    for question in &bank.questions {
        if !seen.insert(question.id.as_str()) {
            report.error(
                &location,
                format!("duplicate interview question id `{}`", question.id),
            );
        }
        for skill in &question.skills {
            if !catalog.skills.contains_key(skill) {
                report.error(
                    &location,
                    format!("question `{}` uses unknown skill `{skill}`", question.id),
                );
            }
        }
    }
}

/// The placement test must point at real phases and skills and have enough questions.
fn check_placement(track: &Track, catalog: &Catalog, report: &mut Report) {
    let Some(config) = &track.placement else {
        return;
    };
    let location = format!("tracks/{}/placement.yaml", track.id);
    let has_phase = |id: &str| track.phases.iter().any(|phase| phase.id == id);
    for option in &config.entry_options {
        if !has_phase(&option.start_phase) {
            report.error(
                &location,
                format!(
                    "entry option `{}` starts at unknown phase `{}`",
                    option.label, option.start_phase
                ),
            );
        }
    }
    if config.early_stop.wrong > config.early_stop.of {
        report.error(&location, "early_stop: wrong_in_first cannot exceed of");
    }
    let mut ids = BTreeSet::new();
    for item in &config.items {
        if !ids.insert(&item.question.id) {
            report.error(
                &location,
                format!("duplicate question id `{}`", item.question.id),
            );
        }
        if !config.phases.contains_key(&item.phase) {
            report.error(
                &location,
                format!(
                    "question `{}`: phase `{}` has no rule under phases",
                    item.question.id, item.phase
                ),
            );
        }
        for skill in &item.question.skills {
            if !catalog.skills.contains_key(skill) {
                report.error(
                    &location,
                    format!("question `{}`: unknown skill `{skill}`", item.question.id),
                );
            }
        }
    }
    for (phase, rule) in &config.phases {
        if !has_phase(phase) {
            report.error(&location, format!("rule for unknown phase `{phase}`"));
        }
        if rule.partial > rule.pass {
            report.error(
                &location,
                format!("phase `{phase}`: partial cannot exceed pass"),
            );
        }
        let available = config
            .items
            .iter()
            .filter(|item| item.phase == *phase)
            .count();
        if available < rule.items {
            report.warning(
                &location,
                format!(
                    "phase `{phase}` draws {} questions but has only {available}",
                    rule.items
                ),
            );
        }
        // Nodes of a partly known phase are skipped by the skills the test measured.
        let asked: BTreeSet<&str> = config
            .items
            .iter()
            .filter(|item| phase_number(&item.phase) <= phase_number(phase))
            .flat_map(|item| item.question.skills.iter().map(String::as_str))
            .collect();
        let phase_nodes = track
            .phases
            .iter()
            .filter(|p| p.id == *phase)
            .flat_map(|p| p.nodes.iter());
        for node in phase_nodes.filter(|node| node.kind != NodeKind::Checkpoint) {
            if !node.skills().any(|skill| asked.contains(skill)) {
                report.warning(
                    &location,
                    format!("phase `{phase}`: no question tests a skill of `{}`, so it is only skipped with the whole phase", node.id),
                );
            }
        }
    }
}

/// `p10` → 10, so phases compare by number and not as text (`p10` sorts before `p2`).
fn phase_number(phase_id: &str) -> u32 {
    phase_id
        .strip_prefix('p')
        .and_then(|number| number.parse().ok())
        .unwrap_or(u32::MAX)
}

/// Review cards are kept per question id, so two questions of a quiz may not share one.
fn check_unique_question_ids(track: &Track, report: &mut Report) {
    for node in track.all_nodes() {
        let Some(quiz) = &node.quiz else {
            continue;
        };
        let mut seen = BTreeSet::new();
        for question in &quiz.questions {
            if !seen.insert(question.id.as_str()) {
                report.error(
                    node_location(track, &node.id),
                    format!("duplicate question id `{}` in the quiz", question.id),
                );
            }
        }
    }
}

/// A checkpoint is a Belt Exam: a missed question sends back the nodes of its skills,
/// so every checkpoint question should name the skills it tests.
fn check_checkpoint_question_skills(track: &Track, catalog: &Catalog, report: &mut Report) {
    for node in track
        .nodes()
        .filter(|node| node.kind == NodeKind::Checkpoint)
    {
        let Some(quiz) = &node.quiz else {
            continue;
        };
        for question in &quiz.questions {
            if question.skills.is_empty() {
                report.warning(
                    node_location(track, &node.id),
                    format!("checkpoint question `{}` names no skills", question.id),
                );
            }
            for skill in &question.skills {
                if !catalog.skills.contains_key(skill) {
                    report.error(
                        node_location(track, &node.id),
                        format!("question `{}`: unknown skill `{skill}`", question.id),
                    );
                }
            }
        }
    }
}

/// Shuffling (D047) hides where the right option is, not how long it is. A right option much
/// longer than every wrong one can be picked without knowing the subject, so it is reported
/// for lesson and checkpoint quizzes and for the placement test.
fn check_answer_length_bias(track: &Track, report: &mut Report) {
    for node in track.nodes() {
        if let Some(quiz) = &node.quiz {
            report_giveaways(&node_location(track, &node.id), &quiz.questions, report);
        }
    }
    if let Some(config) = &track.placement {
        let questions: Vec<Question> = config
            .items
            .iter()
            .map(|item| item.question.clone())
            .collect();
        report_giveaways(
            &format!("tracks/{}/placement.yaml", track.id),
            &questions,
            report,
        );
    }
}

fn report_giveaways(location: &str, questions: &[Question], report: &mut Report) {
    let giveaways: Vec<&str> = questions
        .iter()
        .filter(|question| right_option_gives_itself_away(question))
        .map(|question| question.id.as_str())
        .collect();
    if !giveaways.is_empty() {
        report.warning(
            location,
            format!(
                "the right option is over {}% longer than every wrong one in {}: rewrite the options to similar lengths",
                ((GIVEAWAY_LENGTH_RATIO - 1.0) * 100.0).round(),
                giveaways.join(", ")
            ),
        );
    }
}

/// True when a single-choice question with three or more options has a right option at least
/// `GIVEAWAY_LENGTH_RATIO` times as long as its longest wrong option and at least
/// `GIVEAWAY_MIN_EXTRA_CHARS` characters longer.
fn right_option_gives_itself_away(question: &Question) -> bool {
    let QuestionKind::SingleChoice { options, answer } = &question.kind else {
        return false;
    };
    if options.len() < 3 {
        return false;
    }
    let Some(right) = options.get(*answer) else {
        return false;
    };
    let longest_wrong = options
        .iter()
        .enumerate()
        .filter(|(index, _)| index != answer)
        .map(|(_, option)| option.chars().count())
        .max()
        .unwrap_or(0);
    let right = right.chars().count();
    right as f64 >= longest_wrong as f64 * GIVEAWAY_LENGTH_RATIO
        && right >= longest_wrong + GIVEAWAY_MIN_EXTRA_CHARS
}

/// The quizzes and the placement test of a track, taken together, should not keep the right
/// answer at one position. Learners never notice, since options are shuffled (D047), so this
/// is only a note for whoever writes the next questions.
fn check_answer_positions(track: &Track, report: &mut Report) {
    let quizzes = track
        .all_nodes()
        .filter_map(|node| node.quiz.as_ref())
        .flat_map(|quiz| &quiz.questions);
    let placement = track
        .placement
        .iter()
        .flat_map(|config| config.items.iter().map(|item| &item.question));
    let answers = quizzes
        .chain(placement)
        .filter_map(|question| match &question.kind {
            QuestionKind::SingleChoice { options, answer } => Some((options.len(), *answer)),
            QuestionKind::Text { .. } => None,
        });
    report_same_position(&track_location(track), answers, report);
}

/// `answers` holds the number of options and the right index of each question. Questions with
/// two options are left out: half of them at one position is expected.
fn report_same_position(
    location: &str,
    answers: impl Iterator<Item = (usize, usize)>,
    report: &mut Report,
) {
    let mut by_position: BTreeMap<usize, usize> = BTreeMap::new();
    for (_, answer) in answers.filter(|(options, _)| *options >= 3) {
        *by_position.entry(answer).or_default() += 1;
    }
    let total: usize = by_position.values().sum();
    let Some((position, count)) = by_position.into_iter().max_by_key(|(_, count)| *count) else {
        return;
    };
    if total >= SAME_POSITION_MIN_QUESTIONS && count * 100 >= total * SAME_POSITION_PERCENT {
        report.note(
            location,
            format!(
                "{count} of {total} right answers are `answer: {position}`: vary the position in new questions"
            ),
        );
    }
}

/// A ready lesson (document and quiz written) should offer a written exercise for AI review.
fn check_lesson_exercises(track: &Track, report: &mut Report) {
    for node in track.all_nodes() {
        let ready_lesson =
            node.kind == NodeKind::Lesson && node.lesson.is_some() && node.quiz.is_some();
        if ready_lesson && node.exercise.is_none() {
            report.warning(
                node_location(track, &node.id),
                "lesson has no exercise: add one under `exercise` (task and criteria)",
            );
        }
    }
}

/// Every kata should offer the hint ladder, so a stuck learner is never left alone.
fn check_kata_hints(track: &Track, report: &mut Report) {
    for node in track.all_nodes() {
        if node.kata.as_ref().is_some_and(|kata| kata.hints.is_empty()) {
            report.warning(
                node_location(track, &node.id),
                "kata has no hints: add up to three under `kata.hints`",
            );
        }
    }
}

/// Pedagogical completeness: warnings while a track is a draft, errors once reviewed.
fn check_completeness(track: &Track, report: &mut Report) {
    let severity = match track.status {
        ContentStatus::Draft => Severity::Warning,
        ContentStatus::Reviewed => Severity::Error,
    };
    let location = track_location(track);

    for phase in &track.phases {
        let count = phase.nodes.len();
        if count == 0 {
            report.push(
                severity,
                &location,
                format!("phase `{}` has no nodes", phase.id),
            );
        } else if phase.order > 0 && !(MIN_NODES_PER_PHASE..=MAX_NODES_PER_PHASE).contains(&count) {
            report.push(
                severity,
                &location,
                format!(
                    "phase `{}` has {count} nodes; expected {MIN_NODES_PER_PHASE}–{MAX_NODES_PER_PHASE}",
                    phase.id
                ),
            );
        }
    }
    // Every phase from P1 on ends with its checkpoint, the last one being the final exam (D046).
    for phase in track.phases.iter().filter(|phase| phase.order > 0) {
        let last_is_checkpoint = phase.nodes.last().is_some_and(|node| {
            phase
                .checkpoint()
                .is_some_and(|checkpoint| checkpoint.id == node.id)
        });
        if !last_is_checkpoint {
            report.push(
                severity,
                &location,
                format!("phase `{}` must end with a checkpoint", phase.id),
            );
        }
    }
    let phase_nodes: Vec<&dojo_core::Node> = track.nodes().collect();
    check_nodes_completeness(track, &phase_nodes, severity, report);
    // A version folder may stay empty until its content is planned; its nodes follow
    // the version's own status.
    for version in &track.versions {
        let severity = match version.status {
            ContentStatus::Draft => Severity::Warning,
            ContentStatus::Reviewed => Severity::Error,
        };
        let nodes: Vec<&dojo_core::Node> = version.phase.nodes.iter().collect();
        check_nodes_completeness(track, &nodes, severity, report);
    }
}

fn check_nodes_completeness(
    track: &Track,
    nodes: &[&dojo_core::Node],
    severity: Severity,
    report: &mut Report,
) {
    for node in nodes.iter().filter(|node| node.lesson.is_none()) {
        report.push(
            severity,
            node_location(track, &node.id),
            "node has no lesson",
        );
    }
    for node in nodes.iter().filter(|node| node.under_construction()) {
        report.push(
            severity,
            node_location(track, &node.id),
            "learners see this node as under construction (a lesson needs its document and quiz, a kata its exercise, a checkpoint both)",
        );
    }
    for node in nodes {
        if let Some(quiz) = &node.quiz
            && quiz.questions.len() < MIN_QUIZ_QUESTIONS
        {
            report.push(
                severity,
                node_location(track, &node.id),
                format!(
                    "quiz has {} questions; expected at least {MIN_QUIZ_QUESTIONS}",
                    quiz.questions.len()
                ),
            );
        }
    }
}

/// Exams need unique ids, questions in declared domains and a bank big enough for one exam
/// with a few questions to spare in every domain.
fn check_exams(catalog: &Catalog, report: &mut Report) {
    let mut seen = std::collections::BTreeSet::new();
    for exam in &catalog.exams {
        let location = format!("exams/{}.yaml", exam.id);
        for track in exam.tracks.iter().filter(|id| catalog.track(id).is_none()) {
            report.error(
                &location,
                format!("`tracks` names an unknown track `{track}`"),
            );
        }
        if !seen.insert(exam.id.clone()) {
            report.error(&location, format!("duplicate exam id `{}`", exam.id));
        }
        let answers = exam.questions.iter().map(|q| (q.options.len(), q.answer));
        report_same_position(&location, answers, report);
        let mut ids = std::collections::BTreeSet::new();
        for question in &exam.questions {
            if !ids.insert(question.id.as_str()) {
                report.error(
                    &location,
                    format!("duplicate question id `{}`", question.id),
                );
            }
            if !exam.domains.iter().any(|d| d.name == question.domain) {
                report.error(
                    &location,
                    format!(
                        "question `{}` is in an unknown domain `{}`",
                        question.id, question.domain
                    ),
                );
            }
            if question.answer >= question.options.len() {
                report.error(
                    &location,
                    format!(
                        "question `{}`: answer {} is out of range ({} options, counted from 0)",
                        question.id,
                        question.answer,
                        question.options.len()
                    ),
                );
            }
            let mut options = question.options.clone();
            options.sort();
            options.dedup();
            if options.len() != question.options.len() {
                report.error(
                    &location,
                    format!("question `{}` repeats an option", question.id),
                );
            }
        }
        if exam.questions.len() < exam.questions_per_exam {
            report.error(
                &location,
                format!(
                    "{} questions in the bank, but an exam draws {}",
                    exam.questions.len(),
                    exam.questions_per_exam
                ),
            );
        }
    }
}
