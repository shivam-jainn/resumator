import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

import yaml

from cache_store import build_bullet_cache, cache_needs_rebuild
from constants import ARCHETYPES_FILE, CACHE_FILE, GENERATED_DIR, SKILLS_FILE, VARIANTS_DIR
from llm import chat_json
from resume_data import load_database, load_yaml

TOPICS = [
    "trading", "low_latency", "market_data", "backend", "frontend",
    "distributed_systems", "kubernetes", "terraform", "cloud", "devops",
    "ai_infra", "gpu", "llm", "rag", "agents", "observability",
    "automation", "blockchain", "rust", "python",
]
ARCHETYPES = [
    "ai_infra", "platform", "trading", "distributed_systems",
    "backend", "hft_infrastructure",
]
GENERIC_TOPICS = {"backend", "frontend", "distributed_systems", "cloud", "devops", "automation", "python"}

JD_PARSE_SYSTEM = """You are a job description analyzer for resume tailoring.
Return ONLY valid JSON with this exact schema:
{
  "archetype": "",
  "required_topics": [],
  "required_keywords": [],
  "priority_signals": []
}
"""


def parse_jd(jd_text: str) -> Dict[str, Any]:
    result = chat_json(JD_PARSE_SYSTEM, jd_text[:4000], max_tokens=500)
    if result.get("archetype") not in ARCHETYPES:
        result["archetype"] = "backend"
    result["required_topics"] = [t for t in result.get("required_topics", []) if t in TOPICS]
    result["required_keywords"] = [k.lower().strip() for k in result.get("required_keywords", [])][:15]
    result["priority_signals"] = result.get("priority_signals", [])[:5]
    return result


@dataclass
class ScoredBullet:
    bullet_id: str
    score: float
    entity: str
    bullet_type: str
    role_type: str
    topics: List[str]
    keywords: List[str]
    weight: float
    debug_reasons: List[str] = field(default_factory=list)


def load_bullets() -> Dict[str, Dict]:
    if not CACHE_FILE.exists() or cache_needs_rebuild():
        build_bullet_cache()
    return json.loads(CACHE_FILE.read_text(encoding="utf-8"))


def load_config():
    with open(ARCHETYPES_FILE, "r", encoding="utf-8") as f:
        archetypes_config = yaml.safe_load(f)
    with open(SKILLS_FILE, "r", encoding="utf-8") as f:
        skills_config = yaml.safe_load(f)
    return archetypes_config, skills_config


def tex_escape(text):
    if not isinstance(text, str):
        return text
    return text.replace("&", r"\&").replace("%", r"\%")


def select_skills(jd_parsed: Dict[str, Any], skills_config: Dict[str, Any]) -> List[Dict[str, str]]:
    archetype = jd_parsed["archetype"]
    return [s.copy() for s in skills_config.get("skills", {}).get(archetype, skills_config["skills"]["backend"])]


def _tokens(text: str) -> set[str]:
    return {token for token in text.lower().replace("/", " ").replace("-", " ").replace("+", " ").split() if token}


def score_bullet(bullet: Dict[str, Any], jd_parsed: Dict[str, Any]) -> float:
    score = float(bullet.get("weight", 0.5)) * 10.0
    bullet_topics = set(bullet.get("topics", []))
    bullet_keywords = {_ for _ in bullet.get("keywords", []) if isinstance(_, str)}

    required_topics = set(jd_parsed.get("required_topics", []))
    required_keywords = set(jd_parsed.get("required_keywords", []))
    priority = set(_tokens(" ".join(jd_parsed.get("priority_signals", []))))

    topic_hits = bullet_topics & required_topics
    keyword_hits = set()
    for bk in bullet_keywords:
        bt = _tokens(bk)
        for rk in required_keywords:
            if bt & _tokens(rk) or rk in bk.lower() or bk.lower() in rk:
                keyword_hits.add(bk)
                break

    score += len(topic_hits) * 3.0
    score += len(keyword_hits) * 5.0

    text = bullet.get("text", "").lower()
    score += sum(1.5 for token in priority if token and token in text)

    role_type = bullet.get("role_type", "")
    if role_type == jd_parsed.get("archetype"):
        score += 2.0

    return score


def build_variant(selected_bullets: List[ScoredBullet], skills: List[Dict[str, str]], output_name: str) -> str:
    jobs, projects = {}, {}
    for bullet in selected_bullets:
        target = jobs if bullet.bullet_type == "job" else projects
        target.setdefault(bullet.entity, []).append(bullet.bullet_id)

    variant = {
        "jobs": [{"id": entity, "bullets": bullet_ids} for entity, bullet_ids in jobs.items()],
        "projects": [{"id": entity, "bullets": bullet_ids} for entity, bullet_ids in projects.items()],
        "skills": skills,
    }
    VARIANTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = VARIANTS_DIR / f"{output_name}.yml"
    with open(output_path, "w", encoding="utf-8") as f:
        yaml.dump(variant, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    return str(output_path)


def load_resume_source_db():
    return load_database()


def build_resume(variant_path: str) -> str:
    db = load_database()
    variant = load_yaml(variant_path)
    variant_name = Path(variant_path).stem
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    latex_shell = Path("main.tex").read_text(encoding="utf-8")

    skills_lines = []
    for skill_group in variant.get("skills", []):
        skills_lines.append(f"\\textbf{{{tex_escape(skill_group['category'])}:}} {tex_escape(skill_group['items'])}\n")
    exp_lines = []
    for job_req in variant.get("jobs", []):
        job_data = db["jobs"][job_req["id"]]
        exp_lines.append(r"    \resumeSubheading")
        exp_lines.append(f"    {{{tex_escape(job_data['company'])}}}{{{tex_escape(job_data['date'])}}}")
        exp_lines.append(f"    {{{tex_escape(job_data['title'])}}}{{{tex_escape(job_data['location'])}}}")
        exp_lines.append(r"    \resumeItemListStart")
        for b_id in job_req["bullets"]:
            exp_lines.append(f"    \\resumeItem{{{tex_escape(job_data['bullets'][b_id])}}}")
        exp_lines.append(r"    \resumeItemListEnd" + "\n")
    proj_lines = []
    for proj_req in variant.get("projects", []):
        proj_data = db["projects"][proj_req["id"]]
        proj_lines.append(r"    \resumeProject")
        proj_lines.append(f"    {{{tex_escape(proj_data['name'])}}}{{{tex_escape(proj_data['technologies'])}}}{{{tex_escape(proj_data['date'])}}}")
        proj_lines.append(r"    \resumeItemListStart")
        for b_id in proj_req["bullets"]:
            proj_lines.append(f"    \\resumeItem{{{tex_escape(proj_data['bullets'][b_id])}}}")
        proj_lines.append(r"    \resumeItemListEnd" + "\n")

    final_latex = (
        latex_shell.replace("__INJECT_SKILLS__", "\n".join(skills_lines))
        .replace("__INJECT_EXPERIENCE__", "\n".join(exp_lines))
        .replace("__INJECT_PROJECTS__", "\n".join(proj_lines))
    )
    output_path = GENERATED_DIR / f"{variant_name}.tex"
    output_path.write_text(final_latex, encoding="utf-8")
    return str(output_path)


def tailor(jd_text: str, output_name: str = "tailored") -> str:
    _, skills_config = load_config()
    bullets = load_bullets()
    jd_parsed = parse_jd(jd_text)
    ranked = sorted(bullets.values(), key=lambda b: score_bullet(b, jd_parsed), reverse=True)
    selected = []
    seen_entities = set()
    for bullet in ranked:
        if len(selected) >= 10:
            break
        entity = bullet["entity"]
        if entity in seen_entities and sum(1 for s in selected if s.entity == entity) >= 4:
            continue
        selected.append(
            ScoredBullet(
                bullet_id=bullet["id"],
                score=score_bullet(bullet, jd_parsed),
                entity=bullet["entity"],
                bullet_type=bullet["type"],
                role_type=bullet.get("role_type", ""),
                topics=bullet.get("topics", []),
                keywords=bullet.get("keywords", []),
                weight=bullet.get("weight", 0.5),
            )
        )
        seen_entities.add(entity)
    skills = select_skills(jd_parsed, skills_config)
    return build_variant(selected, skills, output_name)
