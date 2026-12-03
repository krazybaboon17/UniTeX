import plistlib
import sys

import runner


def test_flags_parse():
    assert runner.parse_args(["--start"]).start
    assert runner.parse_args(["--list"]).list == ""
    assert runner.parse_args(["--list", "arrow"]).list == "arrow"


def test_list_filters(capsys):
    assert runner.main(["--list", "arrow"]) == 0
    out = capsys.readouterr().out
    assert "//Rightarrow" in out and "//alpha" not in out


def test_login_item_install_and_remove(tmp_path, monkeypatch):
    import loginitem
    plist = tmp_path / "agent.plist"
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(loginitem, "MAC_PLIST", str(plist))
    loginitem.install()
    data = plistlib.loads(plist.read_bytes())
    assert data["RunAtLoad"] is True
    assert data["ProgramArguments"][-1] == "--start"
    assert loginitem.is_installed()
    loginitem.uninstall()
    assert not plist.exists()
