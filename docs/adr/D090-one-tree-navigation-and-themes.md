# D090 One-tree navigation, tabs and colour themes

- **Status:** accepted
- **Date:** 2026-12-19
- **Area:** platform

## Context

With 30 tracks, six phases each, sidequests, mock exams, interviews and placement tests, the terminal app had grown one footer of 15 letter keys and a tree that showed every node of a track at once. Every completed lesson read "+0 XP" once its XP was spent, the kata steps printed the full Windows path of the workspace, the track selector listed 30 tracks in one flat list, and the mock exams ([D085](D085-certification-mock-exams.md), [D088](D088-which-certifications-get-a-mock-exam.md)) were reachable only from a key nobody saw. The maintainer compared three layouts in an interactive mockup on 2026-12-18 and 2026-12-19.

## Decision

- **One tree per track.** Phases fold. Only the phase with the learner's next node starts open, with the cursor on that node. → and ← open and close a phase or a section; Enter opens a lesson or kata, folds a header, or starts a section.
- **Sections below the phases,** after a divider, in a fixed order, folded: Sidequests (with badges earned), Practice exams, Interview prep, Placement test. A sidequest whose requirements name another track also shows in that track, marked ↗ with the track it belongs to.
- **Exams name their tracks.** An exam manifest has an optional `tracks` list. Each exam is in the global Exams tab and in the tree of every track it names. The validator rejects an unknown track id.
- **Tabs at the top:** 1 Track, 2 Review, 3 Exams, 4 Career, 5 / Search, `,` Settings. The Review tab is one list of what is due today across every track; Enter reviews that track. The second line shows where the cursor is and the belt bar.
- **Contextual footer.** It lists the keys that act on the selected row, then `[?] All keys`, `[M] Tracks` and `[Esc] Quit`. `?` opens the full key list. Every old letter key keeps working.
- **Type icons** in a fixed-width column: 📖 lesson, 🥋 kata, 📋 checkpoint, 🏆 Belt Exam. A completed node shows the XP it gave, or nothing when it gave none.
- **Track selector** grouped by the target career's tracks first, then by category; Tab keeps only the tracks with progress.
- **Colour themes** in Settings: Dojo night (default, the terminal's own colours), Dojo day, Bamboo, Sakura, High contrast. The theme repaints the finished frame, so no screen knows about it. "Simple icons" swaps the emoji for one-column symbols (≡ λ ▣ ★); High contrast turns it on. Theme and icons are saved in the profile.
- **Folders (W2).** The workspace keeps `<track>/<phase>/<kata>` ([D012](D012-solutions-in-a-separate-git-workspace.md)). The app shows a kata folder as `~ws/<track>/<phase>/<kata>`. `dojo.code-workspace` adds one VS Code root per phase the learner has started, in catalogue order, between Solutions and Lessons ([D014](D014-vs-code-workspace-with-two-roots.md)).
- **Language tracks** are named by the language alone: Java, Python and C++ instead of "Modern Java", "Modern Python" and "Modern C++ (C++20/23)". Each language that has LTS releases will get a subfolder per LTS version; that content is planned later and is not part of this record's implementation.

## Consequences

- A learner sees one phase at a time, and the keys for the row in front of them.
- Tests select a node with `TrackTree::select_node`, which opens its phase, instead of walking the cursor.
- Themes other than Dojo night need a terminal with true colour. Windows Terminal has it; the legacy console does not.
- Emoji take two columns; terminals that draw them as one need "Simple icons".
- Adding an exam means listing its tracks; leaving `tracks` empty keeps it only in the Exams tab.

## Alternatives considered

- Two panes, a track list beside the tree: needs a wide terminal and repeats the selector.
- Tabs for every part of a track (Nodes, Sidequests, Exams): hides the sidequests and exams of the track behind a key, the problem this record fixes.
- Moving the workspace to one folder per phase with a different layout (W1): breaks every learner's existing repository and git history for a display change.
- Per-screen theme styles: every screen would need to know the theme; repainting the frame keeps it in one place.
