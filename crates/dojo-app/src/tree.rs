use dojo_core::{Node, Phase, Track};

/// A part of the track shown below its phases (D090).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Section {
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
        matches!(self, Section::Sidequests | Section::Exams)
    }
}

/// One line of the track tree.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TreeRow {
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
    node_counts: Vec<usize>,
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
        Self {
            rows: Vec::new(),
            cursor: None,
            open_phases: vec![false; track.phases.len()],
            open_sections: Vec::new(),
            node_counts: track.phases.iter().map(|phase| phase.nodes.len()).collect(),
            extras,
        }
    }

    fn rebuild(&mut self) {
        let mut rows = Vec::new();
        for (phase, open) in self.open_phases.iter().enumerate() {
            rows.push(TreeRow::Phase { phase });
            if *open {
                rows.extend((0..self.node_counts[phase]).map(|node| TreeRow::Node { phase, node }));
            }
        }
        let sections = [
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
            if self.open_sections.contains(&section) {
                rows.extend((0..items).map(|index| TreeRow::Item { section, index }));
            }
        }
        self.rows = rows;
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

    /// The node under the cursor; `None` on any other row.
    pub fn selected<'a>(&self, track: &'a Track) -> Option<(&'a Phase, &'a Node)> {
        match self.current()? {
            TreeRow::Node { phase, node } => {
                let phase = track.phases.get(phase)?;
                Some((phase, phase.nodes.get(node)?))
            }
            _ => None,
        }
    }

    /// The phase whose header is under the cursor.
    pub fn selected_phase<'a>(&self, track: &'a Track) -> Option<&'a Phase> {
        match self.current()? {
            TreeRow::Phase { phase } => track.phases.get(phase),
            _ => None,
        }
    }

    /// Opens the node's phase and puts the cursor on `node_id`; false when the track
    /// has no such node.
    pub fn select_node(&mut self, track: &Track, node_id: &str) -> bool {
        let found = track.phases.iter().enumerate().find_map(|(phase, p)| {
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

    #[test]
    fn track_without_rows_has_no_selection() {
        let empty = track(vec![]);
        let mut tree = TrackTree::new(&empty);

        tree.move_down();

        assert!(tree.cursor().is_none());
        assert!(tree.selected(&empty).is_none());
    }
}
