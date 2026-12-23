"""Runs the real main loop with fake keyboard modules.

Guards against the main-loop bug where shortcut handling sat outside
`while listener.is_alive()` and nothing was ever replaced.
"""
import sys
import threading
import types

import runner


def install_fakes(monkeypatch, typed):
    calls = {"deleted": [], "typed": []}
    activity = threading.Event()
    activity.set()

    class Listener:
        def __init__(self):
            self.checks = 0

        def is_alive(self):
            self.checks += 1
            return self.checks <= 3

        def stop(self):
            pass

    kb = types.SimpleNamespace(
        activity=activity, paused=False, charList=list(typed), cursorPosition=0,
        startListener=Listener,
        returnWord=lambda: "".join(kb.charList),
        setWord=lambda w: kb.charList.__setitem__(slice(None), list(w)),
        toggle_pause=lambda **k: None, set_paused_state=lambda *a, **k: None,
    )
    kb.charList = list(typed)
    fakes = {
        "keyboardInput": kb,
        "deletingShortcut": types.SimpleNamespace(deleteShortcut=calls["deleted"].append),
        "writingValue": types.SimpleNamespace(writeValue=calls["typed"].append),
        "mathTyping": types.SimpleNamespace(isActive=lambda: False, start=lambda *a, **k: None),
        "frontapp": types.SimpleNamespace(is_excluded=lambda apps: False),
        "widget": types.SimpleNamespace(launch_overlay=lambda **k: None),
    }
    for name, mod in fakes.items():
        monkeypatch.setitem(sys.modules, name, mod)
    # run() resets the buffer before starting; put the typed text back afterwards.
    original_start = kb.startListener

    def start():
        kb.charList[:] = list(typed)
        return original_start()
    kb.startListener = start
    monkeypatch.setattr(runner.signal, "signal", lambda *a: None)
    return calls


def test_loop_replaces_shortcut(monkeypatch):
    calls = install_fakes(monkeypatch, "//pi")
    assert runner.run() == 0
    assert calls["deleted"] == ["//pi"]
    assert calls["typed"] == ["π"]
