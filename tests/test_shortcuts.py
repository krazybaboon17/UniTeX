import os

import shortcutDetection as sd


def test_custom_file_lives_in_uniflow_home():
    path = sd.getShortcutsPath()
    assert path == os.path.join(os.environ["UNIFLOW_HOME"], "customShortcuts.txt")
    assert os.path.exists(path)


def test_path_does_not_depend_on_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert os.path.dirname(sd.getShortcutsPath()) == os.environ["UNIFLOW_HOME"]


def test_legacy_file_is_migrated(tmp_path, monkeypatch):
    (tmp_path / "customShortcuts.txt").write_text("//ff : f(x)\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    sd.loadShortcuts()
    assert sd.shortcuts["//ff"] == "f(x)"


def test_add_and_reload():
    sd.addCustomShortcut("//hb", "ℏ")
    sd.shortcuts.clear()
    sd.loadShortcuts()
    assert sd.shortcuts["//hb"] == "ℏ"
    assert sd.shortcuts["//pi"] == "π"  # built-ins restored on reload


def test_reload_drops_removed_custom_shortcut():
    sd.addCustomShortcut("//tmp", "T")
    with open(sd.getShortcutsPath(), "w", encoding="utf-8") as f:
        f.write("# empty\n")
    sd.loadShortcuts()
    assert "//tmp" not in sd.shortcuts


def test_comments_and_bad_lines_ignored():
    assert sd.parseShortcutLines(["# //a : b", "nonsense", "//x : y", "//z :  "]) == {"//x": "y"}


def test_empty_custom_shortcut_rejected():
    import pytest
    with pytest.raises(ValueError):
        sd.addCustomShortcut("//x", "  ")
