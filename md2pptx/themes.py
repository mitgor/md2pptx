"""Color themes for PPTX output."""

from pptx.dml.color import RGBColor


class Theme:
    """Base theme with color palette and font settings."""

    def __init__(self, name, title_color, title_bg, subtitle_color, heading_color,
                 text_color, accent_color, code_bg, code_border, slide_bg,
                 title_font="Calibri", body_font="Calibri", code_font="Consolas"):
        self.name = name
        self.title_color = title_color
        self.title_bg = title_bg
        self.subtitle_color = subtitle_color
        self.heading_color = heading_color
        self.text_color = text_color
        self.accent_color = accent_color
        self.code_bg = code_bg
        self.code_border = code_border
        self.slide_bg = slide_bg
        self.title_font = title_font
        self.body_font = body_font
        self.code_font = code_font


LIGHT = Theme(
    name="light",
    title_color=RGBColor(0xFF, 0xFF, 0xFF),
    title_bg=RGBColor(0x15, 0x65, 0xC0),
    subtitle_color=RGBColor(0xBB, 0xDE, 0xFB),
    heading_color=RGBColor(0x15, 0x65, 0xC0),
    text_color=RGBColor(0x33, 0x33, 0x33),
    accent_color=RGBColor(0x15, 0x65, 0xC0),
    code_bg=RGBColor(0xF5, 0xF5, 0xF5),
    code_border=RGBColor(0xDD, 0xDD, 0xDD),
    slide_bg=RGBColor(0xFF, 0xFF, 0xFF),
)

DARK = Theme(
    name="dark",
    title_color=RGBColor(0xFF, 0xFF, 0xFF),
    title_bg=RGBColor(0x1E, 0x1E, 0x2E),
    subtitle_color=RGBColor(0x89, 0xB4, 0xFA),
    heading_color=RGBColor(0x89, 0xB4, 0xFA),
    text_color=RGBColor(0xCD, 0xD6, 0xF4),
    accent_color=RGBColor(0x89, 0xB4, 0xFA),
    code_bg=RGBColor(0x31, 0x32, 0x44),
    code_border=RGBColor(0x58, 0x5B, 0x70),
    slide_bg=RGBColor(0x1E, 0x1E, 0x2E),
)

THEMES = {
    "light": LIGHT,
    "dark": DARK,
}


def get_theme(name: str) -> Theme:
    """Get a theme by name. Defaults to light."""
    return THEMES.get(name, LIGHT)
