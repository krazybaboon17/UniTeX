# UniFlow

UniFlow is a lightweight global keyboard shortcut expander for math, physics, and science writing. Type shorthand like `//pi`, `//theta`, or `//int`, and UniFlow replaces it instantly with clean, universal Unicode symbols and formatted math expressions.

This project is designed for students, researchers, and anyone who types math frequently and wants a faster way to write equations without leaving the keyboard.

## Design Philosophy: Why Pure Unicode Instead of LaTeX?

A deliberate, core architectural decision of UniFlow is to focus exclusively on standard Unicode math notation rather than generating LaTeX syntax:

- **LaTeX tools already have LaTeX**: Modern technical writing environments (Overleaf, Obsidian, Typst, MS Word Equation Editor, Notion math blocks) already feature native LaTeX input and autocomplete.
- **Everywhere else lacks math tools**: In Google Docs, Discord, Slack, emails, GitHub issues, Jupyter notebook comments, code docstrings, and browser text fields, there is no built-in math compiler.
- **Universal portability**: Unicode symbols are standard characters. Expressions typed with UniFlow can be copied, pasted, and rendered anywhere on any operating system, phone, or browser without needing MathJax, KaTeX, or a TeX distribution.

## What UniFlow does

UniFlow listens for your keystrokes globally and watches for known shortcuts. When it sees a match, it:

- deletes the typed shortcut text
- inserts the symbolic replacement
- keeps your cursor in a usable position

Examples:

- `//pi` → `π`
- `//theta` → `θ`
- `//int` → an interactive integral template (with sub/superscript limits)
- `//sum` → `∑`
- `//frac` → an interactive fraction template

The project supports both direct symbol replacement and interactive math templates for common notation.

## Why this is useful

If you write a lot of math, you probably know the pain of:

- typing out verbose names like `theta`, `times`, or `sqrt`
- hunting for Greek letters in symbol pickers or copy-pasting from Wikipedia
- trying to format fractions, exponents, or integrals in messaging apps, Google Docs, or forum posts

UniFlow makes that much faster by turning a short typed sequence into proper math notation instantly.

## Supported shortcut examples

Core math shortcuts:

- `//alpha` → `α`
- `//beta` → `β`
- `//pi` → `π`
- `//theta` → `θ`
- `//int` → `∫`
- `//sum` → `∑`
- `//prod` → `∏`
- `//sqrt` → `√`
- `//infty` → `∞`
- `//to` → `→`
- `//deg` → `°`

Interactive templates:

- `//frac` → fraction template
- `//pow` → power/superscript template
- `//_` → subscript template
- `//int`, `//oint`, `//iint`, `//iiint` → integral templates (subscript lower limit, superscript upper limit)
- `//sin`, `//cos`, `//tan`, `//ln` → function templates
- `//ddx`, `//ddt` → derivative templates

## How it works

At a high level, UniFlow does this:

1. Captures keyboard input globally.
2. Keeps a small rolling buffer of recent keys.
3. Checks the latest text against a dictionary of known shortcuts.
4. If a shortcut matches, it removes the typed text and inserts the replacement.
5. For templates, it creates an interactive editing flow using the keyboard.

This approach works especially well for fast math typing in text fields and editors.

## Installation

### Option 1: Install script (macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/krazybaboon17/UniTeX/main/install.sh | bash
```

This builds UniFlow from this repository's source into its own environment in
`~/.local/share/uniflow` and links the `uniflow` command into `~/.local/bin`.
It needs Python 3.8+ and does not use `sudo`. Set `UNIFLOW_REF=v1.1.0` to install a
specific release, or run `bash install.sh --local` inside a clone to install that copy.

### Option 2: macOS app

Download `UniFlow-macOS.zip` from the [Releases](https://github.com/krazybaboon17/UniTeX/releases)
page, check it with `shasum -a 256 -c UniFlow-macOS.zip.sha256`, unzip it and open
`UniFlow.app`. It runs in the menu bar (∫). Because the app has its own identity,
macOS's keyboard permissions apply to UniFlow only, not to every Python script.

To build it yourself: `pip install -r requirements.txt pyinstaller pillow && pyinstaller UniFlowApp.spec`.

### Option 3: From a clone

```bash
git clone https://github.com/krazybaboon17/UniTeX.git
cd UniTeX
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -e .
uniflow            # or: python3 runner.py
```

## First-time usage

```text
uniflow                         choose Settings (0) or Start (1)
uniflow --start                 start right away
uniflow --settings              add or view custom shortcuts
uniflow --list [word]           print every shortcut, or those matching a word
uniflow --install-login-item    start UniFlow automatically when you log in
uniflow --uninstall-login-item  stop starting it at login
```

1. Run `uniflow --start`
2. Type a shortcut like `//pi` in any text field. It becomes `π`
3. Type `//?` anywhere to open the full list of shortcuts
4. Press `Esc` to pause or resume, or to cancel a template

When UniFlow is started without a terminal (the app, or at login), it starts
straight away instead of showing the Settings/Start prompt. Only one copy runs at a time.

### Menu bar (macOS)

UniFlow shows a **∫** icon in the menu bar with:

- Pause / Resume
- Show Shortcuts…, Add Shortcut…, Edit Shortcuts File…
- Show Floating Widget (the small status square in the corner of the screen)
- Start at Login
- Quit UniFlow

## Pausing and resuming

UniFlow can be paused with the `Esc` key.

- Press `Esc` once to pause
- Press `Esc` again to resume
- If a math template is active, `Esc` cancels the active template flow

This is useful when you want to type normal text without triggering shortcuts.

## Adding custom shortcuts

Use **Add Shortcut…** in the menu bar, `uniflow --settings`, or edit the file
directly. Custom shortcuts always live in:

```text
~/.uniflow/customShortcuts.txt
```

one per line, in the form `shortcut : value` (lines starting with `#` are ignored):

```text
//dx : dx
//vec : v⃗
//ff : f(x)
```

A running UniFlow notices changes to this file and reloads it automatically.
(Older versions kept a `customShortcuts.txt` in the folder UniFlow was started
from; its entries are copied over the first time.)

## Settings

Optional preferences go in `~/.uniflow/config.json`:

```json
{
  "excluded_apps": ["Terminal", "com.microsoft.VSCode"],
  "show_widget": true
}
```

- `excluded_apps`: apps (by name or bundle identifier) where UniFlow never replaces
  text, for example terminals and code editors (macOS).
- `show_widget`: show the floating status square (also toggled from the menu bar).

UniFlow also ignores `//` inside URLs such as `https://pi.example`.

## Interactive math templates

Some shortcuts trigger a guided template flow instead of a direct replacement.

Examples:

- `//int` → creates an interactive integral template with lower and upper limit boxes
- `//oint` → contour line integral template
- `//iint`, `//iiint` → double and triple integral templates
- `//frac` → creates a fraction template `(numerator)/(denominator)`
- `//pow` → creates a power/superscript template (e.g. `x//pow` -> `x²`)
- `//_` → creates a subscript template (e.g. `x//_` -> `x₁`)
- `//log` → logarithm template with custom base `log_b(x)`
- `//sin`, `//cos`, `//tan`, `//ln` → function templates with parenthesized arguments
- `//ddx`, `//ddt`, `//ddy` → derivative templates

### How to use Interactive Templates Step-by-Step

1. **Trigger the template**: Type the shortcut anywhere (e.g., type `//int` or `//frac`). UniFlow automatically replaces the shortcut with the placeholder structure (e.g. `∫_□^□` or `(□)/(□)`) and selects the first placeholder box `□`.
2. **Type into the highlighted box**: Since the box `□` is automatically selected, simply type your content. For example, in `//int`, type `0` to set the lower limit: `∫_0^□`.
3. **Navigate to the next box**: Press **`Tab`** or the **Right Arrow `→`**. UniFlow will automatically advance to the second box `□` and highlight it for you.
4. **Type the next limit / argument**: Type your content for the second box (e.g. `1` or `b` or `//infty` / `//inf` → `∞`).
5. **Finish and expand**: 
   - Press **`Enter`** at any time to immediately finalize the expression.
   - Alternatively, press **`Tab`** or **`→`** from the last box, or press **`Space`** to complete it.
   - UniFlow automatically formats the limits into clean Unicode superscripts/subscripts (e.g. `∫₀¹` or `∫ₐᵇ`).
6. **Cancel anytime**: If you want to abort the template, press **`Esc`**.

## Common examples

### Greek letters

```text
//alpha  -> α
//beta   -> β
//gamma  -> γ
//theta  -> θ
//pi     -> π
//lambda -> λ
//sigma  -> σ
//omega  -> ω
//Delta  -> Δ
//Omega  -> Ω
``` 

### Calculus & Operations

```text
//int    -> ∫_□^□ (template: formats to ∫₀¹ or ∫ₐᵇ)
//iint   -> ∬_□^□ (double integral template)
//iiint  -> ∭_□^□ (triple integral template)
//oint   -> ∮_□^□ (contour line integral template)
//ddx    -> d/dx(□) (derivative template)
//ddt    -> d/dt(□) (time derivative template)
//dydx   -> dy/dx
//dydt   -> dy/dt
//sum    -> ∑
//prod   -> ∏
//sqrt   -> √
//cbrt   -> ∛(□)
//partial-> ∂
//nabla  -> ∇
//infty  -> ∞
//inf    -> ∞
//deg    -> °
//pm     -> ±
//mp     -> ∓
``` 

### Relations, Arrows & Sets

```text
//to     -> →
//approx -> ≈
//leq    -> ≤
//geq    -> ≥
//neq    -> ≠
//belong -> ∈
//notin  -> ∉
//subset -> ⊂
//supset -> ⊃
//cup    -> ∪
//cap    -> ∩
//Z      -> ℤ (integers)
//R, //reals    -> ℝ
//N, //naturals -> ℕ
//Q, //rationals-> ℚ
//C, //complex  -> ℂ
``` 

## Requirements and permissions

### macOS

UniFlow needs two permissions in **System Settings → Privacy & Security**:

- **Input Monitoring**: to notice shortcuts as you type
- **Accessibility**: to delete the shortcut and type the symbol

Grant them to whatever actually runs UniFlow: `UniFlow.app` if you use the app,
otherwise Python. For Python, the entry macOS checks is usually Homebrew's
`Python.app` (for example
`/opt/homebrew/Cellar/python@3.x/.../Frameworks/Python.framework/Versions/3.x/Resources/Python.app`),
not your terminal or the `python3` command. If you start it at login, the terminal's
permissions do not apply. If the log says `This process is not trusted!`, remove the
old entry, start UniFlow again, and approve the prompt macOS shows.

Permissions given to Python apply to every script run with that Python. Use the app
if you want them limited to UniFlow. After a Python upgrade, macOS may ask again.

### Windows

Windows may require appropriate permissions depending on how the keyboard hook or input injection is handled. If the app is blocked, try running the terminal or app with the appropriate privileges.

## Troubleshooting

### The app is not detecting shortcuts

Check that:

- UniFlow is actually running
- the app is not paused (`Esc` toggles pause)
- the shortcut you typed matches the dictionary exactly
- the text field accepts normal keyboard input

### It replaces text unexpectedly

This is a known limitation of global keyboard listeners. If your shortcut triggers in text you did not intend, pause UniFlow or use `Esc` to cancel the current session.

### It does not work in certain apps

Some apps restrict global keyboard input or use custom input systems. UniFlow works best in standard text fields and browser text areas, but may behave differently in specialized environments.

### Custom shortcuts are not loading

Check `~/.uniflow/customShortcuts.txt`: each line must be `//key : value`, with a space
on both sides of the colon. Run `uniflow --list` to see what UniFlow loaded.

### Where is the log?

When started at login on macOS, output goes to `~/Library/Logs/uniflow.log`.

## Repo structure

- `runner.py`: entry point, command-line options and main loop
- `matching.py`: decides what to do with the typed text (no OS dependencies, unit tested)
- `keyboardInput.py`: keyboard listener and text buffer
- `shortcutDetection.py`: built-in shortcuts and custom shortcut file
- `mathShortcuts.py`: template definitions and expansions
- `mathTyping.py`: interactive template editor
- `widget.py`: macOS menu bar icon and floating status widget
- `ipc.py`: state shared between the main process and the widget
- `config.py`: settings folder (`~/.uniflow`) and `config.json`
- `cheatsheet.py`: `--list` and `//?`
- `loginitem.py`: start at login
- `frontapp.py`: frontmost-app check for `excluded_apps`
- `install.sh`: install from source
- `UniFlowApp.spec` / `UniFlow.spec`: PyInstaller builds (macOS app / single binary)
- `tests/`: pytest suite, run by GitHub Actions on every push

## Development notes

```bash
python3 -m pip install -e . pytest
python3 -m pytest -q
```

Tests use a temporary settings folder (`UNIFLOW_HOME`), never your real `~/.uniflow`.
Tagging a release (`git tag v1.2.0 && git push --tags`) builds `UniFlow.app` and
publishes it with a SHA-256 checksum (`.github/workflows/release.yml`).

## License

This project is distributed under the repository's existing licensing terms.

