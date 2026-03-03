"""Render Mermaid diagrams to PNG images."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path


def find_mmdc() -> str | None:
    """Find the mmdc (mermaid-cli) executable."""
    mmdc = shutil.which("mmdc")
    if mmdc:
        return mmdc
    # Try common npx path
    npx = shutil.which("npx")
    if npx:
        return f"{npx} mmdc"
    return None


def render_mermaid(code: str, output_path: Path | None = None,
                   width: int = 1200, height: int = 800,
                   theme: str = "default") -> Path | None:
    """Render a Mermaid diagram to a PNG file.

    Args:
        code: Mermaid diagram source code
        output_path: Where to save the PNG. If None, uses a temp file.
        width: Image width in pixels
        height: Image height in pixels
        theme: Mermaid theme (default, dark, forest, neutral)

    Returns:
        Path to the rendered PNG, or None if rendering failed.
    """
    mmdc = find_mmdc()
    if not mmdc:
        return None

    if output_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        output_path = Path(tmp.name)
        tmp.close()

    # Write mermaid source to temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".mmd", delete=False) as f:
        f.write(code)
        input_path = Path(f.name)

    try:
        cmd = (
            f"{mmdc} -i {input_path} -o {output_path} "
            f"-w {width} -H {height} -t {theme} -b transparent"
        )
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0 and output_path.exists():
            return output_path
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
    finally:
        input_path.unlink(missing_ok=True)
