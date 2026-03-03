# md2pptx

Convert Markdown files with Mermaid diagrams into PowerPoint presentations.

## Install

```bash
pip install md2pptx
```

For Mermaid diagram rendering, install [mermaid-cli](https://github.com/mermaid-js/mermaid-cli):

```bash
npm install -g @mermaid-js/mermaid-cli
```

> If `mmdc` is not installed, Mermaid blocks will be embedded as source code text instead of rendered images.

## Usage

```bash
# Basic conversion
md2pptx presentation.md

# Custom output path
md2pptx presentation.md -o slides.pptx

# Dark theme
md2pptx presentation.md --theme dark

# Dark mermaid diagrams
md2pptx presentation.md --mermaid-theme dark
```

## Markdown Format

Write standard Markdown. Slides are created from headings:

```markdown
# Presentation Title

Optional subtitle text

## First Slide

- Bullet point one
- Bullet point two

## Slide With Diagram

Some explanatory text.

` ``mermaid
graph LR
    A[Start] --> B[Process] --> C[End]
` ``

---

## After a Horizontal Rule

A `---` also starts a new slide.
```

### Slide Rules

| Markdown | Result |
|----------|--------|
| `# Heading` | Title slide with large centered text |
| `## Heading` | Content slide with heading |
| `---` | New slide (no heading) |
| `` ```mermaid `` | Rendered diagram (or code fallback) |
| `` ```python `` | Code block in monospace |
| `- item` | Bullet point |
| Plain text | Body text |

### Layout

When a slide has **both text and a Mermaid diagram**, content is arranged side-by-side (text left, diagram right). Diagram-only slides use the full width.

## Themes

Two built-in themes:

- `light` (default) — white background, blue accents
- `dark` — dark background, blue accents

## Examples

See the [`examples/`](examples/) directory for sample Markdown files.

```bash
# Try the included example
md2pptx examples/example.md
```

## Development

```bash
git clone https://github.com/mitgor/md2pptx.git
cd md2pptx
pip install -e .
```

## License

MIT
