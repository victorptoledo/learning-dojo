use dojo_core::{Node, Phase, Track};

/// A part of the track shown below its phases (D090).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Section {
    /// The version folders of the track (D091), each one folding like a phase.
    Versions,
    /// The track's sidequests, one row each.
    Sidequests,
    /// Mock exams related to the track, one row each.
    Exams,
    /// The mock interview of the track: one row that opens it.
    Interview,
    /// The placement test: one row, shown while the learner can take it.
    Placement,
}

impl Section {
    /// Sections that list items open and close; the others act when chosen.
    pub fn has_items(self) -> bool {
        matches!(
            self,
            Section::Versions | Section::Sidequests | Section::Exams
        )
    }
}

/// One line of the track tree.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TreeRow {
    /// A phase header, or a version header when `phase` is past the track's phases
    /// (`Track::phase_at` numbering); version headers show inside the Versions section.
    Phase {
        phase: usize,
    },
    Node {
        phase: usize,
        node: usize,
    },
    /// The line between the phases and the sections; the cursor skips it.
    Divider,
    Section(Section),
    /// Item `index` of a section with items (a sidequest, an exam).
    Item {
        section: Section,
        index: usize,
    },
}

/// What the track has besides its phases, in the order the tree shows it.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub struct Extras {
    pub sidequests: usize,
    pub exams: usize,
    pub interview: bool,
    pub placement: bool,
}

/// Flattened, navigable tree of a track: phases that open and close, their nodes, then
/// the track's sections. Only the phase the learner is in starts open.
#[derive(Debug, Clone, Default)]
pub struct TrackTree {
    rows: Vec<TreeRow>,
    cursor: Option<usize>,
    open_phases: Vec<bool>,
    open_sections: Vec<Section>,
    /// Nodes of every phase, then of every version.
    node_counts: Vec<usize>,
    /// How many of `node_counts` are phases; the rest are versions.
    phase_count: usize,
    extras: Extras,
}

impl TrackTree {
    /// Every phase open and no sections: the whole track at once.
    #[cfg(test)]
    pub fn new(track: &Track) -> Self {
        let mut tree = Self::empty(track, Extras::default());
        tree.open_phases.fill(true);
        tree.rebuild();
        tree.cursor = tree.first_node_row();
        tree
    }

    /// The tree as the learner first sees it: only `open_phase` open, the cursor on
    /// `cursor_node` (or the open phase's header), then the sections of `extras`.
    pub fn for_learner(
        track: &Track,
        open_phase: Option<usize>,
        cursor_node: Option<&str>,
        extras: Extras,
    ) -> Self {
        let mut tree = Self::empty(track, extras);
        if let Some(open) = open_phase.and_then(|phase| tree.open_phases.get_mut(phase)) {
            *open = true;
        }
        tree.rebuild();
        tree.cursor = open_phase
            .and_then(|phase| tree.row_of(TreeRow::Phase { phase }))
            .or_else(|| tree.first_selectable());
        if let Some(node_id) = cursor_node {
            tree.select_node(track, node_id);
        }
        tree
    }

    fn empty(track: &Track, extras: Extras) -> Self {
        let node_counts: Vec<usize> = track.all_phases().map(|phase| phase.nodes.len()).collect();
        Self {
            rows: Vec::new(),
            cursor: None,
            open_phases: vec![false; node_counts.len()],
            open_sections: Vec::new(),
            node_counts,
            phase_count: track.phases.len(),
            extras,
        }
    }

    fn rebuild(&mut self) {
        let mut rows = Vec::new();
        for phase in 0..self.phase_count {
            self.push_phase(&mut rows, phase);
        }
        let versions = self.node_counts.len() - self.phase_count;
        let sections = [
            (Section::Versions, 0, versions > 0),
            (
                Section::Sidequests,
                self.extras.sidequests,
                self.extras.sidequests > 0,
            ),
            (Section::Exams, self.extras.exams, self.extras.exams > 0),
            (Section::Interview, 0, self.extras.interview),
            (Section::Placement, 0, self.extras.placement),
        ];
        let mut divider = false;
        for (section, items, shown) in sections {
            if !shown {
                continue;
            }
            if !divider {
                rows.push(TreeRow::Divider);
                divider = true;
            }
            rows.push(TreeRow::Section(section));
            if !self.open_sections.contains(&section) {
                continue;
            }
            if section == Section::Versions {
                for phase in self.phase_count..self.node_counts.len() {
                    self.push_phase(&mut rows, phase);
                }
            } else {
                rows.extend((0..items).map(|index| TreeRow::Item { section, index }));
            }
        }
        self.rows = rows;
    }

    fn push_phase(&self, rows: &mut Vec<TreeRow>, phase: usize) {
        rows.push(TreeRow::Phase { phase });
        if self.open_phases[phase] {
            rows.extend((0..self.node_counts[phase]).map(|node| TreeRow::Node { phase, node }));
        }
    }

    /// True for a header or node index that belongs to a version, not a phase.
    pub fn is_version(&self, phase: usize) -> bool {
        phase >= self.phase_count
    }

    /// New sections (a sidequest or the placement test appearing or going), keeping
    /// what is open and the cursor's row when it is still shown.
    pub fn set_extras(&mut self, extras: Extras) {
        if extras == self.extras {
            return;
        }
        let current = self.current();
        self.extras = extras;
        self.rebuild();
        self.cursor = current
            .and_then(|row| self.row_of(row))
            .or_else(|| self.first_selectable());
    }

    pub fn rows(&self) -> &[TreeRow] {
        &self.rows
    }

    pub fn cursor(&self) -> Option<usize> {
        self.cursor
    }

    /// The row under the cursor.
    pub fn current(&self) -> Option<TreeRow> {
        self.rows.get(self.cursor?).copied()
    }

    pub fn is_phase_open(&self, phase: usize) -> bool {
        self.open_phases.get(phase).copied().unwrap_or(false)
    }

    pub fn is_section_open(&self, section: Section) -> bool {
        self.open_sections.contains(&section)
    }

    /// The node under the cursor, with its phase or version phase; `None` on any
    /// other row.
    pub fn selected<'a>(&self, track: &'a Track) -> Option<(&'a Phase, &'a Node)> {
        match self.current()? {
            TreeRow::Node { phase, node } => {
                let phase = track.phase_at(phase)?;
                Some((phase, phase.nodes.get(node)?))
            }
            _ => None,
        }
    }

    /// The phase or version whose header is under the cursor.
    pub fn selected_phase<'a>(&self, track: &'a Track) -> Option<&'a Phase> {
        match self.current()? {
            TreeRow::Phase { phase } => track.phase_at(phase),
            _ => None,
        }
    }

    /// Opens the node's phase (or version, and the Versions section) and puts the
    /// cursor on `node_id`; false when the track has no such node.
    pub fn select_node(&mut self, track: &Track, node_id: &str) -> bool {
        let found = track.all_phases().enumerate().find_map(|(phase, p)| {
            p.nodes
                .iter()
                .position(|node| node.id == node_id)
                .map(|node| (phase, node))
        });
        let Some((phase, node)) = found else {
            return false;
        };
        if let Some(open) = self.open_phases.get_mut(phase) {
            *open = true;
        }
        if self.is_version(phase) && !self.open_sections.contains(&Section::Versions) {
            self.open_sections.push(Section::Versions);
        }
        self.rebuild();
        self.cursor = self.row_of(TreeRow::Node { phase, node });
        self.cursor.is_some()
    }

    /// Right: opens the phase or section under the cursor.
    pub fn expand(&mut self) {
        self.set_open(Some(true));
    }

    /// Left: closes the phase or section under the cursor, or the one the cursor is
    /// inside, and moves the cursor to its header.
    pub fn collapse(&mut self) {
        match self.current() {
            Some(TreeRow::Node { phase, .. }) => {
                self.cursor = self.row_of(TreeRow::Phase { phase });
            }
            // A closed version header: ← goes up to the Versions section.
            Some(TreeRow::Phase { phase })
                if self.is_version(phase) && !self.open_phases[phase] =>
            {
                self.cursor = self.row_of(TreeRow::Section(Section::Versions));
            }
            Some(TreeRow::Item { section, .. }) => {
                self.cursor = self.row_of(TreeRow::Section(section));
            }
            _ => {}
        }
        self.set_open(Some(false));
    }

    /// Enter on a header: opens it when closed, closes it when open. False when the
    /// cursor is not on a phase or a section with items.
    pub fn toggle(&mut self) -> bool {
        self.set_open(None)
    }

    fn set_open(&mut self, wanted: Option<bool>) -> bool {
        let Some(row) = self.current() else {
            return false;
        };
        match row {
            TreeRow::Phase { phase } => {
                let open = &mut self.open_phases[phase];
                *open = wanted.unwrap_or(!*open);
            }
            TreeRow::Section(section) if section.has_items() => {
                let open = wanted.unwrap_or(!self.open_sections.contains(&section));
                self.open_sections.retain(|other| *other != section);
                if open {
                    self.open_sections.push(section);
                }
            }
            _ => return false,
        }
        self.rebuild();
        self.cursor = self.row_of(row);
        true
    }

    pub fn move_down(&mut self) {
        self.move_by(1);
    }

    pub fn move_up(&mut self) {
        self.move_by(-1);
    }

    /// Moves to the next row in `direction` that the cursor may rest on, wrapping around.
    fn move_by(&mut self, direction: isize) {
        let Some(start) = self.cursor else { return };
        let len = self.rows.len() as isize;
        let mut index = start as isize;
        for _ in 0..len {
            index = (index + direction).rem_euclid(len);
            if self.rows[index as usize] != TreeRow::Divider {
                self.cursor = Some(index as usize);
                return;
            }
        }
    }

    fn row_of(&self, row: TreeRow) -> Option<usize> {
        self.rows.iter().position(|candidate| *candidate == row)
    }

    #[cfg(test)]
    fn first_node_row(&self) -> Option<usize> {
        self.rows
            .iter()
            .position(|row| matches!(row, TreeRow::Node { .. }))
            .or_else(|| self.first_selectable())
    }

    fn first_selectable(&self) -> Option<usize> {
        self.rows.iter().position(|row| *row != TreeRow::Divider)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use dojo_core::{Archetype, ContentStatus, NodeKind};
    use std::collections::BTreeMap;

    fn node(id: &str) -> Node {
        Node {
            id: id.into(),
            legacy_id: None,
            kind: NodeKind::Lesson,
            status: ContentStatus::Draft,
            title: id.into(),
            summary: String::new(),
            objectives: vec![],
            prerequisites: vec![],
            difficulty: 1,
            estimated_minutes: 10,
            xp: 100,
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

    fn phase(id: &str, nodes: Vec<Node>) -> Phase {
        Phase {
            id: id.into(),
            order: 0,
            title: id.into(),
            goal: String::new(),
            nodes,
        }
    }

    fn track(phases: Vec<Phase>) -> Track {
        Track {
            id: "demo".into(),
            name: "Demo".into(),
            archetype: Archetype::Language,
            category: "Test".into(),
            icon: "🧪".into(),
            description: String::new(),
            status: ContentStatus::Draft,
            belts: vec![],
            phases,
            requirements: vec![],
            placement: None,
            interview: None,
            versions: vec![],
        }
    }

    fn demo() -> Track {
        track(vec![
            phase("p0", vec![]),
            phase("p1", vec![node("a"), node("b")]),
            phase("p2", vec![]),
            phase("p3", vec![node("c")]),
        ])
    }

    fn selected_id(tree: &TrackTree, track: &Track) -> String {
        tree.selected(track).unwrap().1.id.clone()
    }

    #[test]
    fn the_whole_track_tree_starts_on_the_first_node_and_wraps_around_its_rows() {
        let demo = demo();
        let mut tree = TrackTree::new(&demo);

        assert_eq!(selected_id(&tree, &demo), "a");
        tree.move_down();
        assert_eq!(selected_id(&tree, &demo), "b");
        tree.move_down();
        assert_eq!(tree.current(), Some(TreeRow::Phase { phase: 2 }));
        tree.move_down();
        tree.move_down();
        assert_eq!(selected_id(&tree, &demo), "c");
        tree.move_down();
        assert_eq!(
            tree.current(),
            Some(TreeRow::Phase { phase: 0 }),
            "wraps around"
        );
        tree.move_up();
        assert_eq!(selected_id(&tree, &demo), "c", "wraps backwards");
    }

    #[test]
    fn a_learner_tree_opens_only_the_current_phase() {
        let demo = demo();
        let tree = TrackTree::for_learner(&demo, Some(3), None, Extras::default());

        assert_eq!(
            tree.rows(),
            &[
                TreeRow::Phase { phase: 0 },
                TreeRow::Phase { phase: 1 },
                TreeRow::Phase { phase: 2 },
                TreeRow::Phase { phase: 3 },
                TreeRow::Node { phase: 3, node: 0 },
            ]
        );
        assert_eq!(tree.current(), Some(TreeRow::Phase { phase: 3 }));
    }

    #[test]
    fn phases_open_and_close_and_the_cursor_follows_their_header() {
        let demo = demo();
        let mut tree = TrackTree::for_learner(&demo, None, None, Extras::default());
        tree.move_down();
        assert_eq!(tree.current(), Some(TreeRow::Phase { phase: 1 }));

        tree.expand();
        tree.move_down();
        assert_eq!(selected_id(&tree, &demo), "a");

        tree.collapse();
        assert_eq!(tree.current(), Some(TreeRow::Phase { phase: 1 }));
        assert!(!tree.is_phase_open(1));
        assert!(tree.toggle());
        assert!(tree.is_phase_open(1));
    }

    #[test]
    fn selecting_a_node_opens_its_phase() {
        let demo = demo();
        let mut tree = TrackTree::for_learner(&demo, Some(1), None, Extras::default());

        assert!(tree.select_node(&demo, "c"));
        assert!(tree.is_phase_open(3));
        assert_eq!(selected_id(&tree, &demo), "c");
        assert!(!tree.select_node(&demo, "missing"));
    }

    #[test]
    fn sections_follow_a_divider_and_the_cursor_skips_it() {
        let demo = track(vec![phase("p0", vec![node("a")])]);
        let extras = Extras {
            sidequests: 2,
            exams: 0,
            interview: true,
            placement: false,
        };
        let mut tree = TrackTree::for_learner(&demo, Some(0), Some("a"), extras);

        tree.move_down();
        assert_eq!(tree.current(), Some(TreeRow::Section(Section::Sidequests)));
        assert!(tree.toggle());
        tree.move_down();
        assert_eq!(
            tree.current(),
            Some(TreeRow::Item {
                section: Section::Sidequests,
                index: 0
            })
        );
        tree.collapse();
        assert_eq!(tree.current(), Some(TreeRow::Section(Section::Sidequests)));
        tree.move_down();
        assert_eq!(tree.current(), Some(TreeRow::Section(Section::Interview)));
        assert!(!tree.toggle(), "the interview row has no items");
        assert!(!tree.rows().contains(&TreeRow::Section(Section::Exams)));
    }

    fn with_versions() -> Track {
        let mut demo = track(vec![phase("p0", vec![node("a")])]);
        demo.versions = ["java21", "java25"]
            .iter()
            .enumerate()
            .map(|(index, id)| dojo_core::TrackVersion {
                id: (*id).into(),
                name: (*id).into(),
                support: dojo_core::VersionSupport::Lts,
                released: format!("202{index}-09"),
                support_until: None,
                status: ContentStatus::Draft,
                phase: Phase {
                    order: dojo_core::VERSION_ORDER,
                    ..phase(id, if index == 0 { vec![node("v")] } else { vec![] })
                },
            })
            .collect();
        demo
    }

    #[test]
    fn versions_are_the_first_section_and_fold_like_phases() {
        let demo = with_versions();
        let extras = Extras {
            sidequests: 1,
            ..Extras::default()
        };
        let mut tree = TrackTree::for_learner(&demo, Some(0), Some("a"), extras);

        assert_eq!(
            tree.rows(),
            &[
                TreeRow::Phase { phase: 0 },
                TreeRow::Node { phase: 0, node: 0 },
                TreeRow::Divider,
                TreeRow::Section(Section::Versions),
                TreeRow::Section(Section::Sidequests),
            ]
        );
        tree.move_down();
        assert!(tree.toggle(), "the Versions section opens");
        tree.move_down();
        assert_eq!(tree.current(), Some(TreeRow::Phase { phase: 1 }));
        assert!(tree.is_version(1));
        assert_eq!(tree.selected_phase(&demo).unwrap().id, "java21");
        tree.expand();
        tree.move_down();
        assert_eq!(selected_id(&tree, &demo), "v");
        tree.collapse();
        assert_eq!(tree.current(), Some(TreeRow::Phase { phase: 1 }));
        tree.collapse();
        assert_eq!(
            tree.current(),
            Some(TreeRow::Section(Section::Versions)),
            "← on a closed version goes up to the section"
        );
    }

    #[test]
    fn selecting_a_version_node_opens_the_section_and_the_version() {
        let demo = with_versions();
        let mut tree = TrackTree::for_learner(&demo, Some(0), None, Extras::default());

        assert!(tree.select_node(&demo, "v"));
        assert!(tree.is_section_open(Section::Versions));
        assert!(tree.is_phase_open(1));
        assert_eq!(selected_id(&tree, &demo), "v");
        assert_eq!(tree.selected(&demo).unwrap().0.id, "java21");
    }

    #[test]
    fn track_without_rows_has_no_selection() {
        let empty = track(vec![]);
        let mut tree = TrackTree::new(&empty);

        tree.move_down();

        assert!(tree.cursor().is_none());
        assert!(tree.selected(&empty).is_none());
    }
}
