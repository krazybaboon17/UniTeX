"""
frontapp.py - which app is in front, for the "excluded_apps" setting (macOS).

Uses the window list rather than NSWorkspace.frontmostApplication, because the
latter goes stale in a process that does not run a Cocoa event loop.
"""

import sys

try:
    import Quartz
    from AppKit import NSRunningApplication
except Exception:  # not macOS, or PyObjC missing
    Quartz = None


def frontmost_app():
    """Return (bundle_id, name) of the frontmost app, or (None, None)."""
    if Quartz is None:
        return None, None
    try:
        windows = Quartz.CGWindowListCopyWindowInfo(
            Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements,
            Quartz.kCGNullWindowID,
        ) or []
        for w in windows:
            if w.get("kCGWindowLayer", 1) != 0:
                continue
            pid = w.get("kCGWindowOwnerPID")
            app = NSRunningApplication.runningApplicationWithProcessIdentifier_(pid)
            if app is not None:
                return app.bundleIdentifier(), app.localizedName()
            return None, w.get("kCGWindowOwnerName")
    except Exception:
        pass
    return None, None


def is_excluded(excluded_apps):
    """True if the frontmost app matches an entry (bundle id or name, any case)."""
    if not excluded_apps or sys.platform != "darwin":
        return False
    bundle_id, name = frontmost_app()
    wanted = {str(e).strip().lower() for e in excluded_apps}
    return any(x and x.lower() in wanted for x in (bundle_id, name))
