"""Load UTF-8 JSON without depending on the shell's working directory."""

import json
from pathlib import Path
from typing import Any

from utils.config import PROJECT_ROOT


def load_json(path: str | Path) -> Any:
    """Resolve relative paths from the project root; leave absolute paths intact."""
    source = Path(path)
    if not source.is_absolute():
        source = PROJECT_ROOT / source
    with source.open(encoding="utf-8") as stream:
        try:
            return json.load(stream)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON in {source}: {error.msg}") from error
