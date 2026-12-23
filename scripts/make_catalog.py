"""Writes smileyyhub/assets/catalog.json: the module list shipped with the app and served from GitHub.

Edit the data below and run `python scripts/make_catalog.py`. The app downloads the newest catalog from the
main branch at start and falls back to the copy it was built with when offline.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "smileyyhub" / "assets" / "catalog.json"


def tx(en, pl):
    return {"en": en, "pl": pl}


def key(mac, win, en, pl):
    return {"mac": mac, "win": win, "what": tx(en, pl)}


NOT_NEEDED = tx("Not needed", "Niepotrzebny")

MODULES = [
    {
        "id": "downloadly", "name": "Downloadly", "repo": "Downloadly", "asset": "Downloadly", "hue": "#ff2a3d",
        "tagline": tx("Videos and music from YouTube as MP3, MP4, OGG or WAV. Paste a link or search by name, pick a format, done.",
                      "Filmy i muzyka z YouTube jako MP3, MP4, OGG albo WAV. Wklejasz link albo szukasz po nazwie, wybierasz format i gotowe."),
        "shortcuts": [
            key("⌘V", "Ctrl+V", "Paste a link", "Wklej link"),
            key("↵", "Enter", "Download, or search when the field holds text", "Pobierz albo szukaj, gdy w polu jest tekst"),
            key("⌘1–4", "Ctrl+1–4", "Pick MP3 / MP4 / OGG / WAV", "Wybierz MP3 / MP4 / OGG / WAV"),
            key("⌘O", "Ctrl+O", "Change the folder", "Zmień folder"),
        ],
        "steps": tx([
            "Copy the video link from the address bar, or Share → Copy link in the YouTube app. No link? Type what you are looking for.",
            "Go back to Downloadly. The link pastes itself; if not, press ⌘V / Ctrl+V.",
            "A moment later the preview appears: thumbnail, title, channel and length.",
            "Choose the format and quality. Both are remembered for next time.",
            "Click Download or press Enter. The file appears in the Downloads list.",
        ], [
            "Skopiuj link do filmu z paska adresu albo przez Udostępnij → Kopiuj link w aplikacji YouTube. Nie masz linku? Wpisz, czego szukasz.",
            "Wróć do Downloadly. Link wkleja się sam, a jeśli nie, wciśnij ⌘V / Ctrl+V.",
            "Po chwili pojawia się podgląd: miniatura, tytuł, kanał i długość.",
            "Wybierz format i jakość. Oba wybory zostaną zapamiętane.",
            "Kliknij Pobierz albo wciśnij Enter. Plik pojawi się na liście pobranych.",
        ]),
        "internet": tx("Required: YouTube", "Wymagany: YouTube"),
        "extra": {"label": tx("Built in", "W środku"), "value": tx("ffmpeg and deno, nothing else to install", "ffmpeg i deno, nic więcej do instalowania")},
    },
    {
        "id": "seethemusic", "name": "See The Music", "repo": "SeeTheMusic", "asset": "SeeTheMusic", "hue": "#a855f7",
        "tagline": tx("A song as a printable poster: tempo, key and energy turned into a landscape.",
                      "Utwór muzyczny jako plakat do druku: tempo, tonacja i energia zamienione w krajobraz."),
        "shortcuts": [
            key("⌘O", "Ctrl+O", "Choose a track", "Wybierz utwór"),
            key("⌘S", "Ctrl+S", "Save PNG 300 dpi", "Zapisz PNG 300 dpi"),
        ],
        "screenshots": [
            {"file": "seethemusic-1.jpg", "alt": tx("The See The Music window with a poster preview", "Okno See The Music z podglądem plakatu")},
            {"file": "seethemusic-2.jpg", "alt": tx("Four poster styles: Auto, Night, Paper, Neon", "Cztery style plakatu: Auto, Noc, Papier, Neon")},
        ],
        "steps": tx([
            "Drop a track (MP3, WAV, FLAC, OGG, AIFF) onto the window. Title and artist come from the tags.",
            "In a few seconds it works out the tempo, key, energy, brightness, dynamics and mood, and shows the poster.",
            "Pick a style (Auto, Night, Paper, Neon), a format (A4–A2, 50×70 cm) and a variant.",
            "Save a 300 dpi PNG or PDF for the print shop, or an SVG that scales to any size.",
        ], [
            "Przeciągnij utwór (MP3, WAV, FLAC, OGG, AIFF) na okno. Tytuł i wykonawca są brane z tagów.",
            "W kilka sekund aplikacja wylicza tempo, tonację, energię, jasność, dynamikę i nastrój, a potem pokazuje plakat.",
            "Wybierz styl (Auto, Noc, Papier, Neon), format (A4–A2, 50×70 cm) i wariant.",
            "Zapisz PNG albo PDF w 300 dpi do drukarni albo SVG, które skaluje się do dowolnego rozmiaru.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Audio", "Dźwięk"), "value": tx("MP3, WAV, FLAC, OGG, AIFF", "MP3, WAV, FLAC, OGG, AIFF")},
    },
    {
        "id": "repopolis", "name": "Repopolis", "repo": "Repopolis", "asset": "Repopolis", "hue": "#22d3ee",
        "tagline": tx("Your GitHub code as a 3D city wallpaper. Files are buildings, height is lines, colour is how often they change.",
                      "Kod z GitHuba jako miasto 3D na tapecie. Pliki to budynki, wysokość to linie, kolor to liczba zmian."),
        "no_shortcut": tx("Repopolis has no window. Every setting lives in its menu bar icon (Mac) or tray icon (Windows).",
                          "Repopolis nie ma okna. Wszystkie ustawienia są w ikonie na pasku menu (Mac) albo w zasobniku (Windows)."),
        "screenshots": [{"file": "repopolis-1.jpg", "alt": tx("A Repopolis city built from GitHub repositories", "Miasto Repopolis zbudowane z repozytoriów GitHuba")}],
        "steps": tx([
            "Launch Repopolis. An icon with buildings appears in the menu bar (Mac) or in the tray (Windows).",
            "Enter a GitHub login, e.g. torvalds. The app fetches the public repositories and counts the code.",
            "A city grows on your desktop, under the icons. The camera slowly circles, and the most changed files glow red.",
        ], [
            "Uruchom Repopolis. Na pasku menu (Mac) albo w zasobniku (Windows) pojawi się ikona z budynkami.",
            "Wpisz login z GitHuba, np. torvalds. Aplikacja pobierze publiczne repozytoria i policzy kod.",
            "Na pulpicie, pod ikonami, wyrasta miasto. Kamera powoli krąży, a najczęściej zmieniane pliki świecą na czerwono.",
        ]),
        "internet": tx("Required: GitHub", "Wymagany: GitHub"),
        "extra": {"label": tx("Wallpaper", "Tapeta"), "value": tx("every monitor, under the desktop icons", "na każdym monitorze, pod ikonami")},
    },
    {
        "id": "macfriend", "name": "MacFriend", "repo": "MacFriend", "asset": "MacFriend", "hue": "#fb923c", "mac_universal": True,
        "macos": tx("macOS 14 Sonoma or later", "macOS 14 Sonoma albo nowszy"),
        "tagline": tx("Spark, a pixel-art dragon, lives above your Dock or taskbar, tells fun facts and reminds you to take breaks.",
                      "Pikselowy smoczek Spark mieszka nad Dockiem albo paskiem zadań, opowiada ciekawostki i przypomina o przerwach."),
        "shortcuts": [
            key("Double-click", "Double-click", "Happy hops with sparks", "Radosne podskoki z iskrami"),
            key("Drag", "Drag", "Throw it: it bounces off the edges", "Rzuć nim: odbija się od krawędzi"),
            key("Hover", "Hover", "Move slowly over it and it purrs", "Powoli przesuń kursor, a zamruczy"),
        ],
        "screenshots": [{"file": "macfriend-1.png", "alt": tx("Four dragon looks from the appearance editor", "Cztery wyglądy smoczka z edytora")}],
        "steps": tx([
            "Do nothing: Spark strolls along the bottom of the screen and tells a fun fact every few minutes.",
            "Move the cursor slowly over it to make it purr; double-click for happy hops.",
            "Drag and let go while moving to throw it. It bounces off the edges and lands softly.",
            "After an hour of work it walks up to your cursor with a water or screen-break reminder.",
        ], [
            "Nic nie rób: Spark spaceruje po dole ekranu i co kilka minut opowiada ciekawostkę.",
            "Powoli przesuń nad nim kursor, a zamruczy. Dwuklik to radosne podskoki.",
            "Przeciągnij i puść w ruchu, żeby nim rzucić. Odbija się od krawędzi i miękko ląduje.",
            "Po godzinie pracy podchodzi do kursora i przypomina o wodzie albo przerwie od ekranu.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Lives in", "Mieszka w"), "value": tx("menu bar (Mac) · tray (Windows)", "pasku menu (Mac) · zasobniku (Windows)")},
    },
    {
        "id": "usefulbar", "name": "UsefulBar", "repo": "UsefulBar", "asset": "UsefulBar", "hue": "#3b82f6",
        "tagline": tx("A quick-action bar like Spotlight or Raycast. One shortcut, then type a command.",
                      "Pasek szybkich akcji jak Spotlight albo Raycast. Jeden skrót i wpisujesz polecenie."),
        "shortcuts": [
            key("⌥Space", "Alt+Space", "Show / hide the bar", "Pokaż / ukryj pasek"),
            key("Tab", "Tab", "Complete the command", "Dokończ polecenie"),
            key("⌘1–9", "Ctrl+1–9", "Pick a result quickly", "Szybko wybierz wynik"),
            key("Esc", "Esc", "Clear the field, then hide", "Wyczyść pole, potem ukryj"),
        ],
        "steps": tx([
            "Press ⌥ Option+Space on a Mac or Alt+Space on Windows.",
            "Type a command, e.g. calc 15% of 240, fx eur, weather Kraków or timer 10m tea.",
            "Pick a result with ↑ ↓ and press Enter to run or copy it. ↑ in an empty field brings back previous commands.",
            "Esc clears the field; press it again to hide the bar.",
        ], [
            "Wciśnij ⌥ Option+Spację na Macu albo Alt+Spację na Windowsie.",
            "Wpisz polecenie, np. calc 15% of 240, fx eur, weather Kraków albo timer 10m herbata.",
            "Wybierz wynik strzałkami ↑ ↓ i wciśnij Enter, żeby go uruchomić albo skopiować. ↑ w pustym polu przywraca poprzednie polecenia.",
            "Esc czyści pole, a drugie Esc chowa pasek.",
        ]),
        "internet": tx("For weather, rates and translation", "Do pogody, kursów i tłumaczeń"),
        "extra": {"label": tx("Plugins", "Wtyczki"), "value": tx("every command is a plugin", "każde polecenie to wtyczka")},
    },
    {
        "id": "fastqr", "name": "FastQR", "repo": "FastQR", "asset": "FastQR", "hue": "#22c55e", "mac_universal": True,
        "macos": tx("macOS 14 Sonoma or later", "macOS 14 Sonoma albo nowszy"),
        "tagline": tx("QR codes on a shortcut: a copied link instantly becomes a code, and a second shortcut scans a code on your screen.",
                      "Kody QR pod skrótem: link ze schowka od razu staje się kodem, a drugi skrót skanuje kod z ekranu."),
        "shortcuts": [
            key("⌃⌥Q", "Ctrl+Alt+Q", "Clipboard becomes a QR code", "Schowek zamienia się w kod QR"),
            key("⌃⌥S", "Ctrl+Alt+W", "Scan a QR code on the screen", "Zeskanuj kod QR z ekranu"),
            key("Esc", "Esc", "Close the code window", "Zamknij okno z kodem"),
        ],
        "steps": tx([
            "Copy text or a link, e.g. a page address from the browser.",
            "Press ⌃⌥Q (Ctrl+Alt+Q on Windows). A window with the code appears in the middle of the screen.",
            "Copy Image, Save PNG…, or drag the code wherever you want the file. Editing the text updates the code live.",
            "Press ⌃⌥S (Ctrl+Alt+W) to find a QR code on the screen: the text goes to the clipboard, and a link opens with one click.",
        ], [
            "Skopiuj tekst albo link, np. adres strony z przeglądarki.",
            "Wciśnij ⌃⌥Q (Ctrl+Alt+Q na Windowsie). Na środku ekranu pojawi się okno z kodem.",
            "Kopiuj obraz, Zapisz PNG… albo przeciągnij kod tam, gdzie ma być plik. Edycja tekstu od razu zmienia kod.",
            "Wciśnij ⌃⌥S (Ctrl+Alt+W), żeby znaleźć kod QR na ekranie: tekst trafia do schowka, a link otwierasz jednym kliknięciem.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Permission", "Uprawnienie"), "value": tx("Screen Recording, for scanning (Mac)", "Nagrywanie ekranu, do skanowania (Mac)")},
    },
    {
        "id": "clipzy", "name": "Clipzy", "repo": "Clipzy", "asset": "Clipzy", "hue": "#facc15",
        "tagline": tx("A clipboard manager with history. Remembers the text and images you copy.",
                      "Menedżer schowka z historią. Pamięta tekst i obrazki, które skopiujesz."),
        "shortcuts": [
            key("⌃⌘V", "Ctrl+Alt+V", "Show / hide the history", "Pokaż / ukryj historię"),
            key("↵", "Enter", "Copy the first result", "Skopiuj pierwszy wynik"),
            key("⌘F", "Ctrl+F", "Jump to search", "Przejdź do wyszukiwania"),
        ],
        "steps": tx([
            "Copy as usual. Clipzy remembers text and images in the background; passwords from password managers are skipped.",
            "Press ⌃⌘V (Ctrl+Alt+V on Windows) and type a few letters. The list filters as you type.",
            "Press Enter: the first result is copied and the window hides. Paste straight away.",
            "Pin an entry to keep it on top. The pills switch between All, Text, Images and Pinned.",
        ], [
            "Kopiuj jak zwykle. Clipzy zapamiętuje tekst i obrazki w tle, a hasła z menedżerów haseł pomija.",
            "Wciśnij ⌃⌘V (Ctrl+Alt+V na Windowsie) i wpisz kilka liter. Lista filtruje się w trakcie pisania.",
            "Wciśnij Enter: pierwszy wynik trafia do schowka, a okno się chowa. Od razu wklejaj.",
            "Przypnij wpis, żeby był zawsze na górze. Przyciski nad listą przełączają: Wszystko, Tekst, Obrazki, Przypięte.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("History", "Historia"), "value": tx("stays on your computer", "zostaje na Twoim komputerze")},
    },
    {
        "id": "translateit", "name": "TranslateIT", "repo": "TranslateIT", "asset": "TranslateIT", "hue": "#ec4899",
        "tagline": tx("Select text in any app, press a shortcut and get a translation next to your cursor.",
                      "Zaznacz tekst w dowolnym programie, wciśnij skrót i masz tłumaczenie przy kursorze."),
        "shortcuts": [
            key("⌃⌘T", "Ctrl+Alt+T", "Translate the selection", "Przetłumacz zaznaczenie"),
            key("Esc", "Esc", "Close the bubble", "Zamknij dymek"),
        ],
        "steps": tx([
            "Select text anywhere.",
            "Press ⌃⌘T (Mac) or Ctrl+Alt+T (Windows).",
            "Read the translation next to your cursor. Copy puts it on the clipboard; Esc closes the bubble and returns to your app.",
        ], [
            "Zaznacz tekst w dowolnym miejscu.",
            "Wciśnij ⌃⌘T (Mac) albo Ctrl+Alt+T (Windows).",
            "Przeczytaj tłumaczenie przy kursorze. Kopiuj wrzuca je do schowka, a Esc zamyka dymek i wraca do programu.",
        ]),
        "internet": tx("Required: translation", "Wymagany: tłumaczenie"),
        "extra": {"label": tx("Permission", "Uprawnienie"), "value": tx("Accessibility, to copy the selection (Mac)", "Dostępność, do kopiowania zaznaczenia (Mac)")},
    },
    {
        "id": "classping", "name": "ClassPing", "repo": "ClassPing", "asset": "ClassPing", "hue": "#818cf8",
        "tagline": tx("Substitutions and cancelled lessons from Librus, straight to your Discord.",
                      "Zastępstwa i odwołane lekcje z Librusa prosto na Twojego Discorda."),
        "no_shortcut": tx("ClassPing works on its own. After Start it checks Librus on a schedule and posts to Discord.",
                          "ClassPing działa sam. Po kliknięciu Start sprawdza Librusa co jakiś czas i wysyła wiadomości na Discorda."),
        "steps": tx([
            "Create a webhook in your Discord channel and paste its URL into the app.",
            "Enter your Librus Synergia login and password and click Save. The password goes to the system keychain.",
            "Pick how often to check (15 min – 2 h) and click Start.",
            "Every substitution and cancelled lesson arrives on Discord as a coloured card, and only once.",
        ], [
            "Utwórz webhook na swoim kanale na Discordzie i wklej jego adres do aplikacji.",
            "Wpisz login i hasło do Librus Synergia i kliknij Zapisz. Hasło trafia do systemowego pęku kluczy.",
            "Wybierz, jak często sprawdzać (od 15 min do 2 h), i kliknij Start.",
            "Każde zastępstwo i odwołana lekcja pojawia się na Discordzie jako kolorowa karta, tylko raz.",
        ]),
        "internet": tx("Required: Librus, Discord", "Wymagany: Librus, Discord"),
        "extra": {"label": tx("Accounts", "Konta"), "value": tx("Librus Synergia, a Discord webhook", "Librus Synergia, webhook Discorda")},
    },
    {
        "id": "sweepit", "name": "SweepIT", "repo": "SweepIT", "asset": "SweepIT", "hue": "#2dd4bf",
        "tagline": tx("Tidies your Downloads and Desktop: sorts files by type and your own rules, and undoes a whole cleanup in one click.",
                      "Porządek w Pobranych i na Pulpicie: sortuje pliki według typu i Twoich reguł, a całe sprzątanie cofniesz jednym kliknięciem."),
        "shortcuts": [
            key("⌘Z", "Ctrl+Z", "Undo the last cleanup", "Cofnij ostatnie sprzątanie"),
            key("⌘R", "Ctrl+R", "Refresh the preview", "Odśwież podgląd"),
            key("⌘O", "Ctrl+O", "Add a folder", "Dodaj folder"),
        ],
        "steps": tx([
            "Pick the folders to tidy: Downloads by default. Add folder… adds another one, e.g. your Desktop.",
            "Set the rules: installers to the Trash after 7–90 days, duplicates to the Trash, photos in Year/Month and your own custom rules.",
            "Check the preview: it shows exactly where each file goes and what goes to the Trash. Nothing changes yet.",
            "Clean up does exactly what the preview showed. Undo moves every file back in one click.",
        ], [
            "Wybierz foldery do sprzątania: domyślnie Pobrane. Dodaj folder… dodaje kolejny, np. Pulpit.",
            "Ustaw reguły: instalatory do kosza po 7–90 dniach, duplikaty do kosza, zdjęcia w Rok/Miesiąc i własne reguły.",
            "Sprawdź podgląd: widać w nim dokładnie, gdzie trafi każdy plik i co pójdzie do kosza. Nic się jeszcze nie zmienia.",
            "Posprzątaj robi dokładnie to, co pokazał podgląd. Cofnij przenosi wszystko z powrotem jednym kliknięciem.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Safety", "Bezpieczeństwo"), "value": tx("removed files go to the Trash", "usunięte pliki trafiają do kosza")},
    },
    {
        "id": "whatsrunning", "name": "WhatsRunning", "repo": "WhatsRunning", "asset": "WhatsRunning", "hue": "#84cc16",
        "tagline": tx("An activity monitor that remembers: live CPU, GPU, memory, disks and network, per-app history, spikes, alerts and a 24-hour timeline.",
                      "Monitor aktywności, który pamięta: CPU, GPU, pamięć, dyski i sieć na żywo, historia aplikacji, nagłe skoki, alerty i oś czasu z 24 godzin."),
        "shortcuts": [
            key("⌘1–5", "Ctrl+1–5", "Overview, Processes, Timeline, Alerts, Startup", "Przegląd, Procesy, Oś czasu, Alerty, Autostart"),
            key("⌘F", "Ctrl+F", "Search processes by name or PID", "Szukaj procesów po nazwie albo PID"),
            key("⌘E", "Ctrl+E", "Export the timeline as JSON", "Eksportuj oś czasu do JSON"),
            key("⌘,", "Ctrl+,", "Settings", "Ustawienia"),
        ],
        "steps": tx([
            "Open WhatsRunning. The Overview fills in within two seconds: CPU with every core, GPU, memory, GPU memory, disks and network.",
            "Processes lists everything that runs. Sort by a column, search by name or PID, or switch to Apps to add helpers together.",
            "Pick a process for its live charts and the last 24 hours of its app. Right-click to show it in Finder or Explorer or end it.",
            "Timeline shows what loaded the computer in the last hour, 6 hours, 24 hours or 7 days. Hover the chart for the busiest apps at that moment.",
            "Alerts holds the rules (e.g. a process at 90% CPU for 30 s) and the log of alerts, sudden spikes and new startup items.",
            "Export the chosen period as CSV or JSON from the Timeline. Closing the window keeps WhatsRunning watching from the menu bar or tray.",
        ], [
            "Otwórz WhatsRunning. Przegląd wypełnia się w dwie sekundy: CPU z każdym rdzeniem, GPU, pamięć, pamięć GPU, dyski i sieć.",
            "Procesy pokazują wszystko, co działa. Sortuj po kolumnie, szukaj po nazwie albo PID albo przełącz na Aplikacje, żeby zsumować procesy pomocnicze.",
            "Wybierz proces, aby zobaczyć jego wykresy na żywo i ostatnie 24 godziny jego aplikacji. Prawy przycisk pokazuje go w Finderze albo Eksploratorze albo go kończy.",
            "Oś czasu pokazuje, co obciążało komputer w ostatniej godzinie, 6 godzinach, 24 godzinach albo 7 dniach. Najedź na wykres, aby zobaczyć najbardziej zajęte aplikacje w tej chwili.",
            "Alerty to reguły (np. proces z 90% CPU przez 30 s) i dziennik alertów, nagłych skoków i nowych programów w autostarcie.",
            "Wybrany okres wyeksportujesz do CSV albo JSON z Osi czasu. Zamknięcie okna nie wyłącza obserwacji: WhatsRunning zostaje na pasku menu albo w zasobniku.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("History", "Historia"), "value": tx("1, 7 or 30 days in a local SQLite file", "1, 7 albo 30 dni w lokalnym pliku SQLite")},
    },
    {
        "id": "netlens", "name": "NetLens", "repo": "NetLens", "asset": "NetLens", "hue": "#0ea5e9",
        "tagline": tx("A network analyzer: devices with makers, a network map, delay and packet loss, DNS test, traceroute, a speed test with bufferbloat and a timeline of every outage.",
                      "Analizator sieci: urządzenia z producentami, mapa sieci, opóźnienia i utrata pakietów, test DNS, traceroute, test prędkości z bufferbloat i oś czasu każdej awarii."),
        "shortcuts": [
            key("⌘1–7", "Ctrl+1–7", "Overview, Devices, Map, Traffic, Speed test, Diagnostics, Timeline", "Przegląd, Urządzenia, Mapa, Ruch, Test prędkości, Diagnostyka, Oś czasu"),
            key("⌘R", "Ctrl+R", "Scan the network for devices", "Skanuj sieć w poszukiwaniu urządzeń"),
            key("⌘T", "Ctrl+T", "Run a speed test", "Uruchom test prędkości"),
            key("⌘F", "Ctrl+F", "Search devices", "Szukaj urządzeń"),
            key("⌘E", "Ctrl+E", "Export the timeline as CSV", "Eksportuj oś czasu do CSV"),
            key("⌘,", "Ctrl+,", "Settings", "Ustawienia"),
        ],
        "steps": tx([
            "Open NetLens. On macOS 15 allow access to the local network once. The first scan takes about 10 seconds.",
            "Overview answers whether the internet is fine: a quality score with the reason, delay to the router and the internet, packet loss and the last speed test.",
            "Devices lists everything on your network with IP, MAC, maker and kind. Rename a device or fix its kind; a new device triggers a notification.",
            "Network map shows the router and every device around it. Click a device for its details.",
            "Speed test measures download, upload, delay, jitter and bufferbloat (A+ to F). Diagnostics tests DNS servers and traces the route to any host.",
            "Timeline shows when the internet had problems and which devices were online at the time. Closing the window keeps NetLens watching from the menu bar or tray.",
        ], [
            "Otwórz NetLens. Na macOS 15 zezwól raz na dostęp do sieci lokalnej. Pierwszy skan trwa około 10 sekund.",
            "Przegląd mówi, czy internet działa dobrze: wynik jakości z powodem, opóźnienie do routera i internetu, utrata pakietów i ostatni test prędkości.",
            "Urządzenia to wszystko w Twojej sieci z IP, MAC, producentem i rodzajem. Zmień nazwę albo rodzaj urządzenia; nowe urządzenie wywołuje powiadomienie.",
            "Mapa sieci pokazuje router i każde urządzenie wokół niego. Kliknij urządzenie, aby zobaczyć szczegóły.",
            "Test prędkości mierzy pobieranie, wysyłanie, opóźnienie, jitter i bufferbloat (od A+ do F). Diagnostyka testuje serwery DNS i śledzi trasę do dowolnego hosta.",
            "Oś czasu pokazuje, kiedy internet miał problemy i które urządzenia były wtedy w sieci. Zamknięcie okna nie wyłącza obserwacji: NetLens zostaje na pasku menu albo w zasobniku.",
        ]),
        "internet": tx("To measure it; speed test: Cloudflare", "Do pomiarów; test prędkości: Cloudflare"),
        "extra": {"label": tx("Admin rights", "Uprawnienia administratora"), "value": tx("not needed", "niepotrzebne")},
    },
    {
        "id": "retrohubby", "name": "RetroHubby", "repo": "RetroHubby", "asset": "RetroHubby", "hue": "#ff2a3d",
        "tagline": tx("Thirteen party games on the big screen with phones as the controllers, from Reflex Rush to Tilt Racer and Pin Drop, for up to 16 players, plus a marathon of the games you pick and awards at the end. Friends scan a QR code and play in the browser, no app needed.",
                      "Trzynaście gier imprezowych na dużym ekranie, a telefony są kontrolerami: od Reflex Rush po Tilt Racer i Pin Drop, do 16 graczy, plus maraton wybranych gier i wyróżnienia na koniec. Znajomi skanują kod QR i grają w przeglądarce, bez instalowania aplikacji."),
        "no_shortcut": tx("Everything happens on the big screen and the phones.", "Wszystko dzieje się na dużym ekranie i na telefonach."),
        "steps": tx([
            "Start RetroHubby on the computer connected to the TV. The host screen opens in the browser; press Full screen.",
            "Everyone joins the same Wi-Fi and scans the QR code: nickname, a quick avatar doodle, Join, then I'm ready.",
            "Pick a game and press Start game once enough players are ready (2 or 3 depending on the game; up to 16 in Settings), or tick Marathon and tap the cards to choose games and their order. Watch the big screen, answer on your phone.",
            "After the podium and the awards, players press Play again on their phones. Tonight's totals keep counting across games.",
        ], [
            "Uruchom RetroHubby na komputerze podłączonym do telewizora. Ekran hosta otworzy się w przeglądarce; kliknij Pełny ekran.",
            "Wszyscy łączą się z tą samą siecią Wi-Fi i skanują kod QR: nick, szybki rysunek awatara, Dołącz, potem Jestem gotowy.",
            "Wybierz grę i kliknij Zacznij grę, gdy gotowych jest dość graczy (2 lub 3 zależnie od gry; do 16 w Ustawieniach) albo zaznacz Maraton i stuknij karty, by wybrać gry i ich kolejność. Patrzcie na duży ekran, odpowiadajcie na telefonie.",
            "Po podium i wyróżnieniach gracze wybierają na telefonach Zagraj jeszcze raz. Wyniki wieczoru sumują się przez wszystkie gry.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Requires", "Wymaga"), "value": tx("Phones on the same Wi-Fi", "Telefonów w tej samej sieci Wi-Fi")},
    },
    {
        "id": "windowhop", "name": "WindowHop", "repo": "WindowHop", "asset": "WindowHop", "hue": "#ff2a3d",
        "tagline": tx("Save your window layouts as workspaces and hop between them with one shortcut. Every window returns to its place and size, and one key undoes the switch.",
                      "Zapisz układy okien jako przestrzenie robocze i przeskakuj między nimi jednym skrótem. Każde okno wraca na swoje miejsce i do swojego rozmiaru, a jeden klawisz cofa zmianę."),
        "shortcuts": [
            key("⌃⌥D", "Ctrl+Alt+D", "Open the map of workspaces", "Otwórz mapę przestrzeni"),
            key("↵", "Enter", "Switch to the selected workspace", "Przejdź do wybranej przestrzeni"),
            key("⌘N", "Ctrl+N", "Save this desktop as a workspace", "Zapisz ten pulpit jako przestrzeń"),
            key("⌘Z", "Ctrl+Z", "Undo the last switch", "Cofnij ostatnią zmianę"),
        ],
        "steps": tx([
            "On a Mac, allow Accessibility when WindowHop asks: macOS lets an app move other windows only with it. After an update it asks again.",
            "Arrange your windows, press ⌃⌥D or Ctrl+Alt+D and choose Save this desktop.",
            "Next time press the shortcut, pick a workspace with the arrows or type its name, and press Enter.",
            "Windows from outside the workspace are minimized; nothing is closed. You can turn this off in the settings.",
        ], [
            "Na Macu zezwól na Dostępność, gdy WindowHop o to poprosi: tylko tak macOS pozwala przesuwać okna innych aplikacji. Po aktualizacji zapyta ponownie.",
            "Ułóż okna, wciśnij ⌃⌥D albo Ctrl+Alt+D i wybierz Zapisz ten pulpit.",
            "Następnym razem wciśnij skrót, wybierz przestrzeń strzałkami albo wpisz jej nazwę i wciśnij Enter.",
            "Okna spoza przestrzeni zostaną zminimalizowane, nic się nie zamyka. Możesz to wyłączyć w ustawieniach.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Requires", "Wymaga"), "value": tx("Accessibility permission (Mac)", "Uprawnienia Dostępność (Mac)")},
    },
    {
        "id": "stickyy", "name": "Stickyy", "repo": "Stickyy", "asset": "Stickyy", "hue": "#facc15",
        "tagline": tx("Sticky notes that stay on top of every window, in yellow, orange and pink, with handwriting. At the time you set, a big exclamation mark covers the note until you click it.",
                      "Karteczki, które są zawsze nad wszystkimi oknami: żółte, pomarańczowe i różowe, z odręcznym pismem. O ustawionej godzinie karteczkę zakrywa duży wykrzyknik, dopóki jej nie klikniesz."),
        "shortcuts": [
            key("⌃⌥K", "Ctrl+Alt+K", "New note", "Nowa karteczka"),
            key("⌃⌥H", "Ctrl+Alt+H", "Hide or show all notes", "Ukryj albo pokaż karteczki"),
        ],
        "steps": tx([
            "Press ⌃⌥K or Ctrl+Alt+K and write.",
            "Drag the note by its top edge, also to another monitor. Pull the folded corner to resize it.",
            "Point at the note to see its buttons: three colours, the clock, a new note and delete.",
            "Click the clock and type a time. When it comes, an exclamation mark appears; click the note to clear it.",
        ], [
            "Wciśnij ⌃⌥K albo Ctrl+Alt+K i pisz.",
            "Przeciągaj karteczkę za górny brzeg, także na inny monitor. Pociągnij za zagięty róg, żeby zmienić rozmiar.",
            "Najedź na karteczkę, a pokażą się przyciski: trzy kolory, zegar, nowa karteczka i usuwanie.",
            "Kliknij zegar i wpisz godzinę. Gdy nadejdzie, pojawi się wykrzyknik; zniknie po kliknięciu karteczki.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Lives in", "Mieszka w"), "value": tx("menu bar (Mac) · tray (Windows)", "pasku menu (Mac) · zasobniku (Windows)")},
    },
]


# Screenshots added for modules (file, alt EN, alt PL), after the ones defined above.
MORE_SHOTS = {
    "windowhop": [
        ("windowhop-1.jpg", "The map: every workspace with a miniature of its layout", "Mapa: każda przestrzeń z miniaturą układu okien"),
        ("windowhop-2.jpg", "The same workspaces as a list", "Te same przestrzenie jako lista"),
        ("windowhop-3.jpg", "Saving the current desktop as a workspace", "Zapisywanie pulpitu jako przestrzeni"),
    ],
    "stickyy": [
        ("stickyy-1.jpg", "Notes in three colours above another window", "Karteczki w trzech kolorach nad innym oknem"),
        ("stickyy-2.jpg", "A reminder with the big exclamation mark, and setting the time", "Przypomnienie z dużym wykrzyknikiem i ustawianie godziny"),
        ("stickyy-3.jpg", "Settings", "Ustawienia"),
    ],
    "retrohubby": [
        ("retrohubby-1.jpg", "Lobby on the big screen: QR code, players and the game picker", "Lobby na dużym ekranie: kod QR, gracze i wybór gry"),
        ("retrohubby-2.jpg", "Retrollion: the rarer the right answer, the deeper the dive", "Retrollion: im rzadsza poprawna odpowiedź, tym głębsze nurkowanie"),
        ("retrohubby-5.jpg", "Tilt Racer: the race on the big screen, the phone is the steering wheel", "Tilt Racer: wyścig na dużym ekranie, telefon jest kierownicą"),
        ("retrohubby-6.jpg", "Pin Drop: every pin on the map and its distance", "Pin Drop: wszystkie pinezki na mapie i ich odległość"),
    ],
    "pocketdeck": [
        ("pocketdeck-1.jpg", "Presentation controls and a live stopwatch", "Sterowanie prezentacją i działający stoper"),
        ("pocketdeck-2.jpg", "Media controls in the desktop editor", "Sterowanie multimediami w edytorze na komputerze"),
    ],
    "netlens": [
        ("netlens-1.jpg", "The overview: connection quality, router and internet delay, devices and the last speed test", "Przegląd: jakość połączenia, opóźnienie routera i internetu, urządzenia i ostatni test prędkości"),
        ("netlens-2.jpg", "The Network Timeline: delays, problems and the devices that were online", "Oś czasu sieci: opóźnienia, problemy i urządzenia, które były w sieci"),
        ("netlens-3.jpg", "Devices on the network with makers, kinds and details", "Urządzenia w sieci z producentami, rodzajami i szczegółami"),
        ("netlens-4.jpg", "The speed test with delay under load and the bufferbloat grade", "Test prędkości z opóźnieniem pod obciążeniem i oceną bufferbloat"),
    ],
    "whatsrunning": [
        ("whatsrunning-1.jpg", "The overview: CPU, GPU, memory, disks and network live, and the busiest processes", "Przegląd: CPU, GPU, pamięć, dyski i sieć na żywo oraz najbardziej zajęte procesy"),
        ("whatsrunning-2.jpg", "The timeline: what loaded the computer in the last hour", "Oś czasu: co obciążało komputer w ostatniej godzinie"),
        ("whatsrunning-3.jpg", "Every process, with live charts and the app's last 24 hours", "Wszystkie procesy z wykresami na żywo i ostatnią dobą aplikacji"),
        ("whatsrunning-4.jpg", "Alert rules and the log of alerts and sudden spikes", "Reguły alertów i dziennik alertów oraz nagłych skoków"),
    ],
    "downloadly": [
        ("downloadly-1.jpg", "A video preview, format and quality, and the download queue", "Podgląd filmu, format i jakość oraz kolejka pobierania"),
    ],
    "macfriend": [
        ("macfriend-2.jpg", "The Settings window: movement, sleep and night", "Okno Ustawień: ruch, sen i noc"),
    ],
    "usefulbar": [
        ("usefulbar-1.jpg", "The bar calculating a percentage", "Pasek liczący procent"),
        ("usefulbar-2.jpg", "Every command after typing ?", "Wszystkie polecenia po wpisaniu ?"),
    ],
    "fastqr": [
        ("fastqr-1.jpg", "A QR code made from a copied link", "Kod QR ze skopiowanego linku"),
        ("fastqr-2.jpg", "Settings: shortcuts, error correction, screen scanning", "Ustawienia: skróty, korekcja błędów, skanowanie ekranu"),
    ],
    "clipzy": [
        ("clipzy-1.jpg", "Clipboard history with search and filters", "Historia schowka z wyszukiwaniem i filtrami"),
    ],
    "translateit": [
        ("translateit-1.jpg", "A translation bubble with a dictionary definition", "Dymek z tłumaczeniem i definicją ze słownika"),
    ],
    "classping": [
        ("classping-1.jpg", "Upcoming substitutions and cancelled lessons", "Nadchodzące zastępstwa i odwołane lekcje"),
    ],
    "sweepit": [
        ("sweepit-1.jpg", "Preview of a Downloads cleanup before anything moves", "Podgląd sprzątania Pobranych, zanim cokolwiek się przeniesie"),
    ],
}

# First version of each module that understands the hub contract (--settings, --language en|pl).
# Only add PocketDeck once real browser captures have been imported.
if all((OUT.parent / "shots" / shot[0]).is_file() for shot in MORE_SHOTS["pocketdeck"]):
    MODULES.append({
        "id": "pocketdeck", "name": "PocketDeck", "repo": "PocketDeck", "asset": "PocketDeck", "hue": "#ff2a3d",
        "tagline": tx("Use your phone as a custom panel for presentations, media and macros.",
                      "Steruj prezentacjami, multimediami i makrami z własnego panelu na telefonie."),
        "no_shortcut": tx("Tap a control on the paired phone.", "Dotknij kafelka na połączonym telefonie."),
        "steps": tx([
            "Open PocketDeck on a trusted private network. HTTP is unencrypted.",
            "Scan the QR code with your phone, compare both codes and approve on your computer.",
            "Choose a template and drag tiles. Configure HTTPS for macros and remote input.",
            "Start Keynote on Mac or PowerPoint on Windows. Keep the show in front.",
            "Stop PocketDeck from Settings when done.",
        ], [
            "Uruchom PocketDeck w zaufanej sieci prywatnej. HTTP nie jest szyfrowane.",
            "Zeskanuj kod QR, porównaj oba kody i zatwierdź telefon na komputerze.",
            "Wybierz szablon i przeciągaj kafelki. Skonfiguruj HTTPS do makr i gładzika.",
            "Włącz pokaz w Keynote na Macu lub w PowerPoint na Windowsie. Pozostaw go na pierwszym planie.",
            "Po zakończeniu zatrzymaj PocketDeck w ustawieniach.",
        ]),
        "internet": NOT_NEEDED,
        "extra": {"label": tx("Requires", "Wymaga"), "value": tx("Phone on the same Wi-Fi", "Telefonu w tej samej sieci Wi-Fi")},
    })

CONTRACT_SINCE = {
    "pocketdeck": "2.0.0-rc.1",
    "downloadly": "1.4.0", "seethemusic": "1.4.0", "repopolis": "1.4.0", "macfriend": "1.6.0",
    "usefulbar": "1.6.0", "fastqr": "1.4.0", "clipzy": "1.5.0", "translateit": "1.5.0",
    "classping": "1.4.0", "sweepit": "1.5.0", "whatsrunning": "1.0.0", "netlens": "1.0.0",
    "retrohubby": "0.1.0", "windowhop": "1.0.0", "stickyy": "1.0.0",
}

for module in MODULES:
    module["contract_since"] = CONTRACT_SINCE.get(module["id"], "")
    module.setdefault("screenshots", [])
    module["screenshots"] += [{"file": f, "alt": tx(en, pl)} for f, en, pl in MORE_SHOTS.get(module["id"], [])]
    module.setdefault("mac_universal", False)
    module.setdefault("settings_args", ["--settings"])
    module["icon"] = f"{module['id']}.svg"

# SmileyyHub 1.1.6 and older know these modules by their pre-rename ids and only show catalog entries whose id
# (and icon and screenshot files) they ship with. Repeat each module under its old id for them; newer hubs skip
# entries with "legacy_of" and move installed modules to the new ids themselves (smileyyhub/legacy.py).
LEGACY_IDS = {"translateit": "tlumacz", "clipzy": "schowek", "sweepit": "sprzatacz",
              "classping": "zastepstwa", "repopolis": "kodopolis"}
legacy = []
for module in MODULES:
    old = LEGACY_IDS.get(module["id"])
    if old:
        copy = json.loads(json.dumps(module))
        copy.update(id=old, legacy_of=module["id"], icon=f"{old}.svg")
        for shot in copy["screenshots"]:
            shot["file"] = shot["file"].replace(module["id"], old, 1)
        legacy.append(copy)

OUT.write_text(json.dumps({"format": 1, "modules": MODULES + legacy}, ensure_ascii=False, indent=1) + "\n",
               encoding="utf-8")
print(f"{OUT} ({len(MODULES)} modules)")
