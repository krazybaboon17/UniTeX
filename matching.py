"""
matching.py - decides what to do with the text typed so far.

This is the core of UniFlow with no keyboard or OS dependencies, so it can be
unit tested. runner.py feeds it the current buffer each time a key is pressed
and carries out the Action it returns.
"""

import shortcutDetection
import mathShortcuts

# A shortcut that is also the start of a longer one (//inf vs //infty) waits
# this long for more typing before it is expanded.
PENDING_DELAY = 0.4

CHEATSHEET_TRIGGER = "//?"


class Action:
    """What the runner should do.

    kind:
      "replace"     erase `erase`, type `insert`
      "template"    erase `erase`, start template `name` (with `prefix`)
      "cheatsheet"  erase `erase`, open the shortcut list
    `keep` is what the text buffer should contain afterwards.
    """

    def __init__(self, kind, erase="", insert="", keep="", name=None, prefix=""):
        self.kind = kind
        self.erase = erase
        self.insert = insert
        self.keep = keep
        self.name = name
        self.prefix = prefix

    def __repr__(self):
        return f"Action({self.kind!r}, erase={self.erase!r}, insert={self.insert!r}, keep={self.keep!r}, name={self.name!r}, prefix={self.prefix!r})"


def in_url_or_path(text, start):
    """True when the // at `start` belongs to a URL like https://pi.com."""
    before = text[:start]
    token = before.split(" ")[-1] if before else ""
    return token.endswith(":") or "://" in token


class Engine:
    def __init__(self, pending_delay=PENDING_DELAY):
        self.pending_delay = pending_delay
        self.reset()

    def reset(self):
        self.pending_word = None
        self.pending_since = None

    def wake_in(self, now):
        """Seconds until a pending ambiguous shortcut should be decided."""
        if self.pending_since is None:
            return None
        return max(0.0, self.pending_since + self.pending_delay - now)

    def step(self, word, now):
        """Return an Action for the current buffer, or None to do nothing."""
        if word.endswith(CHEATSHEET_TRIGGER):
            self.reset()
            return Action("cheatsheet", erase=CHEATSHEET_TRIGGER, keep="")

        shortcuts = shortcutDetection.shortcuts
        templates = mathShortcuts.templates
        skip = in_url_or_path

        match = shortcutDetection.findShortcut(word, otherShortcuts=templates, skip=skip)
        templateMatch = None
        if match is None:
            templateMatch = mathShortcuts.findTemplate(word, shortcuts, skip=skip)

        if match is None and templateMatch is None:
            pendingMatch = shortcutDetection.findShortcut(
                word, otherShortcuts=templates, allowAmbiguous=True, skip=skip
            )
            pendingTemplate = False
            if pendingMatch is None:
                pendingMatch = mathShortcuts.findTemplate(
                    word, shortcuts, allowAmbiguous=True, skip=skip
                )
                pendingTemplate = pendingMatch is not None

            if pendingMatch is None:
                self.reset()
            elif word != self.pending_word:
                self.pending_word = word
                self.pending_since = now
            elif now - self.pending_since >= self.pending_delay:
                if pendingTemplate:
                    templateMatch = pendingMatch
                else:
                    match = pendingMatch
                self.reset()
        else:
            self.reset()

        if match is not None:
            shortcut, start, end = match
            suffix = word[end:]
            return Action(
                "replace",
                erase=shortcut + suffix,
                insert=shortcutDetection.getSymbol(shortcut) + suffix,
                keep=suffix,
                name=shortcut,
            )

        if templateMatch is not None:
            template, start, end = templateMatch
            prefix = word[:start]
            suffix = word[end:]
            usesPrefix = template in ("//pow", "//_") and bool(prefix)
            return Action(
                "template",
                erase=template + suffix,
                keep=suffix,
                name=template,
                prefix=prefix if usesPrefix else "",
            )

        return None
