import json
import fnmatch
import re
from pathlib import Path
from typing import Iterable, Optional

import src.configuration as configuration
from src.configuration import PRIORITY_CONFIG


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
    def stringify(value) -> str:
        if isinstance(value, (list, tuple, set)):
            return ','.join(str(item) for item in value)
        if value is None:
            return ''
        return str(value)

    function_values = {
        'stem': stem,
        'lang': lang,
        'language': lang,
        'tar_lang': lang,
    }

    def replace_match(match: re.Match[str]) -> str:
        name = match.group(1)
        if name == name.lower():
            if name in function_values:
                return stringify(function_values[name])
        elif name == name.upper():
            if hasattr(configuration, name):
                return stringify(getattr(configuration, name))
        return match.group(0)

    rendered = str(pattern)
    rendered = re.sub(r'\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}', replace_match, rendered)
    rendered = re.sub(r'\{([A-Za-z_][A-Za-z0-9_]*)\}', replace_match, rendered)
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
