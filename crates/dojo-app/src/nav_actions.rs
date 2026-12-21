//! The track tree (D090): which phase starts open, the sections below the phases, and
//! what Enter, Left and Right do on each kind of row.

use crate::app::App;
use crate::tree::{Extras, Section, TrackTree, TreeRow};
use dojo_core::{Exam, Sidequest, Track};

impl App {
    /// The tree of track `index` as the learner first sees it: the phase they are in is
    /// open and the cursor is on its first node that is not done yet.
    pub(crate) fn learner_tree(&self, index: usize) -> TrackTree {
        let track = &self.catalog.tracks[index];
        let pending = |node: &&dojo_core::Node| {
            !self.profile.is_completed(&track.id, &node.id)
                && !self.profile.is_placed_out(&track.id, &node.id)
        };
        let open_phase = track
            .phases
            .iter()
            .position(|phase| phase.nodes.iter().any(|node| pending(&node)));
        let cursor_node = open_phase
            .and_then(|phase| track.phases[phase].nodes.iter().find(|node| pending(node)))
            .map(|node| node.id.clone());
        TrackTree::for_learner(
            track,
            open_phase,
            cursor_node.as_deref(),
            self.extras_of(track),
        )
    }

    fn extras_of(&self, track: &Track) -> Extras {
        Extras {
            sidequests: self.sidequests_for(&track.id).len(),
            exams: self.exams_for(&track.id).len(),
            interview: track.interview.is_some(),
            placement: self.profile.can_take_placement(track),
        }
    }

    /// After progress changes: a sidequest or the placement test may appear or go.
    pub(crate) fn refresh_tree_extras(&mut self) {
        let extras = self.extras_of(self.active_track());
        self.tree.set_extras(extras);
    }

    /// The sidequests a track's tree lists: its own, then those of other tracks that
    /// ask for one of its milestones, so a project spanning tracks shows in each.
    pub fn sidequests_for(&self, track_id: &str) -> Vec<&Sidequest> {
        let mut quests = self.catalog.sidequests_of(track_id);
        let mut others: Vec<&Sidequest> = self
            .catalog
            .sidequests
            .iter()
            .filter(|quest| {
                quest.track_id != track_id
                    && quest
                        .requires
                        .iter()
                        .any(|requirement| requirement.track == track_id)
            })
            .collect();
        others.sort_by_key(|quest| (quest.level, quest.title.clone()));
        quests.extend(others);
        quests
    }

    /// The mock exams whose `tracks` name this track.
    pub fn exams_for(&self, track_id: &str) -> Vec<&Exam> {
        self.catalog
            .exams
            .iter()
            .filter(|exam| exam.tracks.iter().any(|id| id == track_id))
            .collect()
    }

    /// U on a sidequest row: the optional publish kit of a finished portfolio sidequest.
    pub fn publish_tree_sidequest(&mut self) {
        if let Some(quest) = self.tree_sidequest().cloned() {
            self.publish_sidequest(&quest);
        }
    }

    /// The sidequest under the cursor, when the cursor is on one.
    pub fn tree_sidequest(&self) -> Option<&Sidequest> {
        match self.tree.current()? {
            TreeRow::Item {
                section: Section::Sidequests,
                index,
            } => self
                .sidequests_for(&self.active_track().id)
                .get(index)
                .copied(),
            _ => None,
        }
    }

    /// The exam under the cursor, when the cursor is on one.
    pub fn tree_exam(&self) -> Option<&Exam> {
        match self.tree.current()? {
            TreeRow::Item {
                section: Section::Exams,
                index,
            } => self.exams_for(&self.active_track().id).get(index).copied(),
            _ => None,
        }
    }

    /// Right: opens the phase or section under the cursor.
    pub fn expand_selected(&mut self) {
        self.tree.expand();
        self.detail_scroll = 0;
    }

    /// Left: closes the phase or section the cursor is in.
    pub fn collapse_selected(&mut self) {
        self.tree.collapse();
        self.detail_scroll = 0;
    }

    /// Enter: opens or closes a header, starts what a section row offers, and opens a
    /// node as before.
    pub fn enter_selected(&mut self) {
        let Some(row) = self.tree.current() else {
            return;
        };
        self.status_message = None;
        match row {
            TreeRow::Phase { .. }
            | TreeRow::Section(Section::Versions | Section::Sidequests | Section::Exams) => {
                self.tree.toggle();
            }
            TreeRow::Node { .. } => self.activate_selected(),
            TreeRow::Section(Section::Interview) => self.open_interview(),
            TreeRow::Section(Section::Placement) => self.start_placement(),
            TreeRow::Item {
                section: Section::Sidequests,
                ..
            } => {
                if self.point_sidequest_cursor() {
                    self.start_sidequest();
                }
            }
            TreeRow::Item {
                section: Section::Exams,
                ..
            } => {
                if let Some(id) = self.tree_exam().map(|exam| exam.id.clone()) {
                    self.open_exam_on(&id);
                }
            }
            TreeRow::Item { .. } | TreeRow::Divider => {}
        }
    }

    /// C: checks the kata, or the open stage of the sidequest under the cursor.
    pub fn check_current(&mut self) {
        if self.tree_sidequest().is_some() {
            if self.point_sidequest_cursor() {
                self.check_selected_sidequest();
            }
            return;
        }
        self.check_selected();
    }

    /// Points the sidequest screen's cursor at the sidequest under the tree's cursor, so
    /// the sidequest actions act on it.
    fn point_sidequest_cursor(&mut self) -> bool {
        let Some(id) = self.tree_sidequest().map(|quest| quest.id.clone()) else {
            return false;
        };
        match self
            .track_sidequests()
            .iter()
            .position(|quest| quest.id == id)
        {
            Some(index) => {
                self.sidequest_cursor = index;
                true
            }
            None => false,
        }
    }
}
