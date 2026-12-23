"""
loginitem.py - start UniFlow automatically when you log in.

    uniflow --install-login-item     turn on
    uniflow --uninstall-login-item   turn off

macOS: a LaunchAgent in ~/Library/LaunchAgents (log: ~/Library/Logs/uniflow.log).
Linux: an XDG autostart entry in ~/.config/autostart.
"""

import os
import plistlib
import shlex
import sys

LABEL = "com.uniflow.autostart"
MAC_PLIST = os.path.expanduser(f"~/Library/LaunchAgents/{LABEL}.plist")
MAC_LOG = os.path.expanduser("~/Library/Logs/uniflow.log")
LINUX_DESKTOP = os.path.expanduser("~/.config/autostart/uniflow.desktop")


def supported():
    return sys.platform == "darwin" or sys.platform.startswith("linux")


def launch_command():
    """The command that starts this copy of UniFlow without prompting."""
    if getattr(sys, "frozen", False):
        return [sys.executable, "--start"]
    runner = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runner.py")
    return [sys.executable, runner, "--start"]


def _target():
    return MAC_PLIST if sys.platform == "darwin" else LINUX_DESKTOP


def is_installed():
    return supported() and os.path.exists(_target())


def install():
    if not supported():
        raise RuntimeError("Start at login is only supported on macOS and Linux.")
    cmd = launch_command()
    os.makedirs(os.path.dirname(_target()), exist_ok=True)
    if sys.platform == "darwin":
        plist = {
            "Label": LABEL,
            "ProgramArguments": cmd,
            "WorkingDirectory": os.path.expanduser("~"),
            "RunAtLoad": True,
            # Restart after a crash, but not after you choose Quit.
            "KeepAlive": {"SuccessfulExit": False},
            "LimitLoadToSessionType": "Aqua",
            "StandardOutPath": MAC_LOG,
            "StandardErrorPath": MAC_LOG,
        }
        with open(MAC_PLIST, "wb") as f:
            plistlib.dump(plist, f)
    else:
        with open(LINUX_DESKTOP, "w", encoding="utf-8") as f:
            f.write(
                "[Desktop Entry]\n"
                "Type=Application\n"
                "Name=UniFlow\n"
                "Comment=Unicode math shortcut expander\n"
                f"Exec={' '.join(shlex.quote(c) for c in cmd)}\n"
                "X-GNOME-Autostart-enabled=true\n"
            )
    return _target()


def uninstall():
    """Remove the login item. Does not stop a copy that is already running."""
    target = _target()
    if os.path.exists(target):
        os.remove(target)
        return target
    return None
