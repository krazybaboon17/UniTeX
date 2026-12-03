import os

import config

shortcuts = {
    # Greek lowercase
    
    "//alpha": "α",
    "//beta": "β",
    "//gamma": "γ",
    "//delta": "δ",
    "//epsilon": "ε",
    "//zeta": "ζ",
    "//eta": "η",
    "//theta": "θ",
    "//iota": "ι",
    "//kappa": "κ",
    "//lambda": "λ",
    "//mu": "μ",
    "//nu": "ν",
    "//xi": "ξ",
    "//pi": "π",
    "//rho": "ρ",
    "//sigma": "σ",
    "//tau": "τ",
    "//upsilon": "υ",
    "//phi": "φ",
    "//chi": "χ",
    "//psi": "ψ",
    "//omega": "ω",

    # Greek uppercase
    "//Gamma": "Γ",
    "//Delta": "Δ",
    "//Theta": "Θ",
    "//Lambda": "Λ",
    "//Xi": "Ξ",
    "//Pi": "Π",
    "//Sigma": "Σ",
    "//Phi": "Φ",
    "//Psi": "Ψ",
    "//Omega": "Ω",

    # Operators
    "//times": "×",
    "//div": "÷",
    "//pm": "±",
    "//mp": "∓",
    "//cdot": "·",
    "//sqrt": "√",
    "//sum": "∑",
    "//prod": "∏",
    "//partial": "∂",
    "//nabla": "∇",
    "//infty": "∞",
    "//inf": "∞",

    # Relations
    "//neq": "≠",
    "//leq": "≤",
    "//geq": "≥",
    "//approx": "≈",
    "//equiv": "≡",
    "//sim": "∼",
    "//propto": "∝",

    # Arrows
    "//to": "→",
    "//rightarrow": "→",
    "//leftarrow": "←",
    "//leftrightarrow": "↔",
    "//Rightarrow": "⇒",
    "//Leftarrow": "⇐",
    "//Leftrightarrow": "⇔",
    "//uparrow": "↑",
    "//downarrow": "↓",
    "//mapsto": "↦",

    # Sets
    "//belong": "∈",
    "//notin": "∉",
    "//subset": "⊂",
    "//supset": "⊃",
    "//subseteq": "⊆",
    "//supseteq": "⊇",
    "//cup": "∪",
    "//cap": "∩",
    "//emptyset": "∅",
    "//naturals": "ℕ",
    "//Z": "ℤ",
    "//rationals": "ℚ",
    "//reals": "ℝ",
    "//complex": "ℂ",
    # Single-letter forms, matching //Z
    "//N": "ℕ",
    "//Q": "ℚ",
    "//R": "ℝ",
    "//C": "ℂ",

    # Logic
    "//forall": "∀",
    "//exists": "∃",
    "//neg": "¬",
    "//land": "∧",
    "//lor": "∨",
    "//therefore": "∴",
    "//because": "∵",

    # Misc
    "//angle": "∠",
    "//perp": "⊥",
    "//parallel": "∥",
    "//hbar": "ℏ",
    "//ell": "ℓ",
    "//deg": "°",
    "//degree": "°",
    "//prime": "′",
    "//dprime": "″",

    # Calculus
    "//dydx": "dy/dx",
    "//dydt": "dy/dt",
    "//dxdt": "dx/dt",
}

BUILTIN_SHORTCUTS = dict(shortcuts)
CUSTOM_FILE_NAME = "customShortcuts.txt"
CUSTOM_FILE_HEADER = (
    "# UniFlow custom shortcuts. One per line, written as:  //key : replacement\n"
    "# Example:  //hbar : \u210f\n"
)
_HERE = os.path.dirname(os.path.abspath(__file__))


def _legacy_paths():
    """Old locations (current folder / repo folder) used before ~/.uniflow."""
    seen = []
    for folder in (os.getcwd(), _HERE):
        candidate = os.path.abspath(os.path.join(folder, CUSTOM_FILE_NAME))
        if os.path.isfile(candidate) and candidate not in seen:
            seen.append(candidate)
    return seen


def getShortcutsPath():
    """Always ~/.uniflow/customShortcuts.txt, created (and migrated) on first use."""
    config.ensure_home()
    customPath = config.path(CUSTOM_FILE_NAME)
    if not os.path.exists(customPath):
        lines = []
        for legacy in _legacy_paths():
            try:
                with open(legacy, "r", encoding="utf-8") as f:
                    lines += [l.rstrip("\n") for l in f if " : " in l]
            except OSError:
                pass
        try:
            with open(customPath, "w", encoding="utf-8") as f:
                f.write(CUSTOM_FILE_HEADER)
                for line in dict.fromkeys(lines):
                    f.write(line + "\n")
        except OSError as e:
            print(f"Warning: Could not create {customPath}: {e}")
    return customPath


def parseShortcutLines(lines):
    parsed = {}
    for line in lines:
        if line.lstrip().startswith("#") or " : " not in line:
            continue
        key, value = line.split(" : ", 1)
        key, value = key.strip(), value.strip()
        if key and value:
            parsed[key] = value
    return parsed


def customFileMtime():
    try:
        return os.path.getmtime(config.path(CUSTOM_FILE_NAME))
    except OSError:
        return None


def loadShortcuts():
    """Reset to the built-in shortcuts, then layer the custom file on top."""
    path = getShortcutsPath()
    shortcuts.clear()
    shortcuts.update(BUILTIN_SHORTCUTS)
    try:
        with open(path, "r", encoding="utf-8") as f:
            shortcuts.update(parseShortcutLines(f))
    except Exception as e:
        print(f"Warning: Could not load shortcuts from {path}: {e}")


def addCustomShortcut(key, value):
    key, value = key.strip(), value.strip()
    if not key or not value or " : " in key:
        raise ValueError("Shortcut and replacement must be non-empty")
    with open(getShortcutsPath(), "a", encoding="utf-8") as f:
        f.write(f"{key} : {value}\n")
    shortcuts[key] = value


def isShortcut(word):
    #return true if word from returnWord() is exactly one of the shortcuts.
    return word in shortcuts


def getShortcutName(word):
    #return the matching key from the shortcuts dictionary, or None if it isn't one.
    for key in shortcuts:
        if key == word:
            return key
    return None


def getSymbol(key):
    #return the Unicode symbol for a shortcut, e.g. "//alpha" -> "α"
    return shortcuts[key]


def findShortcut(text, otherShortcuts=(), allowAmbiguous=False, skip=None):
    names = tuple(shortcuts) + tuple(otherShortcuts)
    matches = []
    for shortcut in shortcuts:
        start = text.find(shortcut)
        while start != -1:
            matches.append((start, shortcut))
            start = text.find(shortcut, start + 1)

    matches.sort(key=lambda match: (match[0], -len(match[1])))
    for start, shortcut in matches:
        if skip is not None and skip(text, start):
            continue
        typedTail = text[start:]
        if not allowAmbiguous and any(
            len(candidate) > len(typedTail) and candidate.startswith(typedTail)
            for candidate in names
        ):
            continue
        return shortcut, start, start + len(shortcut)
    return None


if __name__ == "__main__":
    #self test
    testWords = ["//alpha", "//Omega", "//reals", "//nope", "alpha", "//ALPHA"]
    for word in testWords:
        if isShortcut(word):
            print(word, "is a shortcut for", getSymbol(word))
        else:
            print(word, "is not a shortcut")