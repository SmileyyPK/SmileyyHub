"""Interface texts in English (default) and Polish.

    from .i18n import t
    t("library.subtitle", installed=6, running=3)

English is used when nothing else is chosen; the choice is saved in settings.py and applied with set_language().
Module texts (taglines, how-to steps) come from the catalog, which carries both languages itself.
"""

from __future__ import annotations

from typing import Mapping

DEFAULT_LANGUAGE = "en"
LANGUAGES = {"en": "English", "pl": "Polski"}  # code -> name shown in the language switch

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "app.name": "SmileyyHub",
        "nav.library": "Library",
        "nav.discover": "Discover",
        "nav.updates": "Updates",
        "nav.settings": "Settings",
        "storage.title": "Storage used",
        "search.placeholder": "Search modules",
        # pages
        "library.title": "Library",
        "library.subtitle": "{installed} installed · {running} running · click a name for details",
        "library.empty.title": "Nothing installed yet",
        "library.empty.text": "Pick your first module in Discover. It installs in a few seconds.",
        "library.empty.button": "Open Discover",
        "discover.title": "Discover",
        "discover.subtitle": "{count} more modules, one click to install",
        "discover.all": "You have every module. Nice.",
        "updates.title": "Updates",
        "updates.subtitle": "{count} updates ready",
        "updates.none": "Everything is up to date",
        "updates.all": "Update all",
        "settings.title": "Settings",
        "settings.subtitle": "Applies to the hub and all modules",
        "search.results": "{count} results for “{query}”",
        "search.none": "No module matches “{query}”",
        # module states and actions
        "state.running": "Running",
        "state.ready": "Ready",
        "state.update": "Update",
        "state.get": "Get",
        "state.installing": "Installing",
        "state.unavailable": "Not for this system",
        "action.open": "Open",
        "action.stop": "Stop",
        "action.update": "Update",
        "action.install": "Install · {size}",
        "action.install_plain": "Install",
        "action.installing": "Installing {percent}%",
        "action.settings": "Settings",
        "action.retry": "Try again",
        "size.mb": "{size} MB",
        "shortcut.menu": "menu",
        "shortcut.none": "—",
        # detail page
        "detail.back": "Back",
        "detail.shortcut": "KEYBOARD SHORTCUT",
        "detail.shortcut.windows": "Windows: {keys}",
        "detail.shortcut.mac": "macOS: {keys}",
        "detail.shortcut.none": "No shortcut needed",
        "detail.screenshots": "Screenshots",
        "detail.screenshots.count": "{count} images",
        "detail.screenshots.one": "1 image",
        "detail.screenshots.none": "coming with the next release",
        "detail.screenshot.placeholder": "Screenshot coming soon",
        "detail.howto": "How to use",
        "detail.howto.source": "From the {name} README",
        "detail.requirements": "System requirements",
        "req.macos": "macOS",
        "req.windows": "Windows",
        "req.download": "Download",
        "req.internet": "Internet",
        "req.languages": "Languages",
        "req.version": "Version",
        "req.macos.default": "Apple Silicon or Intel",
        "req.windows.default": "Windows 10 or 11, 64-bit",
        "req.languages.value": "English · Polski",
        "req.unknown": "checking…",
        "detail.github": "View on GitHub",
        # settings page
        "set.login": "Launch at login",
        "set.login.hint": "Start SmileyyHub quietly in the background",
        "set.auto": "Update modules automatically",
        "set.auto.hint": "New versions install when the module is closed",
        "set.notify": "Notifications",
        "set.notify.hint": "Tell me when a module finishes installing or updating",
        "set.language": "Language",
        "set.language.hint": "SmileyyHub and every module follow this choice",
        "set.folder": "Modules folder",
        "set.folder.open": "Show",
        "set.about": "SmileyyHub {version} · made by Smileyy",
        "set.check": "Check for updates",
        # module sheet
        "sheet.autostart": "Start with SmileyyHub",
        "sheet.autostart.hint": "Launch this module when the hub starts",
        "sheet.autoupdate": "Automatic updates",
        "sheet.autoupdate.hint": "Keep this module on the newest version",
        "sheet.full": "Open full settings",
        "sheet.uninstall": "Uninstall module",
        "sheet.uninstall.confirm": "Uninstall {name}? Its own settings stay on your computer.",
        "sheet.close": "Close",
        # messages
        "msg.installed": "{name} is installed",
        "msg.updated": "{name} updated to {version}",
        "msg.uninstalled": "{name} was removed",
        "msg.install_failed": "Couldn't install {name}: {error}",
        "msg.launch_failed": "Couldn't open {name}: {error}",
        "msg.offline": "Offline: showing the catalog that came with the app",
        "err.download": "the download failed ({error})",
        "err.checksum": "the downloaded file is damaged",
        "err.no_asset": "there is no download for this system",
        "err.unpack": "the file couldn't be unpacked",
        "err.disk": "not enough free space",
        "err.running": "close it first",
        # hub updates
        "update.banner": "SmileyyHub {version} is ready",
        "update.download": "Download",
        "update.later": "Later",
        "update.latest": "You have the latest version ({version})",
        "update.checking": "Checking for updates…",
        "update.err.none": "There are no releases on GitHub yet.",
        "update.err.rate": "GitHub is limiting requests right now. Try again later.",
        "update.err.http": "GitHub responded with error {code}.",
        "update.err.offline": "No connection to GitHub. Check your internet.",
        "update.err.no_version": "GitHub returned a release without a version number.",
        "update.err.unknown": "Couldn't check for updates ({error}).",
        # tray
        "tray.show": "Show SmileyyHub",
        "tray.quit": "Quit",
    },
    "pl": {
        "app.name": "SmileyyHub",
        "nav.library": "Biblioteka",
        "nav.discover": "Odkrywaj",
        "nav.updates": "Aktualizacje",
        "nav.settings": "Ustawienia",
        "storage.title": "Zajęte miejsce",
        "search.placeholder": "Szukaj modułów",
        "library.title": "Biblioteka",
        "library.subtitle": "Zainstalowane: {installed} · działa: {running} · kliknij nazwę, żeby zobaczyć szczegóły",
        "library.empty.title": "Nic jeszcze nie zainstalowano",
        "library.empty.text": "Wybierz pierwszy moduł w zakładce Odkrywaj. Instaluje się w kilka sekund.",
        "library.empty.button": "Otwórz Odkrywaj",
        "discover.title": "Odkrywaj",
        "discover.subtitle": "Do zainstalowania: {count}, jednym kliknięciem",
        "discover.all": "Masz już wszystkie moduły.",
        "updates.title": "Aktualizacje",
        "updates.subtitle": "Gotowe aktualizacje: {count}",
        "updates.none": "Wszystko jest aktualne",
        "updates.all": "Zaktualizuj wszystko",
        "settings.title": "Ustawienia",
        "settings.subtitle": "Dotyczą huba i wszystkich modułów",
        "search.results": "Wyniki dla „{query}”: {count}",
        "search.none": "Żaden moduł nie pasuje do „{query}”",
        "state.running": "Działa",
        "state.ready": "Gotowy",
        "state.update": "Aktualizacja",
        "state.get": "Pobierz",
        "state.installing": "Instaluję",
        "state.unavailable": "Nie na ten system",
        "action.open": "Otwórz",
        "action.stop": "Zatrzymaj",
        "action.update": "Aktualizuj",
        "action.install": "Zainstaluj · {size}",
        "action.install_plain": "Zainstaluj",
        "action.installing": "Instaluję {percent}%",
        "action.settings": "Ustawienia",
        "action.retry": "Spróbuj ponownie",
        "size.mb": "{size} MB",
        "shortcut.menu": "menu",
        "shortcut.none": "—",
        "detail.back": "Wróć",
        "detail.shortcut": "SKRÓT KLAWISZOWY",
        "detail.shortcut.windows": "Windows: {keys}",
        "detail.shortcut.mac": "macOS: {keys}",
        "detail.shortcut.none": "Skrót nie jest potrzebny",
        "detail.screenshots": "Zrzuty ekranu",
        "detail.screenshots.count": "Obrazy: {count}",
        "detail.screenshots.one": "1 obraz",
        "detail.screenshots.none": "pojawią się w następnej wersji",
        "detail.screenshot.placeholder": "Zrzut ekranu już wkrótce",
        "detail.howto": "Jak używać",
        "detail.howto.source": "Z README aplikacji {name}",
        "detail.requirements": "Wymagania systemowe",
        "req.macos": "macOS",
        "req.windows": "Windows",
        "req.download": "Pobieranie",
        "req.internet": "Internet",
        "req.languages": "Języki",
        "req.version": "Wersja",
        "req.macos.default": "Apple Silicon albo Intel",
        "req.windows.default": "Windows 10 albo 11, 64-bit",
        "req.languages.value": "English · Polski",
        "req.unknown": "sprawdzam…",
        "detail.github": "Zobacz na GitHubie",
        "set.login": "Uruchamiaj przy logowaniu",
        "set.login.hint": "SmileyyHub startuje po cichu w tle",
        "set.auto": "Aktualizuj moduły automatycznie",
        "set.auto.hint": "Nowe wersje instalują się, gdy moduł jest zamknięty",
        "set.notify": "Powiadomienia",
        "set.notify.hint": "Daj znać, gdy moduł skończy się instalować albo aktualizować",
        "set.language": "Język",
        "set.language.hint": "SmileyyHub i wszystkie moduły używają tego języka",
        "set.folder": "Folder modułów",
        "set.folder.open": "Pokaż",
        "set.about": "SmileyyHub {version} · zrobione przez Smileyy",
        "set.check": "Sprawdź aktualizacje",
        "sheet.autostart": "Uruchamiaj razem z SmileyyHub",
        "sheet.autostart.hint": "Moduł startuje, gdy włączasz hub",
        "sheet.autoupdate": "Automatyczne aktualizacje",
        "sheet.autoupdate.hint": "Moduł zawsze w najnowszej wersji",
        "sheet.full": "Otwórz pełne ustawienia",
        "sheet.uninstall": "Odinstaluj moduł",
        "sheet.uninstall.confirm": "Odinstalować {name}? Jego ustawienia zostaną na komputerze.",
        "sheet.close": "Zamknij",
        "msg.installed": "Zainstalowano {name}",
        "msg.updated": "{name} zaktualizowano do wersji {version}",
        "msg.uninstalled": "Usunięto {name}",
        "msg.install_failed": "Nie udało się zainstalować {name}: {error}",
        "msg.launch_failed": "Nie udało się otworzyć {name}: {error}",
        "msg.offline": "Brak internetu: pokazuję katalog dołączony do aplikacji",
        "err.download": "pobieranie się nie udało ({error})",
        "err.checksum": "pobrany plik jest uszkodzony",
        "err.no_asset": "nie ma wersji na ten system",
        "err.unpack": "nie udało się rozpakować pliku",
        "err.disk": "za mało wolnego miejsca",
        "err.running": "najpierw go zamknij",
        "update.banner": "SmileyyHub {version} jest gotowy",
        "update.download": "Pobierz",
        "update.later": "Później",
        "update.latest": "Masz najnowszą wersję ({version})",
        "update.checking": "Sprawdzam aktualizacje…",
        "update.err.none": "Na GitHubie nie ma jeszcze żadnego wydania.",
        "update.err.rate": "GitHub chwilowo ograniczył liczbę zapytań. Spróbuj później.",
        "update.err.http": "GitHub odpowiedział błędem {code}.",
        "update.err.offline": "Brak połączenia z GitHubem. Sprawdź internet.",
        "update.err.no_version": "GitHub zwrócił wydanie bez numeru wersji.",
        "update.err.unknown": "Nie udało się sprawdzić aktualizacji ({error}).",
        "tray.show": "Pokaż SmileyyHub",
        "tray.quit": "Zakończ",
    },
}

_language = DEFAULT_LANGUAGE


def set_language(code: str) -> None:
    global _language
    _language = code if code in LANGUAGES else DEFAULT_LANGUAGE


def language() -> str:
    return _language


def t(key: str, **values) -> str:
    """Text for the current language; falls back to English, then to the key itself."""
    text = STRINGS[_language].get(key) or STRINGS[DEFAULT_LANGUAGE].get(key) or key
    return text.format(**values) if values else text


def pick(texts: Mapping[str, object] | str | None, default: object = ""):
    """A catalog value in the current language: {'en': ..., 'pl': ...} -> the right one (English as fallback)."""
    if texts is None:
        return default
    if isinstance(texts, str):
        return texts
    return texts.get(_language) or texts.get(DEFAULT_LANGUAGE) or default
