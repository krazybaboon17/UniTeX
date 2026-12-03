#!/bin/bash
# UniFlow install script (macOS / Linux)
#
# Installs UniFlow from this repository's source code into its own virtual
# environment. Nothing is downloaded except the source and its declared
# dependencies (pynput), and no administrator rights (sudo) are needed.
#
#   bash install.sh                 install the latest main branch
#   UNIFLOW_REF=v1.1.0 bash install.sh   install a specific tag or branch
#   bash install.sh --local         install the copy of the repo you are in
set -euo pipefail

REPO_ARCHIVE="https://github.com/krazybaboon17/UniTeX/archive/refs/heads/${UNIFLOW_REF:-main}.zip"
if [[ -n "${UNIFLOW_REF:-}" && "${UNIFLOW_REF}" == v* ]]; then
    REPO_ARCHIVE="https://github.com/krazybaboon17/UniTeX/archive/refs/tags/${UNIFLOW_REF}.zip"
fi
PREFIX="${UNIFLOW_PREFIX:-$HOME/.local/share/uniflow}"
BIN_DIR="$HOME/.local/bin"

if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ python3 is required. On macOS: brew install python (or install from python.org)."
    exit 1
fi
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))'; then
    echo "❌ Python 3.8 or newer is required (found $(python3 --version))."
    exit 1
fi

SOURCE="$REPO_ARCHIVE"
if [[ "${1:-}" == "--local" ]]; then
    SOURCE="$(cd "$(dirname "$0")" && pwd)"
fi

echo "Installing UniFlow into $PREFIX ..."
python3 -m venv "$PREFIX/venv"
"$PREFIX/venv/bin/python" -m pip install --quiet --upgrade pip
"$PREFIX/venv/bin/python" -m pip install --quiet --upgrade "$SOURCE"

mkdir -p "$BIN_DIR"
ln -sf "$PREFIX/venv/bin/uniflow" "$BIN_DIR/uniflow"

echo ""
echo "✅ UniFlow installed: $BIN_DIR/uniflow"
case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "   Add it to your PATH:  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc && source ~/.zshrc" ;;
esac
echo ""
echo "Next steps:"
echo "  uniflow --start                start it now"
echo "  uniflow --install-login-item   start it every time you log in"
echo "  uniflow --list                 see every shortcut"
if [[ "$(uname)" == "Darwin" ]]; then
    echo ""
    echo "macOS will ask for Accessibility and Input Monitoring permission the first"
    echo "time UniFlow runs (System Settings → Privacy & Security). See the README."
fi
