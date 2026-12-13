# Changelog

All notable changes to Hirameki (named Memo Tori up to 0.2.x) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.0] - 2026-12-13

### Added
- Dark mode, following the system setting: the washi-sumi-ai palette at
  night, every colour pair checked against WCAG 2.2 AA.
- Empty list: a spark, the message and a link to write the first idea.
- Cut ideas fade from ink to grey on their last lines.
- On macOS the shortcut reads Cmd+Enter.
- Project page: new screenshots of the real app and a social preview image
  (`scripts/screenshots.py`, `assets/social-preview.html`).

### Changed
- Deleting an idea asks for confirmation inside its card (Delete / Cancel,
  Escape cancels) instead of a system dialog.
- Window 640×620 (was 560); text column limited to 660 px for shorter lines.

### Fixed
- The language is read like gettext (LANGUAGE, LC_ALL, LC_MESSAGES, LANG);
  the deprecated `locale.getdefaultlocale` is gone.
- The pre-commit hook tests the staged content, not the working tree.

## [0.3.2] - 2026-12-13

### Fixed
- Security: the .deb's files were owned by the account that built it (`runner`,
  uid 1001, on GitHub), so a local user with that uid could modify the app run
  by everyone. They now belong to root with standard 755/644 modes.
- The .deb ships the MIT licence (`/usr/share/doc/hirameki/copyright`), the
  changelog and an extended description.

### Changed
- Maintainer address in the .deb, .rpm and AUR package: bvh@scriptor.pro.

## [0.3.1] - 2026-12-13

### Changed
- The .deb uses Debian's pywebview (`python3-webview (>= 5)`) instead of a private
  virtual environment filled by pip: about 6 MB down to a few hundred KB, security
  fixes through Debian updates. It is now `Architecture: all`
  (`hirameki_0.3.1_all.deb`) and needs Debian 13 or Ubuntu 24.04 or later.
- The .deb installs a `hirameki` command; every package's launcher runs it.
- The .rpm and the AUR package no longer copy the unused `assets/` folder into
  `/opt/hirameki`; the .rpm keeps its private pywebview for now.
- New app icon in the app's colours (washi tile, indigo rim and spark, vermilion
  flash), installed as a scalable SVG plus PNGs from 16 to 512 px in the hicolor
  theme, with a simplified drawing for 16–24 px. The site uses it as favicon.

### Fixed
- Panels and docks (XFCE, GNOME, KDE, Cinnamon, MATE) now pair the window with
  its launcher and show its icon: the program name is set to `hirameki`
  (WM_CLASS `Hirameki`, Wayland app_id `hirameki`) and the window carries the
  theme icon.

## [0.3.0] - 2026-12-13

### Changed
- The app is renamed **Hirameki** (閃き, a sudden flash of inspiration) everywhere:
  packages, launcher, script (`hirameki.py`), data folder, environment variables
  (`HIRAMEKI_LANG`, `HIRAMEKI_DATA_DIR`) and documentation.
- Packages are now named `hirameki` and replace the former `memo-tori` package
  (.deb `Conflicts`/`Replaces`, .rpm `Obsoletes`, AUR `replaces`).
- Releases ship a .deb and a .rpm (the AppImage is no longer built); the .rpm
  now depends on `webkit2gtk4.1` and no longer tries to build a debuginfo package.
- Project page at https://scriptor-pro.github.io/Hirameki/, published by GitHub Actions.
- Typography: B612 for the interface, Literata for the ideas, bundled with the app
  (subset WOFF2, French narrow no-break space added).
- Colour palette "washi, sumi, ai": warm off-white paper, ink-black text, indigo for
  every action and focus ring, vermilion only for the spark and 閃き; all 21 colour
  pairs drawn by the interface meet WCAG 2.2 AA.
- Writing view: the prompt "Je viens d’avoir l’idée suivante :" stays visible inside
  the white sheet; the shortcut keys sit in the Save button; links under the button.
- Ideas list: hand-drawn, higher-contrast delete checkbox with a trash icon,
  aligned on each idea's first line; sparkle icon on "Nouvelle idée".
- Header shows the name and its definition.

### Added
- Ideas saved under the old name are moved to the new data folder on first launch
  (the old folder keeps being used if the move fails, so no idea goes missing).

### Removed
- The `textarea_placeholder` translation key (replaced by the visible label `textarea_label`).

## [0.2.0] - 2026-02-08

### Added
- Typography pairing: Inter for UI and IBM Plex Mono for the idea capture field.

### Changed
- Font preview includes the chosen pairing and additional mono options (`web/font-preview.html`).

## [0.1.7] - 2026-02-08

### Added
- GitHub Actions macOS packaging workflow to build and attach a DMG to releases.
- GitHub Actions Windows workflow now attaches the installer to the GitHub Release.
- Release workflow now builds and uploads an AppImage for Linux tag releases.
- RPM packaging: spec template and build script.

### Fixed
- UI view switching: hidden panels no longer keep layout space; add entrance animation.
- Frozen builds (PyInstaller): resolve bundled resources (VERSION and web UI) via `_MEIPASS`.

### Changed
- Repository hygiene: stop tracking `dist/` outputs and local virtual environments; release artifacts live in GitHub Releases.

## [0.1.4] - 2025-12-29 "Beaufix"

**Codename:** Beaufix (Beautiful + Fix)  
**Release Focus:** Internationalization and User Experience

This major feature release brings full bilingual support (English/French), universal keyboard shortcuts across all desktop environments, and comprehensive documentation.

### 🌍 Internationalization

#### Added
- **Full English and French UI support**
  - 12 translation keys covering all UI elements
  - Automatic language detection from system locale
  - Environment variable override (`MEMO_TORI_LANG=en` or `MEMO_TORI_LANG=fr`)
  - Localization module (`i18n.py`)
  - Language-specific launchers: `memo-tori-en.sh`, `memo-tori-fr.sh`
  - Language-specific desktop entries: `memo-tori-en.desktop`, `memo-tori-fr.desktop`
  - Fallback to English for unsupported locales
  - Extensible architecture for future languages

#### Supported Locales
- **English:** en_US, en_GB, en_CA, and all en_* variants
- **French:** fr_FR, fr_BE, fr_CA, and all fr_* variants
- **Default:** English (for other locales)

### ⌨️ Universal Keyboard Shortcuts

#### Added
- **Automatic keyboard shortcut setup** (`scripts/setup-keyboard-shortcut.sh`)
  - One-command setup across all supported desktop environments
  - Auto-detects your desktop environment
  - Configures Super+M as the default launch shortcut
  - Provides fallback instructions for unsupported DEs

#### Desktop Environment Support (7 families, 11+ variants)
- **XFCE** - Using xfconf-query
- **GNOME / Unity / Budgie** - Using gsettings
- **Cinnamon** - Using gsettings (Cinnamon schema)
- **MATE** - Using gsettings (MATE schema)
- **KDE Plasma** - Using kwriteconfig5
- **i3 / Sway** - Config file editing
- **LXDE / LXQt** - Openbox XML configuration

#### Features
- Tested and verified on XFCE (fr_BE locale)
- Comprehensive troubleshooting for each DE
- Manual configuration guides included
- Safe error handling with clear messages

### 🏷️ Version Display

#### Added
- **Window title now displays version number**
  - Format: "Memo Tori 0.1.4"
  - Reads from VERSION file automatically
  - Helps with version identification and bug reporting
  - Fallback to "0.0.0" if VERSION file missing

### 📚 Documentation

#### Added
- **Installation Guide** (`docs/INSTALLATION_GUIDE.md`, 8.7 KB)
  - Complete step-by-step installation instructions
  - Multiple installation methods (.deb, source, Windows)
  - Post-installation verification checklist
  - Updating and uninstallation procedures
  - Troubleshooting installation issues

- **Keyboard Shortcuts Guide** (`docs/KEYBOARD_SHORTCUTS.md`, 12 KB)
  - Comprehensive guide for all desktop environments
  - Automatic and manual setup instructions
  - Detailed troubleshooting section
  - Advanced customization topics

- **Localization Guide** (`docs/LOCALIZATION.md`, 6.5 KB)
  - Complete language configuration documentation
  - Using language-specific launchers
  - Environment variable setup
  - Adding new languages guide
  - Troubleshooting language issues

- **Quick Reference** (`docs/QUICK_REFERENCE.md`, 2.8 KB)
  - One-page cheat sheet
  - Fast setup guide (30 seconds)
  - Quick troubleshooting reference
  - DE compatibility table

- **Documentation Index** (`docs/README.md`, 6.1 KB)
  - Navigation hub for all documentation
  - Getting started guide
  - Common tasks reference
  - FAQ section

**Total Documentation:** 40 KB across 5 comprehensive guides

### 🔧 Technical Changes

#### Modified Files
- **memo-tori.py**
  - Import i18n module for localization
  - Read VERSION file at startup
  - Detect language and load appropriate translations
  - Enhanced API with `get_translations()` method
  - Window title includes version number

- **web/index.html**
  - Added data-i18n attributes for translation support
  - Changed default content to English
  - Updated HTML lang attribute (dynamically set)

- **web/app.js**
  - Dynamic translation loading from backend
  - Apply translations to all UI elements on startup
  - Translate placeholders, buttons, messages dynamically
  - Fallback to English translations on error

- **README.md**
  - Added language options section
  - Updated with comprehensive documentation links
  - Streamlined keyboard shortcut section
  - Added "Window title displays current version" feature

- **scripts/build-deb.sh**
  - Include i18n.py in package
  - Include VERSION file in package

### 📦 Package Updates

#### .deb Package (v0.1.4)
- Package size: 3.1 MB (includes Python dependencies)
- Architecture: amd64
- All new files included (i18n.py, VERSION, launchers, docs)
- Compatible with Debian 11+, Ubuntu 20.04+, MX Linux 23

### 🎯 User Experience Improvements

- **Easier to launch:** Press Super+M from anywhere
- **Multilingual:** Use in your preferred language
- **Version clarity:** See version at a glance in window title
- **Better documentation:** Find answers quickly in comprehensive guides
- **Cross-DE compatibility:** Works seamlessly on any desktop environment

### ⚙️ Developer Improvements

- Single source of truth for version (VERSION file)
- Extensible i18n architecture
- Comprehensive documentation for contributors
- Automated keyboard shortcut setup reduces support burden

### 📊 Statistics

- **New Files Created:** 11
- **Files Modified:** 6
- **Documentation Added:** 40 KB (5 guides)
- **Translation Keys:** 12 (100% EN/FR coverage)
- **Lines of Code Added:** ~500+
- **Desktop Environments:** 7 families (11+ variants)
- **Languages Supported:** 2 (English, French)

## [0.1.3] - 2025-12-29

### Fixed
- Fixed invalid DOCTYPE declaration in web/index.html
- Improved development desktop file with proper icon path and labeling

### Changed
- Updated button text from "Consulter" to "Liste des idées" for clarity
- Refined color scheme (background and accent colors)
- Updated font family stack for better cross-platform consistency

### Added
- Added .gitignore to exclude build artifacts and development files

## [0.1.2] - 2024-12-27

### Added
- Debian package (.deb) build for version 0.1.2
- Windows installer support

## [0.1.1] - 2024-12-26

### Changed
- Accessibility improvements: updated color scheme for better contrast

## [0.1.0] - 2024-12-26

### Added
- Initial public release
- Core functionality: capture and store ideas locally
- Plain text storage with `---` separator
- Linux (Debian-based) support
- Windows support via pywebview
- Build scripts for .deb packages
- GitHub Actions workflow for Windows installer
- MIT License
- Comprehensive README with installation instructions
