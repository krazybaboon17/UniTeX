"""
runner.py - UniFlow entry point.

    uniflow                         interactive: choose Settings or Start
    uniflow --start                 start right away (used at login / by the .app)
    uniflow --settings              add or view custom shortcuts
    uniflow --list [QUERY]          print the shortcut cheat sheet
    uniflow --install-login-item    start UniFlow automatically at login
    uniflow --uninstall-login-item  stop starting it at login

With no option and no terminal attached (double-clicked app, launch agent),
UniFlow starts directly instead of waiting for an answer that never comes.
"""

import argparse
import os
import signal
import sys
import time

import config
import ipc
import shortcutDetection

# Longest the main loop sleeps without a key press, so it still notices the
# listener stopping or the custom shortcut file changing.
IDLE_WAKE = 1.0


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="uniflow", description="Unicode math shortcut expander.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--start", action="store_true", help="start without the startup prompt")
    group.add_argument("--settings", action="store_true", help="add or view custom shortcuts")
    group.add_argument("--list", nargs="?", const="", metavar="QUERY", help="print the shortcut list (optionally filtered)")
    group.add_argument("--install-login-item", action="store_true", help="start UniFlow when you log in")
    group.add_argument("--uninstall-login-item", action="store_true", help="stop starting UniFlow at login")
    # Internal: how the main process launches the widget / menu bar process.
    parser.add_argument("--widget", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--parent-pid", type=int, help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def settings_menu():
    print("\n--- Settings ---")
    print("UniFlow is dedicated to universal Unicode math symbols and interactive templates.")
    print("Note: LaTeX is intentionally omitted—modern LaTeX editors have native support,")
    print("while UniFlow brings portable math to any app, browser, or editor without a compiler.\n")

    while True:
        choice = input("Enter [1] to add shortcut, [2] to view custom shortcuts, or [0] to finish settings: ").strip()
        if choice == "0":
            return
        elif choice == "1":
            key = input("Enter shortcut (e.g. //hbar): ").strip()
            value = input("Enter replacement symbol (e.g. ℏ): ").strip()
            try:
                shortcutDetection.addCustomShortcut(key, value)
                print(f"Shortcut added: {key} -> {value}")
                if ipc.running_runner_pid():
                    ipc.send_command("reload")
                    print("The running UniFlow picked it up.")
                print()
            except ValueError:
                print("Shortcut and value cannot be empty.\n")
        elif choice == "2":
            shortcutsFile = shortcutDetection.getShortcutsPath()
            print(f"\nCustom shortcuts from {shortcutsFile}:")
            try:
                with open(shortcutsFile, "r", encoding="utf-8") as f:
                    lines = [l.strip() for l in f if l.strip() and not l.lstrip().startswith("#")]
                if lines:
                    for l in lines:
                        print(f"  {l}")
                else:
                    print("  (No custom shortcuts found)")
            except Exception as e:
                print(f"  (Could not read shortcuts: {e})")
            print()
        else:
            print("Invalid input. Please enter 0, 1, or 2.\n")


def ask(prompt, allowed):
    answer = input(prompt).strip().lower()
    while answer not in allowed:
        print("Invalid input")
        answer = input(prompt).strip().lower()
    return answer


def main(argv=None):
    # Write log lines immediately even when output goes to a file (login item).
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(line_buffering=True)
        except Exception:
            pass
    args = parse_args(sys.argv[1:] if argv is None else argv)

    if args.widget:
        import widget
        widget.run_standalone(parent_pid=args.parent_pid)
        return 0

    if args.list is not None:
        import cheatsheet
        print(cheatsheet.build_text(args.list or None), end="")
        return 0

    if args.install_login_item or args.uninstall_login_item:
        import loginitem
        if args.install_login_item:
            path = loginitem.install()
            print(f"UniFlow will start when you log in ({path}).")
            print("To start it now as well, run: uniflow --start")
        else:
            path = loginitem.uninstall()
            print(f"Removed {path}." if path else "UniFlow was not set to start at login.")
        return 0

    if args.settings:
        settings_menu()
        if ask("Start UniFlow now? (y/n): ", ("y", "n")) == "n":
            return 0
    elif not args.start and sys.stdin.isatty():
        if ask("Enter 0 for Settings, Enter 1 for Start: ", ("0", "1")) == "0":
            settings_menu()
            if ask("Start UniFlow now? (y/n): ", ("y", "n")) == "n":
                return 0

    return run()


def run():
    # Imported here so --list / --settings work without keyboard access.
    import keyboardInput
    import deletingShortcut
    import writingValue
    import mathTyping
    import matching
    import frontapp

    other = ipc.running_runner_pid()
    if other:
        print(f"[UniFlow] Already running (pid {other}). Not starting a second copy.")
        return 0

    runner_pid = os.getpid()
    ipc.init_session(runner_pid=runner_pid, paused=False)
    listener = None

    def wake(signum, frame):
        # A command is waiting in the command file; the loop applies it.
        keyboardInput.activity.set()

    def quit_now(signum, frame):
        print("\n[UniFlow] Quit requested. Exiting...")
        if listener:
            try:
                listener.stop()
            except Exception:
                pass
        ipc.cleanup()
        os._exit(0)

    if hasattr(signal, "SIGUSR1"):
        signal.signal(signal.SIGUSR1, wake)
    signal.signal(signal.SIGTERM, quit_now)

    settings = config.load()
    if sys.platform == "darwin":
        # Menu bar icon + optional floating widget (separate process: AppKit
        # needs its own main thread and event loop).
        try:
            import widget
            widget.launch_overlay(parent_pid=runner_pid)
        except Exception:
            pass

    shortcutDetection.loadShortcuts()
    customMtime = shortcutDetection.customFileMtime()
    keyboardInput.charList.clear()
    keyboardInput.cursorPosition = 0
    listener = keyboardInput.startListener()
    engine = matching.Engine()

    print("UniFlow is running in the background. Press Esc to pause.")
    print("\n")

    def apply_command(cmd):
        nonlocal settings
        if cmd == "quit":
            quit_now(None, None)
        elif cmd == "toggle_pause":
            keyboardInput.toggle_pause(from_source="widget")
        elif cmd == "pause":
            keyboardInput.set_paused_state(True, from_source="widget")
        elif cmd == "resume":
            keyboardInput.set_paused_state(False, from_source="widget")
        elif cmd == "reload":
            shortcutDetection.loadShortcuts()
            settings = config.load()
            print("[UniFlow] Reloaded shortcuts and settings.")

    timeout = IDLE_WAKE
    try:
        while listener.is_alive():
            keyboardInput.activity.wait(timeout)
            keyboardInput.activity.clear()
            timeout = IDLE_WAKE

            cmd_data = ipc.pop_command()
            if cmd_data:
                apply_command(cmd_data.get("cmd"))

            mtime = shortcutDetection.customFileMtime()
            if mtime != customMtime:
                customMtime = mtime
                shortcutDetection.loadShortcuts()

            if keyboardInput.paused or mathTyping.isActive():
                engine.reset()
                continue

            action = engine.step(keyboardInput.returnWord(), time.monotonic())
            wait = engine.wake_in(time.monotonic())
            if wait is not None:
                timeout = min(timeout, wait + 0.01)
            if action is None:
                continue

            if frontapp.is_excluded(settings.get("excluded_apps")):
                keyboardInput.setWord("")
                engine.reset()
                continue

            if action.kind == "replace":
                print(action.name, "is a shortcut for", shortcutDetection.getSymbol(action.name))
                deletingShortcut.deleteShortcut(action.erase)
                writingValue.writeValue(action.insert)
                keyboardInput.setWord(action.keep)
            elif action.kind == "template":
                print(action.name, "is a math template")
                deletingShortcut.deleteShortcut(action.erase)
                keyboardInput.setWord(action.keep)
                mathTyping.start(action.name, action.keep, prefix=action.prefix)
            elif action.kind == "cheatsheet":
                import cheatsheet
                deletingShortcut.deleteShortcut(action.erase)
                keyboardInput.setWord(action.keep)
                cheatsheet.open_cheatsheet()
    except KeyboardInterrupt:
        print("\n[UniFlow] Interrupted by user. Exiting...")
    finally:
        print("[UniFlow] Stopping listener and cleaning up...")
        if listener:
            try:
                listener.stop()
            except Exception:
                pass
        ipc.cleanup()
    return 0


if __name__ == "__main__":
    sys.exit(main())
