from __future__ import annotations

from pathlib import Path
from typing import List
import json


def read_lines(path: Path) -> List[str]:
    text = path.read_text(encoding="utf-8")
    # keep line endings out of the returned strings; callers can decide how to
    # join/format them
    lines = []
    for raw in text.splitlines():
        lines.append(raw)
    return lines


def format_plain(lines: List[str], trailing_comma: bool = True) -> str:
    """Format lines into plain quoted CSV-like lines.

    - Non-empty lines become: "<line>",\n
    - Empty lines are preserved as blank lines (just a newline) in the output.
    - If trailing_comma is False, the last non-empty line will not have a
      trailing comma.
    """
    out_lines: List[str] = []
    non_empty_indices = [i for i, l in enumerate(lines) if l != ""]

    for i, line in enumerate(lines):
        if line == "":
            out_lines.append("")
            continue

        is_last_non_empty = (i == non_empty_indices[-1]) if non_empty_indices else False
        comma = "," if trailing_comma or not is_last_non_empty else ""
        out_lines.append(f'"{line}"{comma}')

    # join with '\n'. Add a trailing newline for convenience so the output is a
    # text file.
    return "\n".join(out_lines) + "\n"


def format_json(lines: List[str]) -> str:
    """Return a JSON string with {"urls": [...]} using non-empty lines only."""
    urls = [l for l in lines if l != ""]
    return json.dumps({"urls": urls})


__all__ = ["read_lines", "format_plain", "format_json"]
