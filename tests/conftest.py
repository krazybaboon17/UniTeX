import os
import sys
import tempfile

# Keep tests away from the real ~/.uniflow. Must happen before UniFlow modules
# are imported, since ipc computes its paths at import time.
os.environ["UNIFLOW_HOME"] = tempfile.mkdtemp(prefix="uniflow-test-")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_shortcuts():
    import shortcutDetection
    custom = os.path.join(os.environ["UNIFLOW_HOME"], "customShortcuts.txt")
    if os.path.exists(custom):
        os.remove(custom)
    shortcutDetection.shortcuts.clear()
    shortcutDetection.shortcuts.update(shortcutDetection.BUILTIN_SHORTCUTS)
    yield
