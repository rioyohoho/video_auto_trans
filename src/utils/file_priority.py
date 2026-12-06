import json
import fnmatch
from pathlib import Path
from typing import Iterable, Optional

from src.configuration import PRIORITY_CONFIG, TAR_LANG


def _load_config() -> dict:
    try:
        path = Path(PRIORITY_CONFIG)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[2] / path
        if not path.exists():
            return {}
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _render_pattern(pattern: str, stem: str, lang: str) -> str:
    replacements = {
        '{{STEM}}': stem,
        '{{stem}}': stem,
        '{STEM}': stem,
        '{stem}': stem,
        '{{TAR_LANG}}': lang,
        '{{tar_lang}}': lang,
        '{TAR_LANG}': lang,
        '{tar_lang}': lang,
        '{{LANG}}': lang,
        '{{lang}}': lang,
        '{LANG}': lang,
        '{lang}': lang,
    }
    rendered = str(pattern)
    for key, value in replacements.items():
        rendered = rendered.replace(key, value)
    return rendered


def resolve_priority_file(folder: Path, stem: str, lang: str, category: str, fallback_patterns: Iterable[str] = ()) -> Optional[Path]:
    folder = Path(folder)
    if not folder.exists() or not folder.is_dir():
        return None

    patterns = _load_config().get(category)
    if not isinstance(patterns, list):
        patterns = list(fallback_patterns)

    candidates = [p for p in folder.iterdir() if p.is_file() and p.stat().st_size > 0]
    for pattern in patterns:
        if not isinstance(pattern, str):
            continue
        rendered = _render_pattern(pattern, stem, lang)
        for candidate in candidates:
            if fnmatch.fnmatchcase(candidate.name.lower(), rendered.lower()):
                return candidate.resolve()
    return None
