"""Build PPTX presentations from parsed slide data."""

from __future__ import annotations

import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt, Emu

from .mermaid import render_mermaid
from .parser import Block, BlockType, Slide
from .themes import Theme, get_theme


# Slide dimensions (16:9 widescreen)
SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

# Layout constants
MARGIN_LEFT = Inches(0.75)
MARGIN_TOP = Inches(1.5)
CONTENT_WIDTH = Inches(11.833)
CONTENT_HEIGHT = Inches(5.5)
TITLE_HEIGHT = Inches(0.8)


def build_pptx(slides: list[Slide], theme_name: str = "light",
               mermaid_theme: str = "default") -> Presentation:
    """Build a PPTX presentation from slide objects.

    Args:
        slides: List of Slide objects from the parser
        theme_name: Theme name ("light" or "dark")
        mermaid_theme: Mermaid rendering theme

    Returns:
        A python-pptx Presentation object
    """
    theme = get_theme(theme_name)
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    for slide_data in slides:
        if slide_data.is_title_slide:
            _add_title_slide(prs, slide_data, theme)
        else:
            _add_content_slide(prs, slide_data, theme, mermaid_theme)

    return prs


def _add_title_slide(prs: Presentation, slide_data: Slide, theme: Theme):
    """Create a title slide with centered title and optional subtitle."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout

    # Background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = theme.title_bg

    # Title bar
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(2.2), SLIDE_WIDTH, Inches(2.2)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = theme.title_bg
    shape.line.fill.background()

    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.text = slide_data.title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = theme.title_color
    p.font.name = theme.title_font
    p.alignment = PP_ALIGN.CENTER

    if slide_data.subtitle:
        p2 = tf.add_paragraph()
        p2.text = slide_data.subtitle
        p2.font.size = Pt(18)
        p2.font.color.rgb = theme.subtitle_color
        p2.font.name = theme.body_font
        p2.alignment = PP_ALIGN.CENTER


def _add_content_slide(prs: Presentation, slide_data: Slide, theme: Theme,
                       mermaid_theme: str):
    """Create a content slide with title, text, and diagrams."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout

    # Slide background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = theme.slide_bg

    y_cursor = Inches(0.5)

    # Slide title
    if slide_data.title:
        title_shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            MARGIN_LEFT, y_cursor, CONTENT_WIDTH, TITLE_HEIGHT
        )
        title_shape.fill.background()
        title_shape.line.fill.background()

        tf = title_shape.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = slide_data.title
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = theme.heading_color
        p.font.name = theme.title_font
        p.alignment = PP_ALIGN.LEFT

        # Accent underline
        line_shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            MARGIN_LEFT, y_cursor + TITLE_HEIGHT - Inches(0.05),
            Inches(2), Inches(0.04)
        )
        line_shape.fill.solid()
        line_shape.fill.fore_color.rgb = theme.accent_color
        line_shape.line.fill.background()

        y_cursor += TITLE_HEIGHT + Inches(0.2)

    # Check if this slide has a mermaid diagram (affects layout)
    has_mermaid = any(b.type == BlockType.MERMAID for b in slide_data.blocks)
    text_blocks = [b for b in slide_data.blocks if b.type != BlockType.MERMAID]
    mermaid_blocks = [b for b in slide_data.blocks if b.type == BlockType.MERMAID]

    if has_mermaid and text_blocks:
        # Side-by-side layout: text on left, diagram on right
        text_width = Inches(5)
        diagram_left = MARGIN_LEFT + text_width + Inches(0.5)
        diagram_width = CONTENT_WIDTH - text_width - Inches(0.5)

        _render_text_blocks(slide, text_blocks, MARGIN_LEFT, y_cursor,
                           text_width, theme)
        _render_mermaid_blocks(slide, mermaid_blocks, diagram_left, y_cursor,
                              diagram_width, theme, mermaid_theme)
    elif has_mermaid:
        # Full-width diagram
        _render_mermaid_blocks(slide, mermaid_blocks, MARGIN_LEFT, y_cursor,
                              CONTENT_WIDTH, theme, mermaid_theme)
    else:
        # Text-only slide
        _render_text_blocks(slide, slide_data.blocks, MARGIN_LEFT, y_cursor,
                           CONTENT_WIDTH, theme)


def _render_text_blocks(slide, blocks: list[Block], left, top, width, theme: Theme):
    """Render text and bullet blocks into a text box."""
    if not blocks:
        return

    available_height = SLIDE_HEIGHT - top - Inches(0.5)
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, available_height
    )
    shape.fill.background()
    shape.line.fill.background()

    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Pt(8)
    tf.margin_right = Pt(8)
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)

    first = True
    for block in blocks:
        if block.type == BlockType.TEXT:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = block.content
            p.font.size = Pt(16)
            p.font.color.rgb = theme.text_color
            p.font.name = theme.body_font
            p.space_after = Pt(8)

        elif block.type == BlockType.BULLET:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = block.content
            p.font.size = Pt(15)
            p.font.color.rgb = theme.text_color
            p.font.name = theme.body_font
            p.level = 0
            p.space_after = Pt(4)
            # Add bullet character
            p.text = f"\u2022  {block.content}"

        elif block.type == BlockType.CODE:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = block.content
            p.font.size = Pt(12)
            p.font.color.rgb = theme.text_color
            p.font.name = theme.code_font
            p.space_after = Pt(4)


def _render_mermaid_blocks(slide, blocks: list[Block], left, top, width,
                           theme: Theme, mermaid_theme: str):
    """Render mermaid blocks as images or fallback to code."""
    y = top
    max_height = SLIDE_HEIGHT - top - Inches(0.5)

    for block in blocks:
        png_path = render_mermaid(
            block.content, theme=mermaid_theme,
            width=int(width / Inches(1) * 96),  # convert to pixels
            height=int(max_height / Inches(1) * 96)
        )

        if png_path and png_path.exists():
            # Embed the rendered image
            try:
                pic = slide.shapes.add_picture(
                    str(png_path), left, y, width
                )
                # Scale to fit within available height while maintaining aspect ratio
                if pic.height > max_height:
                    scale = max_height / pic.height
                    pic.width = int(pic.width * scale)
                    pic.height = int(pic.height * scale)
                    # Center horizontally
                    pic.left = int(left + (width - pic.width) / 2)
                y += pic.height + Inches(0.2)
            finally:
                png_path.unlink(missing_ok=True)
        else:
            # Fallback: show mermaid source as code
            _add_code_fallback(slide, block.content, left, y, width, max_height, theme)
            y += Inches(3)


def _add_code_fallback(slide, code: str, left, top, width, max_height, theme: Theme):
    """Show code as a styled text box when mermaid rendering fails."""
    height = min(max_height, Inches(4))
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = theme.code_bg
    shape.line.color.rgb = theme.code_border
    shape.line.width = Pt(1)

    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Pt(12)
    tf.margin_right = Pt(12)
    tf.margin_top = Pt(8)
    tf.margin_bottom = Pt(8)

    # Header
    p = tf.paragraphs[0]
    p.text = "[Mermaid diagram - install mmdc to render]"
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = theme.accent_color
    p.font.name = theme.body_font
    p.space_after = Pt(8)

    # Code content (truncate if very long)
    lines = code.split("\n")
    display_lines = lines[:30]
    if len(lines) > 30:
        display_lines.append(f"... ({len(lines) - 30} more lines)")

    for line in display_lines:
        p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(9)
        p.font.color.rgb = theme.text_color
        p.font.name = theme.code_font
        p.space_after = Pt(1)
