use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub(crate) enum Appearance {
    #[default]
    System,
    Light,
    Dark,
    Sepia,
    Cyberpunk,
}

impl Appearance {
    pub(crate) const OPTIONS: [Self; 5] = [
        Self::System,
        Self::Light,
        Self::Dark,
        Self::Sepia,
        Self::Cyberpunk,
    ];

    pub(crate) fn label(self) -> &'static str {
        match self {
            Self::System => "System",
            Self::Light => "Light",
            Self::Dark => "Dark",
            Self::Sepia => "Sepia",
            Self::Cyberpunk => "Cyberpunk",
        }
    }

    pub(crate) fn colors(self, system_dark: bool) -> Theme {
        match self {
            Self::Light => LIGHT,
            Self::Dark => DARK,
            Self::Sepia => SEPIA,
            Self::Cyberpunk => CYBERPUNK,
            Self::System if system_dark => DARK,
            Self::System => LIGHT,
        }
    }
}

#[derive(Clone, Copy)]
pub(crate) struct Theme {
    pub(crate) chrome: u32,
    pub(crate) rail: u32,
    pub(crate) canvas: u32,
    pub(crate) paper: u32,
    pub(crate) panel: u32,
    pub(crate) cover: u32,
    pub(crate) ink: u32,
    pub(crate) muted: u32,
    pub(crate) line: u32,
    pub(crate) hover: u32,
    pub(crate) accent: u32,
    pub(crate) accent_fill: u32,
    pub(crate) accent_hover: u32,
    pub(crate) accent_ink: u32,
    pub(crate) tint: u32,
    pub(crate) selection: u32,
    pub(crate) positive: u32,
    pub(crate) alert: u32,
    pub(crate) preview_ink: u32,
}

const LIGHT: Theme = Theme {
    chrome: 0xffffff,
    rail: 0xf7f7f7,
    canvas: 0xededed,
    paper: 0xffffff,
    panel: 0xf4f4f4,
    cover: 0xe6e6e6,
    ink: 0x111111,
    muted: 0x595959,
    line: 0xe0e0e0,
    hover: 0xebebeb,
    accent: 0x111111,
    accent_fill: 0x111111,
    accent_hover: 0x000000,
    accent_ink: 0xffffff,
    tint: 0xe4e4e4,
    selection: 0xcfcfcf,
    positive: 0x5e5e5e,
    alert: 0xb3261e,
    preview_ink: 0x111111,
};

const DARK: Theme = Theme {
    chrome: 0x000000,
    rail: 0x0d0d0d,
    canvas: 0x000000,
    paper: 0x1b1b1b,
    panel: 0x141414,
    cover: 0x242424,
    ink: 0xe8e8e8,
    muted: 0x9c9c9c,
    line: 0x2b2b2b,
    hover: 0x1d1d1d,
    accent: 0xffffff,
    accent_fill: 0xe8e8e8,
    accent_hover: 0xffffff,
    accent_ink: 0x0a0a0a,
    tint: 0x1f1f1f,
    selection: 0x404040,
    positive: 0xb4b4b4,
    alert: 0xf28b82,
    preview_ink: 0x111111,
};

const SEPIA: Theme = Theme {
    chrome: 0xfdf7eb,
    rail: 0xf6ecdd,
    canvas: 0xeee4d3,
    paper: 0xfffbef,
    panel: 0xf8efdf,
    cover: 0xead8bd,
    ink: 0x33271b,
    muted: 0x6f563b,
    line: 0xe1d0b8,
    hover: 0xf0e2cd,
    accent: 0x734a25,
    accent_fill: 0x85542f,
    accent_hover: 0x734a25,
    accent_ink: 0xffffff,
    tint: 0xefe0c6,
    selection: 0xe8cfaa,
    positive: 0x3a694e,
    alert: 0xa03033,
    preview_ink: 0x85542f,
};

const CYBERPUNK: Theme = Theme {
    chrome: 0x120d21,
    rail: 0x171129,
    canvas: 0x0a0814,
    paper: 0x1c152d,
    panel: 0x201634,
    cover: 0x332149,
    ink: 0xf5eeff,
    muted: 0xbeb0d4,
    line: 0x49365f,
    hover: 0x35244c,
    accent: 0x5bf2de,
    accent_fill: 0x9e267e,
    accent_hover: 0xb23191,
    accent_ink: 0xffffff,
    tint: 0x22384b,
    selection: 0x27505d,
    positive: 0x78ebc2,
    alert: 0xff8dbb,
    preview_ink: 0x9e267e,
};

/// Palette outline and paint wells drawn on a 16-unit grid by both native shells.
pub(crate) const PALETTE_PATHS: &[&[(f32, f32)]] = &[
    &[
        (8., 1.5),
        (10.7, 2.),
        (13., 3.7),
        (14.3, 6.),
        (14.5, 8.),
        (13.8, 9.4),
        (12.5, 10.),
        (10.8, 10.),
        (9.8, 10.6),
        (9.7, 11.5),
        (10.3, 12.7),
        (10., 13.8),
        (8.8, 14.4),
        (6.7, 14.3),
        (4.4, 13.4),
        (2.6, 11.6),
        (1.6, 9.3),
        (1.5, 7.),
        (2.3, 4.8),
        (3.9, 3.),
        (6., 1.9),
        (8., 1.5),
    ],
    &[(4.7, 7.1), (5.4, 7.1), (5.4, 7.8), (4.7, 7.8), (4.7, 7.1)],
    &[(7.2, 4.3), (7.9, 4.3), (7.9, 5.), (7.2, 5.), (7.2, 4.3)],
    &[
        (10.6, 5.4),
        (11.3, 5.4),
        (11.3, 6.1),
        (10.6, 6.1),
        (10.6, 5.4),
    ],
];
