"""
cheatsheet.py - a searchable list of every UniFlow shortcut.

    uniflow --list            print everything
    uniflow --list arrow      only shortcuts whose name or symbol contains "arrow"
    //?  (typed anywhere)     open the list in a text window
"""

import os
import subprocess
import sys

import config
import mathShortcuts
import shortcutDetection

TEMPLATE_HINTS = {
    "//frac": "fraction (a)/(b)",
    "//pow": "power: x//pow then 2 → x²",
    "//_": "subscript: x//_ then 1 → x₁",
    "//log": "logarithm with base",
    "//int": "integral with limits → ∫₀¹",
    "//oint": "contour integral",
    "//iint": "double integral",
    "//iiint": "triple integral",
    "//vec": "vector arrow over a letter",
    "//bar": "bar over a letter",
    "//ddx": "derivative d/dx(…)",
    "//ddt": "derivative d/dt(…)",
    "//ddy": "derivative d/dy(…)",
}


def _matches(query, *fields):
    if not query:
        return True
    q = query.lower()
    return any(q in str(f).lower() for f in fields)


def _rows(entries):
    width = max((len(k) for k, _ in entries), default=0) + 2
    return [f"  {k.ljust(width)}{v}" for k, v in entries]


def build_text(query=None):
    shortcutDetection.loadShortcuts()
    builtin = shortcutDetection.BUILTIN_SHORTCUTS
    custom = {k: v for k, v in shortcutDetection.shortcuts.items()
              if builtin.get(k) != v}

    sections = [
        ("Symbols", [(k, v) for k, v in builtin.items() if _matches(query, k, v)]),
        ("Templates (Tab/→ next box, Enter finish, Esc cancel)",
         [(k, TEMPLATE_HINTS.get(k, mathShortcuts.templates[k]))
          for k in mathShortcuts.templates
          if _matches(query, k, mathShortcuts.templates[k], TEMPLATE_HINTS.get(k, ""))]),
        (f"Your shortcuts ({shortcutDetection.getShortcutsPath()})",
         [(k, v) for k, v in custom.items() if _matches(query, k, v)]),
    ]

    lines = ["UniFlow shortcuts" + (f' matching "{query}"' if query else ""), ""]
    for title, entries in sections:
        if not entries:
            continue
        lines.append(title)
        lines += _rows(entries)
        lines.append("")
    if len(lines) == 2:
        lines.append("  (no matches)")
    lines.append("Esc pauses/resumes UniFlow. Type //? anywhere to open this list.")
    return "\n".join(lines) + "\n"


def write_file():
    config.ensure_home()
    path = config.path("cheatsheet.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(build_text())
    return path


def open_cheatsheet():
    path = write_file()
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", "-e", path])
        elif sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        print(f"[UniFlow] Could not open {path}: {e}")
    return path
