<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="SmileyyHub icon">
</p>

<h1 align="center">SmileyyHub</h1>

<p align="center">
  <b>One library for all my apps, for macOS and Windows.</b><br>
  Install Downloadly, Clipzy, UsefulBar and the rest as modules with one click, then open, update and configure them from a single window.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/SmileyyHub/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/SmileyyHub?label=release&color=ff2a3d" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/macOS-12%2B-111?logo=apple" alt="macOS 12+">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/PySide6-Qt%206.8-41CD52?logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/modules-16-ff2a3d" alt="16 modules">
  <a href="https://github.com/SmileyyPK/SmileyyHub/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/SmileyyHub/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/#hub"><b>smileyypk.github.io</b></a> · all my apps in one place, with a live demo of the hub
</p>

<p align="center">
  <img src="docs/discover.jpg" alt="SmileyyHub: the Discover list with all modules ready to install" width="860">
</p>

---

## At a glance

| Where | What you do | What happens |
|---|---|---|
| **Discover** | click **Install · 85 MB** | The hub downloads the right file for your system from GitHub Releases, checks its SHA-256 checksum and installs the module in seconds. |
| **Library** | click **Open** / **Stop** | The module starts or quits. A green **Running** pill shows what is on right now, even copies started from `/Applications`. |
| **Module name** | click it | The module's page: its **keyboard shortcut first**, then screenshots, how to use it (from its README) and system requirements. |
| **⚙** next to a module | click it | Start it with the hub, automatic updates, version and **What's new**, **Open full settings**, uninstall. |
| **Updates** | **Update** / **Update all** | New versions install while the module is closed; with automatic updates on, you don't have to click anything. |
| **⌘K** / **Ctrl+K** | type | Search every module by name, description or shortcut. **⌘1–4** switch sections. |

The interface is in **English** by default; **Polski** is one click away in **Settings**.

## Contents

- [Features](#-features)
- [Modules](#-modules)
- [Download](#-download)
- [First launch](#first-launch)
- [How to use](#how-to-use)
- [Keyboard shortcuts](#keyboard-shortcuts)
- [Settings](#settings)
- [Privacy and security](#privacy-and-security)
- [Troubleshooting](#troubleshooting)
- [Build from source](#build-from-source)
- [Architecture](#architecture)
- [Adding a new app to the hub](#adding-a-new-app-to-the-hub)
- [Releasing a new version](#releasing-a-new-version)
- [Uninstall](#uninstall)
- [License](#license)

## ✨ Features

| | Feature | What it means |
|:---:|---|---|
| 📦 | **One-click install** | No GitHub, no picking between Apple Silicon, Intel and Windows files: the hub chooses, downloads and installs. |
| 🔒 | **Verified downloads** | Every file is checked against the SHA-256 digest GitHub publishes for it. A damaged download is thrown away. |
| 🔄 | **Updates itself** | A new SmileyyHub is downloaded, verified and swapped in with one click; the hub restarts on its own. |
| ♻️ | **Safe updates** | A new version is unpacked next to the old one and swapped in only when it is complete. An interrupted update never breaks a module. |
| 🟢 | **Live status** | Running, Ready, Update or Get for every module, refreshed every few seconds. |
| 🔄 | **Fresh versions** | New releases show up quickly: checked at start, every 10 minutes and whenever you come back to the window (if over a minute has passed). A check takes a fraction of a second. |
| ⌨️ | **Shortcut first** | Every module page starts with its main keyboard shortcut (macOS and Windows), then the other shortcuts. |
| 🖼️ | **Module pages** | Screenshots, step-by-step usage taken from the module's README and system requirements with real download sizes. |
| ⚙️ | **Settings from one place** | Each module's own settings window opens straight from the hub. |
| 🚀 | **Start at login** | The hub can start chosen modules when you log in and install pending updates, without opening a window. |
| 🌍 | **English and Polish** | One switch for the hub; modules follow the same language. |
| 🪟 | **Glass look** | Black and red, frosted-glass panels and a soft colour glow in each module's own hue. |

## 🧩 Modules

| Module | What it does | Main shortcut (macOS / Windows) |
|---|---|---|
| [PocketDeck](https://github.com/SmileyyPK/PocketDeck) | Customize phone controls for slides, media, live widgets and macros | Pair by QR from a trusted network |
| [Downloadly](https://github.com/SmileyyPK/Downloadly) | YouTube videos and music as MP3, MP4, OGG or WAV | `⌘V` / `Ctrl+V` paste a link |
| [See The Music](https://github.com/SmileyyPK/SeeTheMusic) | A song as a printable poster | `⌘O` / `Ctrl+O` choose a track |
| [Repopolis](https://github.com/SmileyyPK/Repopolis) | Your GitHub code as a 3D city wallpaper | menu bar / tray |
| [MacFriend](https://github.com/SmileyyPK/MacFriend) | Spark, a pixel-art dragon above your Dock or taskbar | double-click the dragon |
| [UsefulBar](https://github.com/SmileyyPK/UsefulBar) | A quick-action bar like Spotlight or Raycast | `⌥Space` / `Alt+Space` |
| [FastQR](https://github.com/SmileyyPK/FastQR) | Clipboard to QR code, and a QR scanner for the screen | `⌃⌥Q` / `Ctrl+Alt+Q` |
| [Clipzy](https://github.com/SmileyyPK/Clipzy) | Clipboard manager with history | `⌃⌘V` / `Ctrl+Alt+V` |
| [TranslateIT](https://github.com/SmileyyPK/TranslateIT) | Translate the selected text next to your cursor | `⌃⌘T` / `Ctrl+Alt+T` |
| [ClassPing](https://github.com/SmileyyPK/ClassPing) | Substitutions from Librus, sent to Discord | works on its own |
| [SweepIT](https://github.com/SmileyyPK/SweepIT) | Tidies Downloads and Desktop, undo in one click | `⌘Z` / `Ctrl+Z` undo |
| [WhatsRunning](https://github.com/SmileyyPK/WhatsRunning) | Activity monitor with history, spikes, alerts and a 24-hour timeline | `⌘1–5` / `Ctrl+1–5` sections |
| [NetLens](https://github.com/SmileyyPK/NetLens) | Network analyzer: devices, map, delay and loss, DNS test, traceroute, speed test and a timeline of outages | `⌘R` / `Ctrl+R` scan |
| [RetroHubby](https://github.com/SmileyyPK/RetroHubby) | Party games on the big screen with phones as the controllers | join with a QR code |
| [WindowHop](https://github.com/SmileyyPK/WindowHop) | Window layouts as workspaces, switched with one shortcut | `⌃⌥D` / `Ctrl+Alt+D` |
| [Stickyy](https://github.com/SmileyyPK/Stickyy) | Sticky notes always on top, with reminders | `⌃⌥K` / `Ctrl+Alt+K` new note |

The list comes from [`smileyyhub/assets/catalog.json`](smileyyhub/assets/catalog.json). The hub downloads the newest
catalog at start, so texts and screenshots can change without a hub update.

## 📥 Download

Ready-made builds, no Python needed, are in [Releases](https://github.com/SmileyyPK/SmileyyHub/releases/latest):

| System | File |
|---|---|
| macOS – Apple Silicon (M1 and newer) | [SmileyyHub-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/SmileyyHub/releases/latest/download/SmileyyHub-macOS-AppleSilicon.zip) |
| macOS – Intel | [SmileyyHub-macOS-Intel.zip](https://github.com/SmileyyPK/SmileyyHub/releases/latest/download/SmileyyHub-macOS-Intel.zip) |
| Windows 10 and 11 (64-bit) | [SmileyyHub-Windows.exe](https://github.com/SmileyyPK/SmileyyHub/releases/latest/download/SmileyyHub-Windows.exe) |

Not sure which processor your Mac has?  menu → **About This Mac**: “Apple M…” is Apple Silicon, “Intel” is Intel.

## First launch

The app isn't signed with a paid Apple or Microsoft certificate, so the system asks once:

- **macOS:** unzip, drag **SmileyyHub.app** into **Applications** and open it. When macOS says it can't verify the app,
  go to **System Settings → Privacy & Security** and click **Open Anyway**.
- **Windows:** run **SmileyyHub-Windows.exe**. On the blue “Windows protected your PC” screen click **More info → Run anyway**.

Modules installed by the hub don't ask again: the hub downloads them itself, so they carry no “downloaded from the
internet” flag.

## How to use

<p align="center">
  <img src="docs/detail-stm.jpg" alt="A module page: keyboard shortcut, screenshots, how to use it and requirements" width="860">
</p>

1. Open **Discover** and click **Install** next to a module. The button shows the progress; a message confirms when it is done.
2. Go to **Library**. Click **Open** to start the module, **Stop** to quit it.
3. Click a **module name** to see its page: the shortcut, screenshots, how to use it and what it needs.
4. Click **⚙** for the module's sheet: **Start with SmileyyHub**, **Automatic updates**, **Open full settings** and **Uninstall module**.
5. When a module has a new version, **Updates** shows a red badge. Click **Update**, or let automatic updates do it.
6. **Update SmileyyHub automatically** installs checksum-verified updates and restarts the hub when no module
   installation is active. It initially follows your existing module update preference. You can turn it off
   separately in Settings. **Check for updates** refreshes the catalog and shows an **Update now** card
   when a newer hub is available. Running modules keep running.

<p align="center">
  <img src="docs/sheet.jpg" alt="The module sheet with its own settings" width="640">
</p>

## Keyboard shortcuts

| macOS | Windows | Action |
|---|---|---|
| `⌘K` or `⌘F` | `Ctrl+K` or `Ctrl+F` | search modules |
| `Esc` | `Esc` | close the module sheet, go back from a module page, clear the search |
| `⌘1` … `⌘4` | `Ctrl+1` … `Ctrl+4` | Library, Discover, Updates, Settings |
| `⌘,` | `Ctrl+,` | Settings |
| `⌘R` | `Ctrl+R` | check GitHub for new module versions now |
| `Tab` / `Enter` / `Space` | `Tab` / `Enter` / `Space` | move between controls and activate them (also module names) |

## Settings

| Setting | Default | What it does |
|---|---|---|
| Launch at login | off | Starts the hub in the background at login: modules marked **Start with SmileyyHub** start, pending updates install, no window opens. |
| Update modules automatically | on | New module versions install while the module is closed. Can be turned off per module in its sheet. |
| Notifications | on | A system notification when an install or update finishes while the window is in the background. |
| Language | English | English or Polski for the hub and the modules it starts. |
| Modules folder | – | Where modules live; **Show** opens it. |

Settings are stored in `~/Library/Application Support/SmileyyHub/settings.json` (macOS) or
`%APPDATA%\SmileyyHub\settings.json` (Windows). Modules live in `~/Library/Application Support/SmileyyHub/Modules`
or `%LOCALAPPDATA%\SmileyyHub\Modules`.

## Privacy and security

- **No accounts, no analytics.** The hub only talks to GitHub: `raw.githubusercontent.com` for the catalog,
  `github.com` for each module's newest version number (the `/releases/latest` redirect), `api.github.com` for
  file details only when a version changes and for hub updates, and GitHub's download servers for the files.
  That keeps frequent checks far below GitHub's limit of 60 API requests an hour.
  When that limit is used up anyway, **Check for updates** reads the hub's own newest version from github.com too.
  The requests carry no data about you; the User-Agent is just `SmileyyHub`.
- **Checksums.** Downloads are verified against the SHA-256 digest GitHub publishes for each release file.
- **Only my own repositories.** The catalog can only point at `github.com/SmileyyPK/...`, and a module from a newer
  catalog appears only once the hub itself ships its icon.
- **Modules run as separate programs.** Each one keeps its own settings and data; uninstalling a module from the hub
  removes the program, not its settings.

## Troubleshooting

| Problem | Fix |
|---|---|
| “Couldn't install … the download failed” | Check your internet and click **Try again**. GitHub may also be limiting requests for an hour. |
| “… the downloaded file is damaged” | The checksum didn't match. Try again; if it repeats, report it in [Issues](https://github.com/SmileyyPK/SmileyyHub/issues). |
| A module shows **Running** but you didn't open it | It runs from somewhere else, e.g. your own copy in `/Applications`. **Stop** quits it too. |
| Sizes and versions say “checking…” | The hub is offline. It shows the catalog it was built with and the last versions it saw. |
| macOS: a module asks for permissions | That's the module itself (e.g. TranslateIT needs Accessibility, FastQR Screen Recording). Allow it in System Settings. |
| **Update now** opens the browser instead | The hub can't write to its own folder (e.g. macOS started it from a temporary copy because it was never moved out of Downloads). Move it to Applications once, or replace it by hand with the downloaded file. |
| Windows: SmartScreen warns about the hub | See [First launch](#first-launch). Modules installed by the hub start without the warning. |

## Build from source

You need **Python 3.12**. On macOS keep the virtual environment outside `~/Desktop` (macOS privacy protection can stop
Qt from loading its plugins there).

```bash
git clone https://github.com/SmileyyPK/SmileyyHub.git
cd SmileyyHub
python3.12 -m venv ~/.venvs/smileyyhub
~/.venvs/smileyyhub/bin/pip install -r requirements-dev.txt
~/.venvs/smileyyhub/bin/python -m pytest          # 65 tests: catalog, downloads, installer, self-update, window
~/.venvs/smileyyhub/bin/python -m smileyyhub       # run the app
```

Packaged build (with a smoke test of the packaged app):

```bash
~/.venvs/smileyyhub/bin/pip install "pyinstaller>=6.10"
~/.venvs/smileyyhub/bin/python packaging/build.py   # dist/upload/SmileyyHub-macOS-AppleSilicon.zip or -Windows.exe
```

## Architecture

```
smileyyhub/
├── app.py            start: single window per user, --settings, --background (login), --language
├── catalog.py        catalog.json (bundled + refreshed from GitHub) and each module's latest release
├── modules.py        Manager: verified install/update with atomic swap, launch, stop, running detection, uninstall
├── net.py            GitHub requests and streamed downloads with progress, cancel and SHA-256
├── settings.py       hub and per-module settings (JSON, atomic save)
├── autostart.py      launch at login (LaunchAgent on macOS, Run key on Windows)
├── updates.py        update check for the hub itself (same module as in every other app)
├── selfupdate.py     the hub updating itself: verified download, swap after quitting, restart
├── i18n.py           English and Polish texts
├── theme.py          palette, fonts, glass colours
├── widgets.py        glass panel, switch, key cap, status pill, SVG icons, screenshots
├── ui/               window, sidebar, module list, module page, settings page, module sheet, background tasks
└── assets/           catalog.json, module icons, screenshots, fonts, app icon
scripts/              make_catalog.py (edit modules here), make_icons.py (icon.png / icon.ico)
packaging/            build.py, entry.py (PyInstaller, smoke test)
```

**Module contract.** From the version named as `contract_since` in the catalog, a module accepts:

| Argument | Meaning |
|---|---|
| `--settings` | start normally and open the settings window right away |
| `--language en\|pl` | use this interface language (and save it) |

Older module versions are started without arguments, so nothing breaks while the modules are being updated.

## Adding a new app to the hub

1. Add an entry to [`scripts/make_catalog.py`](scripts/make_catalog.py): name, repository, release file name, colour,
   tagline, shortcuts and how-to steps (English and Polish), requirements.
2. Put its icon in `smileyyhub/assets/modules/<id>.svg` and screenshots in `smileyyhub/assets/shots/`.
3. `python scripts/make_catalog.py`, then `python -m pytest` (the catalog test checks both languages are complete).
4. Commit and release a new hub version (the new module needs its icon inside the app).

## Releasing a new version

1. `git tag v1.0.1 && git push origin v1.0.1` – the [`release.yml`](.github/workflows/release.yml) workflow tests and
   builds Windows and macOS and publishes them in Releases.
2. Build Apple Silicon locally from the same tag in a clean worktree:
   `git worktree add --detach /tmp/hub v1.0.1 && cd /tmp/hub && GITHUB_REF_NAME=v1.0.1 python packaging/build.py macOS-AppleSilicon`,
   then `gh release upload v1.0.1 dist/upload/SmileyyHub-macOS-AppleSilicon.zip`.

## Uninstall

1. In the hub, uninstall the modules you don't want (or keep them: they work without the hub too).
2. Quit SmileyyHub and delete it (**Applications** on macOS, the `.exe` on Windows).
3. Optional, to remove everything: delete `~/Library/Application Support/SmileyyHub` (macOS) or
   `%APPDATA%\SmileyyHub` and `%LOCALAPPDATA%\SmileyyHub` (Windows). With launch at login on, also
   `~/Library/LaunchAgents/pl.smileyy.smileyyhub.plist`.

## License

[MIT](LICENSE) © 2026 Smileyy

---

<p align="center">Made by <b>Smileyy</b> · more apps at <a href="https://smileyypk.github.io/">smileyypk.github.io</a></p>
