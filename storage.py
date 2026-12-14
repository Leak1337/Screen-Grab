"""Local settings and history, including legacy ImgBB entries."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from uploads import PROVIDERS, valid_link

APP_DIR = Path(os.environ.get("APPDATA") or Path.home()) / "ScreenGrab"
CONFIG = APP_DIR / "config.json"
HISTORY = APP_DIR / "history.json"
LIMIT = 25


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return None


def write_json(path: Path, data: dict | list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
    try:
        temp.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def load_settings() -> dict:
    data = read_json(CONFIG)
    settings = data if isinstance(data, dict) else {}
    if settings.get("provider") not in tuple(PROVIDERS):
        settings["provider"] = "ImgBB" if get_key(settings, "ImgBB") else "Catbox"
    return settings


def get_key(settings: dict, provider: str) -> str:
    name = PROVIDERS[provider].key_name
    if not name:
        return ""
    saved = settings.get(name)
    return os.getenv(name.upper(), "").strip() or (
        saved.strip() if isinstance(saved, str) else ""
    )


def load_history() -> list[dict]:
    data = read_json(HISTORY)
    if not isinstance(data, list):
        return []
    entries = []
    for item in data:
        if not isinstance(item, dict) or not valid_link(item.get("url")):
            continue
        stamp = item.get("created_at")
        host = item.get("provider", "ImgBB")
        entries.append(
            {
                "url": item["url"],
                "created_at": stamp if isinstance(stamp, str) else "",
                "provider": host if host in tuple(PROVIDERS) else "Unknown",
            }
        )
        if len(entries) == LIMIT:
            break
    return entries
