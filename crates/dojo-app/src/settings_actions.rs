//! The global screens of the top bar (D090): settings (`,`), the review list across
//! tracks, and the key list (`?`). Digits 1 to 5 jump between the bar's tabs.

use crate::app::{App, Screen};
use crate::theme::THEMES;

/// What a row of the settings screen changes.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SettingsRow {
    Theme(usize),
    SimpleIcons,
    Bridge,
    Editor,
    Workspace,
}

pub fn settings_rows() -> Vec<SettingsRow> {
    (0..THEMES.len())
        .map(SettingsRow::Theme)
        .chain([
            SettingsRow::SimpleIcons,
            SettingsRow::Bridge,
            SettingsRow::Editor,
            SettingsRow::Workspace,
        ])
        .collect()
}

/// A tab of the top bar.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Tab {
    Track,
    Review,
    Exams,
    Career,
    Search,
    Settings,
}

impl App {
    /// The tab the screen on show belongs to.
    pub fn current_tab(&self) -> Tab {
        match self.screen {
            Screen::Reviews => Tab::Review,
            Screen::Exam => Tab::Exams,
            Screen::Career => Tab::Career,
            Screen::TopicStudy => Tab::Search,
            Screen::Settings | Screen::BridgePicker => Tab::Settings,
            _ => Tab::Track,
        }
    }

    /// 1 to 5 and `,` on the track view.
    pub fn open_tab(&mut self, tab: Tab) {
        match tab {
            Tab::Track => self.screen = Screen::TrackView,
            Tab::Review => self.open_reviews(),
            Tab::Exams => self.open_exam(),
            Tab::Career => self.open_careers(),
            Tab::Search => self.open_topic_study(),
            Tab::Settings => self.open_settings(),
        }
    }

    // ---- settings -----------------------------------------------------------

    pub fn open_settings(&mut self) {
        let theme = &self.profile.settings.theme;
        self.settings_cursor = THEMES
            .iter()
            .position(|candidate| candidate.id == theme)
            .unwrap_or(0);
        self.screen = Screen::Settings;
        self.status_message = None;
    }

    pub fn close_settings(&mut self) {
        self.screen = Screen::TrackView;
    }

    pub fn settings_down(&mut self) {
        self.settings_cursor = (self.settings_cursor + 1) % settings_rows().len();
    }

    pub fn settings_up(&mut self) {
        let count = settings_rows().len();
        self.settings_cursor = (self.settings_cursor + count - 1) % count;
    }

    /// Enter: uses the theme, switches the icons, or opens the bridge picker.
    pub fn settings_enter(&mut self) {
        match settings_rows()[self.settings_cursor] {
            SettingsRow::Theme(index) => {
                let theme = &THEMES[index];
                self.profile.settings.theme = theme.id.to_string();
                self.save_settings();
                self.status_message = Some(format!("🎨 Theme: {}.", theme.name));
            }
            SettingsRow::SimpleIcons => {
                let settings = &mut self.profile.settings;
                settings.simple_icons = !settings.simple_icons;
                let on = settings.simple_icons;
                self.save_settings();
                self.status_message = Some(if on {
                    "Tree icons: one-column symbols.".to_string()
                } else {
                    "Tree icons: emoji.".to_string()
                });
            }
            SettingsRow::Bridge => self.open_bridge_picker(),
            SettingsRow::Editor | SettingsRow::Workspace => {
                self.status_message =
                    Some("Change it in config.toml next to the dojo, then restart it.".to_string());
            }
        }
    }

    /// The tree uses one-column symbols: the learner asked for them or the theme does.
    pub fn simple_icons(&self) -> bool {
        self.profile.settings.simple_icons
            || crate::theme::theme(&self.profile.settings.theme).simple_icons
    }

    // ---- reviews across tracks ----------------------------------------------

    /// Tracks with questions due today and how many, in catalogue order.
    pub fn due_by_track(&self) -> Vec<(usize, usize)> {
        let today = Self::today();
        self.catalog
            .tracks
            .iter()
            .enumerate()
            .map(|(index, track)| (index, self.profile.due_reviews(track, today).len()))
            .filter(|(_, due)| *due > 0)
            .collect()
    }

    pub fn open_reviews(&mut self) {
        let due = self.due_by_track();
        self.reviews_cursor = due
            .iter()
            .position(|(index, _)| *index == self.active_track_index())
            .unwrap_or(0);
        self.screen = Screen::Reviews;
        self.status_message = None;
    }

    pub fn close_reviews(&mut self) {
        self.screen = Screen::TrackView;
    }

    pub fn reviews_down(&mut self) {
        let count = self.due_by_track().len().max(1);
        self.reviews_cursor = (self.reviews_cursor + 1) % count;
    }

    pub fn reviews_up(&mut self) {
        let count = self.due_by_track().len().max(1);
        self.reviews_cursor = (self.reviews_cursor + count - 1) % count;
    }

    /// Enter: reviews the highlighted track's questions (that track becomes active).
    pub fn reviews_enter(&mut self) {
        let Some((index, _)) = self.due_by_track().get(self.reviews_cursor).copied() else {
            self.screen = Screen::TrackView;
            return;
        };
        if index != self.active_track_index() {
            self.selector_cursor = index;
            self.confirm_selection();
        }
        self.screen = Screen::TrackView;
        self.start_review();
    }

    // ---- key list -----------------------------------------------------------

    pub fn open_help(&mut self) {
        self.screen = Screen::Help;
        self.detail_scroll = 0;
    }

    pub fn close_help(&mut self) {
        self.screen = Screen::TrackView;
    }
}
