from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CONFIG_DIR = ROOT / "config"
CACHE_DIR = ROOT / "cache"
VARIANTS_DIR = ROOT / "variants"
GENERATED_DIR = ROOT / "generated"

JOBS_GLOB = ("*.yml", "*.yaml")
PROJECTS_GLOB = ("*.yml", "*.yaml")

CACHE_FILE = CACHE_DIR / "bullets.json"
HASH_FILE = CACHE_DIR / "hashes.json"
ARCHETYPES_FILE = CONFIG_DIR / "archetypes.yaml"
SKILLS_FILE = CONFIG_DIR / "skills_pool.yaml"

OPENAI_BASE_URL = "http://localhost:1234/v1"
OPENAI_API_KEY = "lm-studio"
OPENAI_MODEL = "qwen3-32b"
