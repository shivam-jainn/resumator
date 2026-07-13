import hashlib
import json
from pathlib import Path
from typing import Any, Dict

import yaml

from constants import CACHE_DIR, CACHE_FILE, HASH_FILE
from resume_data import collect_source_files, load_yaml


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_previous_hashes() -> Dict[str, str]:
    if not HASH_FILE.exists():
        return {}
    return json.loads(HASH_FILE.read_text())


def compute_hashes() -> Dict[str, str]:
    return {path: sha256_file(path) for path in collect_source_files()}


def cache_needs_rebuild() -> bool:
    return load_previous_hashes() != compute_hashes()


def build_bullet_cache() -> Dict[str, Dict[str, Any]]:
    bullets: Dict[str, Dict[str, Any]] = {}
    for path in collect_source_files():
        data = load_yaml(path) or {}
        entity_type = "job" if "/jobs/" in path else "project"
        for entity_name, entity in data.items():
            for bullet_id, bullet_text in entity["bullets"].items():
                bullets[bullet_id] = {
                    "id": bullet_id,
                    "entity": entity_name,
                    "type": entity_type,
                    "source_file": path,
                    "text": bullet_text,
                }
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(bullets, indent=2), encoding="utf-8")
    HASH_FILE.write_text(json.dumps(compute_hashes(), indent=2), encoding="utf-8")
    return bullets
