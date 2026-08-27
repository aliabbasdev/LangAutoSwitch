"""Manages the app's settings (language-switch rules) and persists them as JSON.

Settings are stored under %APPDATA%\\LangAutoSwitch\\config.json so they
survive even if the project folder is deleted.
"""
import json
import os
from pathlib import Path

APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "LangAutoSwitch"
CONFIG_FILE = APP_DIR / "config.json"

DEFAULT_CONFIG = {
    # each rule: {"process": "chrome.exe", "hkl": 67699721, "label": "en_US"}
    "rules": [],
    "autostart": False,
}


def ensure_app_dir() -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> dict:
    ensure_app_dir()
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        data.setdefault("rules", [])
        data.setdefault("autostart", False)
        return data
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_CONFIG)


def save_config(data: dict) -> None:
    ensure_app_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_rule_for_process(config: dict, process_name: str) -> dict | None:
    process_name = process_name.lower()
    for rule in config.get("rules", []):
        if rule["process"].lower() == process_name:
            return rule
    return None


def add_rule(config: dict, process_name: str, hkl: int, label: str) -> None:
    remove_rule(config, process_name)
    config["rules"].append({"process": process_name, "hkl": hkl, "label": label})
    save_config(config)


def remove_rule(config: dict, process_name: str) -> None:
    process_name = process_name.lower()
    config["rules"] = [r for r in config["rules"] if r["process"].lower() != process_name]
    save_config(config)
