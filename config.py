"""
config.py - UniFlow settings location and user preferences.

Everything UniFlow stores lives in one folder, ~/.uniflow (override with the
UNIFLOW_HOME environment variable, e.g. for tests):

    customShortcuts.txt   your own shortcuts, one "//key : value" per line
    config.json           optional preferences (see DEFAULTS below)
    cheatsheet.txt        generated list of every shortcut (//? opens it)
    session.json          runtime state shared with the widget
"""

import json
import os

DEFAULTS = {
    # Apps where UniFlow should never replace text. Each entry may be a bundle
    # identifier ("com.apple.Terminal") or an app name ("Terminal"). macOS only.
    "excluded_apps": [],
    # Show the small floating status square in the corner of the screen.
    "show_widget": True,
}


def home_dir():
    return os.environ.get("UNIFLOW_HOME") or os.path.expanduser("~/.uniflow")


def path(name):
    return os.path.join(home_dir(), name)


def ensure_home():
    try:
        os.makedirs(home_dir(), exist_ok=True)
    except OSError:
        pass


def load():
    """Return DEFAULTS overlaid with config.json; a broken file is ignored."""
    settings = dict(DEFAULTS)
    try:
        with open(path("config.json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            settings.update(data)
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"[UniFlow] Ignoring unreadable config.json: {e}")
    return settings


def save(settings):
    ensure_home()
    tmp = path("config.json") + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
        f.write("\n")
    os.replace(tmp, path("config.json"))


def set_value(key, value):
    settings = load()
    settings[key] = value
    save(settings)
