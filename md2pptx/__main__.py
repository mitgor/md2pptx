"""CLI entry point for md2pptx."""

import sys
from pathlib import Path

import click

from . import __version__
from .parser import parse_markdown
from .pptx_builder import build_pptx


@click.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option("-o", "--output", type=click.Path(path_type=Path), default=None,
              help="Output PPTX file path. Defaults to input filename with .pptx extension.")
@click.option("--theme", type=click.Choice(["light", "dark"]), default="light",
              help="Presentation theme.")
@click.option("--mermaid-theme", type=click.Choice(["default", "dark", "forest", "neutral"]),
              default="default", help="Mermaid diagram theme.")
@click.version_option(__version__)
def main(input_file: Path, output: Path | None, theme: str, mermaid_theme: str):
    """Convert a Markdown file with Mermaid diagrams to a PowerPoint presentation.

    INPUT_FILE is the path to a .md file to convert.
    """
    # Read input
    text = input_file.read_text(encoding="utf-8")

    # Parse
    slides = parse_markdown(text)
    if not slides:
        click.echo("No slides found in input file.", err=True)
        sys.exit(1)

    click.echo(f"Parsed {len(slides)} slides from {input_file.name}")

    # Build PPTX
    prs = build_pptx(slides, theme_name=theme, mermaid_theme=mermaid_theme)

    # Output path
    if output is None:
        output = input_file.with_suffix(".pptx")

    prs.save(str(output))
    click.echo(f"Saved to {output}")


if __name__ == "__main__":
    main()
