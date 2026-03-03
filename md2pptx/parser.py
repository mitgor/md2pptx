"""Parse Markdown into slide data structures."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum, auto


class BlockType(Enum):
    TEXT = auto()
    MERMAID = auto()
    CODE = auto()
    BULLET = auto()


@dataclass
class Block:
    type: BlockType
    content: str
    language: str = ""  # for code blocks


@dataclass
class Slide:
    title: str = ""
    blocks: list[Block] = field(default_factory=list)
    is_title_slide: bool = False
    subtitle: str = ""


def parse_markdown(text: str) -> list[Slide]:
    """Parse markdown text into a list of Slide objects.

    Rules:
    - `# Heading` creates a title slide
    - `## Heading` starts a new content slide
    - `---` starts a new content slide (no title)
    - ```mermaid blocks become MERMAID blocks
    - Other ``` blocks become CODE blocks
    - Lines starting with - or * become BULLET blocks
    - Other text becomes TEXT blocks
    """
    lines = text.split("\n")
    slides: list[Slide] = []
    current_slide: Slide | None = None
    i = 0

    while i < len(lines):
        line = lines[i]

        # Title heading (# )
        if re.match(r"^# (?!#)", line):
            title_text = line.lstrip("# ").strip()
            # Look ahead for subtitle (next non-empty line that's not a heading)
            subtitle = ""
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            if j < len(lines) and not lines[j].startswith("#") and not lines[j].startswith("---"):
                # Check if it looks like a subtitle (short, no bullet)
                candidate = lines[j].strip()
                if len(candidate) < 120 and not candidate.startswith(("-", "*", "```")):
                    subtitle = candidate
            current_slide = Slide(title=title_text, is_title_slide=True, subtitle=subtitle)
            slides.append(current_slide)
            i += 1
            continue

        # Section heading (## )
        if re.match(r"^## ", line):
            title_text = line.lstrip("# ").strip()
            # Strip leading/trailing em-dashes and whitespace from titles like "## FIG. 1 — Title"
            current_slide = Slide(title=title_text)
            slides.append(current_slide)
            i += 1
            continue

        # Horizontal rule (slide break)
        if re.match(r"^---+\s*$", line):
            current_slide = Slide()
            slides.append(current_slide)
            i += 1
            continue

        # Fenced code block
        fence_match = re.match(r"^```(\w*)", line)
        if fence_match:
            language = fence_match.group(1).lower()
            code_lines = []
            i += 1
            while i < len(lines) and not re.match(r"^```\s*$", lines[i]):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```

            if current_slide is None:
                current_slide = Slide()
                slides.append(current_slide)

            code_content = "\n".join(code_lines)
            if language == "mermaid":
                current_slide.blocks.append(Block(type=BlockType.MERMAID, content=code_content))
            else:
                current_slide.blocks.append(Block(type=BlockType.CODE, content=code_content, language=language))
            continue

        # Bullet points
        if re.match(r"^\s*[-*+] ", line):
            bullet_lines = []
            while i < len(lines) and re.match(r"^\s*[-*+] ", lines[i]):
                bullet_lines.append(re.sub(r"^\s*[-*+] ", "", lines[i]).strip())
                i += 1

            if current_slide is None:
                current_slide = Slide()
                slides.append(current_slide)

            for bullet in bullet_lines:
                current_slide.blocks.append(Block(type=BlockType.BULLET, content=bullet))
            continue

        # Regular text (skip empty lines and bold-only metadata lines like **Key: value**)
        stripped = line.strip()
        if stripped and not re.match(r"^\*\*\w+:\*\*", stripped):
            if current_slide is None:
                current_slide = Slide()
                slides.append(current_slide)
            current_slide.blocks.append(Block(type=BlockType.TEXT, content=stripped))

        i += 1

    # Filter out empty slides (no title and no blocks)
    slides = [s for s in slides if s.title or s.blocks]

    return slides
