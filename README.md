<h1 align="center">Screen Grab</h1>
<p align="center">
  <strong>From your screen to a shareable link in one shortcut.</strong><br>
  Five upload hosts. Three work without an account or API key.
</p>

<p align="center">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-0B1018?style=flat-square&logo=windows&logoColor=white">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <a href="LICENSE"><img alt="GPL-3.0-only" src="https://img.shields.io/badge/License-GPL--3.0--only-54E4B0?style=flat-square"></a>
</p>

<p align="center">
  <a href="#english">English</a> ·
  <a href="#deutsch">Deutsch</a> ·
  <a href="https://github.com/Leak1337/Screen-Grab/releases">Windows releases</a>
</p>

<p align="center">
  <img src="screen-grab.png" width="780" alt="Screen Grab with Uguu selected, capture controls and three example history entries">
</p>

## English

**Want to share a screenshot without signing up?** Choose **No API key**, pick a host and press <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> while Screen Grab has focus. The window hides, the app captures the selected display and the link lands on your clipboard.

> [!IMPORTANT]
> Capture starts the upload immediately, without a preview. **All screens** includes every connected monitor. Check what's visible before you press the shortcut. Anyone with the link may be able to view the image.

### Get started

For a Windows executable, check the [release notes and downloads](https://github.com/Leak1337/Screen-Grab/releases). Older builds may only support ImgBB. To use all five hosts, install Git and Python 3.10 or later and run these commands in PowerShell.

```powershell
git clone https://github.com/Leak1337/Screen-Grab.git
cd Screen-Grab
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe screenshot_uploader_gui.py
```

Already installed? Run just the last line from the project folder.

### Pick a host

| No API key | Link lifetime | Suggested use |
| --- | --- | --- |
| [Catbox](https://catbox.moe/tools.php) | No expiry requested | Default for new users |
| [Uguu](https://uguu.se/faq) | 3 hours | A quick review during a call |
| [Litterbox](https://litterbox.catbox.moe/) | 24 hours | Feedback over the next day |

| API key required | PowerShell environment variable |
| --- | --- |
| [ImgBB](https://api.imgbb.com/) | `IMGBB_API_KEY` |
| [Freeimage.host](https://freeimage.host/api) | `FREEIMAGE_API_KEY` |

You can also paste a key directly into the app. Screen Grab remembers your last host. If you already have an ImgBB key and no saved preference, it starts with ImgBB.

### Everyday controls

| To… | Use… |
| --- | --- |
| Capture a menu or tooltip | Pick a monitor and a **2** or **5 second** delay, then select **Capture & upload**. |
| Share an existing image | **Upload file…** accepts PNG, JPEG, BMP, GIF and WebP. Host limits vary. |
| Keep your clipboard unchanged after uploads | Turn off **Copy link automatically**. |
| Find a link again | **Recent uploads** keeps 25 links. **Copy** copies one, **Open** copies and opens it, and **Export** saves the list as JSON. |

<details>
<summary><strong>Privacy, saved keys and troubleshooting</strong></summary>

- Screenshots are encoded in memory. Existing files are sent with their original content, including any embedded metadata.
- Typed keys last for the session. **Save key** writes the key in plain text to `%APPDATA%\ScreenGrab\config.json`. Environment variables take precedence at startup. **Clear** removes the saved key for that host and restores any environment value.
- History lives in `%APPDATA%\ScreenGrab\history.json`. Removing a link only changes the local list. A link can stay in history after the hosted image expires.
- If an upload times out, the host may already have received the file. Check before retrying. Screen Grab never sends the image to a second host automatically.

</details>

<details>
<summary><strong>Tests and licensing</strong></summary>

Run `.\.venv\Scripts\python.exe -m unittest -v` in the project folder. Set `$env:SCREEN_GRAB_GUI_TEST = "1"` first to include the desktop test. Tests simulate capture and network uploads.

Original repository [Leak1337/Screen-Grab](https://github.com/Leak1337/Screen-Grab). Original project code is licensed under [GPL-3.0-only](LICENSE) unless marked otherwise. Preserve the attribution in [NOTICE](NOTICE) when redistributing covered code, including covered excerpts. Earlier [Apache 2.0](LICENSE-APACHE-2.0) versions and separately licensed material retain their respective terms.

</details>

---

## Deutsch

**Du möchtest einen Screenshot ohne Anmeldung teilen?** Wähle **No API key** und einen Anbieter. Drücke bei aktivem App-Fenster <kbd>Strg</kbd> + <kbd>Umschalt</kbd> + <kbd>S</kbd>. Screen Grab blendet das Fenster aus, nimmt den ausgewählten Bildschirm auf und kopiert den Link in die Zwischenablage.

> [!IMPORTANT]
> Die Aufnahme wird sofort ohne Vorschau hochgeladen. **All screens** umfasst alle angeschlossenen Monitore. Prüfe vor dem Auslösen, was dort zu sehen ist. Wer den Link hat, kann das Bild unter Umständen ansehen.

### Installation

Die Windows-EXE findest du bei den [Releases und Versionshinweisen](https://github.com/Leak1337/Screen-Grab/releases). Ältere Versionen unterstützen eventuell nur ImgBB. Für alle fünf Anbieter installiere Git und Python ab Version 3.10 und führe diese Befehle in PowerShell aus.

```powershell
git clone https://github.com/Leak1337/Screen-Grab.git
cd Screen-Grab
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe screenshot_uploader_gui.py
```

Schon installiert? Zum Starten reicht die letzte Zeile im Projektordner.

### Anbieter auswählen

| Ohne API-Schlüssel | Gültigkeit des Links | Empfehlung |
| --- | --- | --- |
| [Catbox](https://catbox.moe/tools.php) | Keine Ablaufzeit angefordert | Standard für neue Nutzer |
| [Uguu](https://uguu.se/faq) | 3 Stunden | Kurze Abstimmung im Gespräch |
| [Litterbox](https://litterbox.catbox.moe/) | 24 Stunden | Feedback bis zum nächsten Tag |

| Mit API-Schlüssel | PowerShell-Umgebungsvariable |
| --- | --- |
| [ImgBB](https://api.imgbb.com/) | `IMGBB_API_KEY` |
| [Freeimage.host](https://freeimage.host/api) | `FREEIMAGE_API_KEY` |

Du kannst den Schlüssel auch direkt in die App einfügen. Screen Grab merkt sich deine letzte Auswahl. Wenn du bereits einen ImgBB-Schlüssel eingerichtet und noch keinen Anbieter ausgewählt hast, startet die App mit ImgBB.

### Bedienung

| Was möchtest du tun? | So geht’s |
| --- | --- |
| Ein Menü oder einen Tooltip aufnehmen | Monitor und **2** oder **5 Sekunden** Verzögerung wählen, dann **Capture & upload** anklicken. |
| Eine vorhandene Datei teilen | **Upload file…** akzeptiert PNG, JPEG, BMP, GIF und WebP. Die Limits hängen vom Anbieter ab. |
| Die Zwischenablage nach dem Upload unverändert lassen | **Copy link automatically** ausschalten. |
| Einen Link wiederfinden | **Recent uploads** speichert 25 Links. **Copy** kopiert den Link, **Open** kopiert und öffnet ihn, **Export** speichert die Liste als JSON. |

<details>
<summary><strong>Datenschutz, gespeicherte Schlüssel und Fehlerbehebung</strong></summary>

- Screenshots verarbeitet die App im Arbeitsspeicher. Vorhandene Dateien werden mit ihrem ursprünglichen Inhalt einschließlich eingebetteter Metadaten übertragen.
- Eingegebene Schlüssel gelten für die laufende Sitzung. **Save key** speichert den Schlüssel im Klartext unter `%APPDATA%\ScreenGrab\config.json`. Beim Start haben Umgebungsvariablen Vorrang. **Clear** entfernt den gespeicherten Schlüssel dieses Anbieters und übernimmt wieder den Wert einer vorhandenen Umgebungsvariable.
- Der Verlauf liegt unter `%APPDATA%\ScreenGrab\history.json`. Wenn du einen Link lokal löschst, bleibt das Bild beim Anbieter erhalten. Abgelaufene Links können weiterhin im Verlauf stehen.
- Bei einer Zeitüberschreitung kann das Bild bereits beim Anbieter angekommen sein. Prüfe das vor einem erneuten Versuch. Screen Grab sendet dein Bild nie automatisch an einen zweiten Anbieter.

</details>

<details>
<summary><strong>Tests und Lizenz</strong></summary>

Führe im Projektordner `.\.venv\Scripts\python.exe -m unittest -v` aus. Setze vorher `$env:SCREEN_GRAB_GUI_TEST = "1"`, um auch das App-Fenster zu testen. Die Tests simulieren Bildschirmaufnahmen und Uploads.

Das Originalprojekt liegt auf [Leak1337/Screen-Grab](https://github.com/Leak1337/Screen-Grab). Für den eigenen Projektcode gilt [GPL-3.0-only](LICENSE), sofern er nicht anders gekennzeichnet ist. Bei der Weitergabe geschützten Codes muss der Herkunftshinweis aus [NOTICE](NOTICE) mit dem Link zum Originalprojekt erhalten bleiben. Das gilt auch für geschützte Ausschnitte. Für frühere Fassungen unter [Apache 2.0](LICENSE-APACHE-2.0) und separat lizenziertes Material gelten die jeweiligen Bedingungen.

</details>
