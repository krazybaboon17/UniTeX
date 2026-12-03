# -*- mode: python ; coding: utf-8 -*-
#
# Builds UniFlow.app for macOS: a menu bar app with its own bundle identity,
# so macOS's Accessibility / Input Monitoring permissions apply to UniFlow
# alone instead of to every script run with the same Python.
#
#   pip install -r requirements.txt pyinstaller pillow
#   pyinstaller UniFlowApp.spec          ->  dist/UniFlow.app
#
# Signing: by default the app is ad-hoc signed, which works on the machine
# that built it, but macOS ties the granted permissions to that exact build, so
# users must re-grant them after each update, and Gatekeeper warns on other
# Macs. To distribute it, sign with an Apple Developer ID and notarize it, e.g.
#   UNIFLOW_CODESIGN_IDENTITY="Developer ID Application: Name (TEAMID)" pyinstaller UniFlowApp.spec
#   xcrun notarytool submit UniFlow.zip --keychain-profile <profile> --wait
#   xcrun stapler staple dist/UniFlow.app
import os

VERSION = "1.1.0"
BUNDLE_ID = "com.uniflow.app"
SIGN_ID = os.environ.get("UNIFLOW_CODESIGN_IDENTITY") or None

a = Analysis(
    ['runner.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['widget', 'ipc', 'config', 'matching', 'cheatsheet', 'frontapp', 'loginitem'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='uniflow',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=SIGN_ID,
    entitlements_file=None,
)

coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='UniFlow')

app = BUNDLE(
    coll,
    name='UniFlow.app',
    icon='logo.png',
    bundle_identifier=BUNDLE_ID,
    version=VERSION,
    info_plist={
        'CFBundleName': 'UniFlow',
        'CFBundleDisplayName': 'UniFlow',
        'CFBundleShortVersionString': VERSION,
        # Menu bar app: no Dock icon.
        'LSUIElement': True,
        'NSHumanReadableCopyright': 'UniFlow contributors',
    },
)
