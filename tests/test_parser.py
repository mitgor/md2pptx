"""Tests for the Markdown parser."""

from md2pptx.parser import parse_markdown, BlockType


def test_title_slide():
    md = "# Hello World\n\nSubtitle here\n"
    slides = parse_markdown(md)
    assert len(slides) == 1
    assert slides[0].is_title_slide
    assert slides[0].title == "Hello World"
    assert slides[0].subtitle == "Subtitle here"


def test_content_slides():
    md = "## Slide One\n\nSome text.\n\n## Slide Two\n\nMore text.\n"
    slides = parse_markdown(md)
    assert len(slides) == 2
    assert slides[0].title == "Slide One"
    assert slides[1].title == "Slide Two"


def test_mermaid_block():
    md = "## Diagram\n\n```mermaid\ngraph LR\n    A --> B\n```\n"
    slides = parse_markdown(md)
    assert len(slides) == 1
    assert len(slides[0].blocks) == 1
    assert slides[0].blocks[0].type == BlockType.MERMAID
    assert "A --> B" in slides[0].blocks[0].content


def test_code_block():
    md = "## Code\n\n```python\nprint('hello')\n```\n"
    slides = parse_markdown(md)
    assert len(slides) == 1
    assert slides[0].blocks[0].type == BlockType.CODE
    assert slides[0].blocks[0].language == "python"


def test_bullets():
    md = "## List\n\n- Item one\n- Item two\n- Item three\n"
    slides = parse_markdown(md)
    assert len(slides) == 1
    bullets = [b for b in slides[0].blocks if b.type == BlockType.BULLET]
    assert len(bullets) == 3


def test_horizontal_rule_slide_break():
    md = "## First\n\nText.\n\n---\n\n## Second\n\nMore text.\n"
    slides = parse_markdown(md)
    # --- creates an empty slide, then ## Second creates another
    titles = [s.title for s in slides if s.title]
    assert "First" in titles
    assert "Second" in titles


def test_empty_input():
    slides = parse_markdown("")
    assert len(slides) == 0


def test_mixed_content():
    md = """# Title

Subtitle

## Overview

Some intro text.

- Point A
- Point B

```mermaid
graph TB
    X --> Y
```

## Conclusion

Final thoughts.
"""
    slides = parse_markdown(md)
    assert slides[0].is_title_slide
    assert slides[0].title == "Title"
    # Overview slide should have text, bullets, and mermaid
    overview = slides[1]
    assert overview.title == "Overview"
    types = [b.type for b in overview.blocks]
    assert BlockType.TEXT in types
    assert BlockType.BULLET in types
    assert BlockType.MERMAID in types
