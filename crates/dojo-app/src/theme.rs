//! Colour themes (D090). The screens are drawn with the terminal's named colours; a
//! theme other than `night` repaints the finished frame with its own RGB colours, so no
//! screen needs to know which theme is on.

use ratatui::buffer::Buffer;
use ratatui::style::Color;

pub struct Theme {
    pub id: &'static str,
    pub name: &'static str,
    pub description: &'static str,
    /// `None` keeps the terminal's own colours.
    palette: Option<Palette>,
    /// The theme draws the tree with one-column symbols even when emoji are on.
    pub simple_icons: bool,
}

#[derive(Clone, Copy)]
struct Palette {
    background: Color,
    text: Color,
    dim: Color,
    selection: Color,
    cyan: Color,
    green: Color,
    yellow: Color,
    magenta: Color,
    red: Color,
    blue: Color,
}

const fn rgb(hex: u32) -> Color {
    Color::Rgb((hex >> 16) as u8, (hex >> 8) as u8, hex as u8)
}

pub const THEMES: &[Theme] = &[
    Theme {
        id: "night",
        name: "Dojo night",
        description: "The terminal's own colours, as the dojo always looked.",
        palette: None,
        simple_icons: false,
    },
    Theme {
        id: "day",
        name: "Dojo day",
        description: "Light background, for bright rooms and light terminals.",
        palette: Some(Palette {
            background: rgb(0xf7f6f2),
            text: rgb(0x1d2522),
            dim: rgb(0x6b7671),
            selection: rgb(0xdde3de),
            cyan: rgb(0x00727f),
            green: rgb(0x2f7d32),
            yellow: rgb(0x946200),
            magenta: rgb(0x8e3fa8),
            red: rgb(0xc0392b),
            blue: rgb(0x2457c5),
        }),
        simple_icons: false,
    },
    Theme {
        id: "bamboo",
        name: "Bamboo",
        description: "Dark green with soft contrast.",
        palette: Some(Palette {
            background: rgb(0x142019),
            text: rgb(0xdce8d5),
            dim: rgb(0x7f9585),
            selection: rgb(0x24382b),
            cyan: rgb(0x7fd6b0),
            green: rgb(0xa6dc6e),
            yellow: rgb(0xe6cf73),
            magenta: rgb(0xc9a0e8),
            red: rgb(0xf08a76),
            blue: rgb(0x8fb8ff),
        }),
        simple_icons: false,
    },
    Theme {
        id: "sakura",
        name: "Sakura",
        description: "Dark plum with pink accents.",
        palette: Some(Palette {
            background: rgb(0x231a20),
            text: rgb(0xf1e2e8),
            dim: rgb(0x9c8790),
            selection: rgb(0x3a2a33),
            cyan: rgb(0x8fd0e0),
            green: rgb(0xa8d8a0),
            yellow: rgb(0xf2c38a),
            magenta: rgb(0xf59ac0),
            red: rgb(0xff7f8f),
            blue: rgb(0x9fb2ff),
        }),
        simple_icons: false,
    },
    Theme {
        id: "contrast",
        name: "High contrast",
        description: "Black and pure colours for low vision; one-column symbols in the tree.",
        palette: Some(Palette {
            background: rgb(0x000000),
            text: rgb(0xffffff),
            dim: rgb(0xc8c8c8),
            selection: rgb(0x333333),
            cyan: rgb(0x00ffff),
            green: rgb(0x00ff66),
            yellow: rgb(0xffff00),
            magenta: rgb(0xff77ff),
            red: rgb(0xff5555),
            blue: rgb(0x77aaff),
        }),
        simple_icons: true,
    },
];

/// The theme with `id`, or the default one for an unknown id.
pub fn theme(id: &str) -> &'static Theme {
    THEMES
        .iter()
        .find(|theme| theme.id == id)
        .unwrap_or(&THEMES[0])
}

impl Theme {
    /// Repaints every cell of a drawn frame with the theme's colours.
    pub fn paint(&self, buffer: &mut Buffer) {
        let Some(palette) = self.palette else {
            return;
        };
        for cell in buffer.content.iter_mut() {
            cell.fg = palette.foreground(cell.fg);
            cell.bg = palette.backdrop(cell.bg);
        }
    }
}

impl Palette {
    fn accent(&self, color: Color) -> Option<Color> {
        Some(match color {
            Color::Cyan | Color::LightCyan => self.cyan,
            Color::Green | Color::LightGreen => self.green,
            Color::Yellow | Color::LightYellow => self.yellow,
            Color::Magenta | Color::LightMagenta => self.magenta,
            Color::Red | Color::LightRed => self.red,
            Color::Blue | Color::LightBlue => self.blue,
            _ => return None,
        })
    }

    fn foreground(&self, color: Color) -> Color {
        match color {
            Color::Reset | Color::White | Color::Gray => self.text,
            Color::DarkGray => self.dim,
            Color::Black => self.background,
            other => self.accent(other).unwrap_or(other),
        }
    }

    fn backdrop(&self, color: Color) -> Color {
        match color {
            Color::Reset | Color::Black => self.background,
            Color::DarkGray | Color::Gray => self.selection,
            Color::White => self.text,
            other => self.accent(other).unwrap_or(other),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use ratatui::layout::Rect;

    #[test]
    fn night_keeps_the_terminal_colours_and_others_repaint_them() {
        let mut buffer = Buffer::empty(Rect::new(0, 0, 2, 1));
        buffer[(0, 0)].set_fg(Color::Cyan);
        buffer[(1, 0)].set_bg(Color::DarkGray);

        let mut untouched = buffer.clone();
        theme("night").paint(&mut untouched);
        assert_eq!(untouched, buffer);

        theme("sakura").paint(&mut buffer);
        assert_eq!(buffer[(0, 0)].fg, rgb(0x8fd0e0));
        assert_eq!(buffer[(0, 0)].bg, rgb(0x231a20));
        assert_eq!(buffer[(1, 0)].bg, rgb(0x3a2a33));
    }

    #[test]
    fn an_unknown_theme_falls_back_to_night() {
        assert_eq!(theme("neon").id, "night");
    }
}
