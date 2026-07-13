import glob
from pathlib import Path
from typing import Any, Dict

import yaml

from constants import DATA_DIR


def collect_source_files() -> list[str]:
    patterns = [
        str(DATA_DIR / "jobs" / "*.yml"),
        str(DATA_DIR / "jobs" / "*.yaml"),
        str(DATA_DIR / "projects" / "*.yml"),
        str(DATA_DIR / "projects" / "*.yaml"),
    ]
    files = []
    for pattern in patterns:
        files.extend(glob.glob(pattern))
    return sorted(files)


def load_database() -> Dict[str, Dict[str, Any]]:
    db = {"jobs": {}, "projects": {}}
    for filepath in collect_source_files():
        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if "/jobs/" in filepath:
            db["jobs"].update(data)
        else:
            db["projects"].update(data)
    return db


def load_yaml(path: str | Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
