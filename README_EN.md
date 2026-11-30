# In-game Browser — English install guide

In-game browser mod for **EVE Online 3724492 (V24.02)**, tested with **EveJS Elysian 261125.3**. The browser opens as a normal in-game window and uses WebView2.

## Contents

```
evejs-igb/
  browser.py                         # client-side Python 2.7 module
  home.html                          # default start page
  Igb.exe                            # WebView2 host
  igbhook.dll, igbpatch.dll          # client window hooks/patches
  Microsoft.Web.WebView2.Core.dll
  Microsoft.Web.WebView2.WinForms.dll
  WebView2Loader.dll
  Start-Igb.bat                      # standalone host launcher (smoke test)
  res/ui/texture/WindowIcons/evejsBrowser.png
README_RU.md, README_EN.md, SHA256SUMS.txt
```

## Source code

The canonical source is in [`src/`](src/) and in the source-only release asset
[EveJS-Ingame-Browser-3724492-source.zip](https://github.com/xarsdanx/eve-online-ingame-browser-mode/releases/download/v3724492/EveJS-Ingame-Browser-3724492-source.zip).
It contains `browser.py`, `home.html`, `Start-Igb.bat`, the icon, this guide and
`SHA256SUMS-source.txt` — no `Igb.exe` and no DLLs. Details: [SOURCE.md](SOURCE.md).
The `evejs-igb/` folder below is the ready-to-install package: same source plus
prebuilt host binaries.

## Installation

1. Close the EVE client and the launcher completely.
2. If there is no `mods` folder, create it in the client directory. This is not a stock EVE folder; the EveJS launcher expects it.
3. Copy the whole `evejs-igb` folder into `<client directory>\mods\`.
   Example: `E:\EVE Online - 3724492\mods\evejs-igb`.
4. Make sure the folder contains `browser.py`, `Igb.exe`, the WebView2 DLLs and `res\ui\texture\WindowIcons\evejsBrowser.png`.
5. Start the game **only via the launcher** (`launcher-characters.exe`) and log in a character.
6. Open the browser from the in-game UI (neocom icon). To smoke-test the host alone, run `Start-Igb.bat`.

## Start page and language

- The runtime start page lives at `%LOCALAPPDATA%\EveJS\Igb\start.html`. By default it is a minimal page titled `Start page`; replace it with your own HTML if needed.
- Browser labels follow the client language. Set the launcher language in `%APPDATA%\EVEJS\client-language.txt` (`EN` or `RU`) and/or in client settings. Supported: `en-us`, `ru`, `de`, `fr`, `es`, `it`, `zh`, `ja`, `ko`.
- Russian clients show `Браузер / Страницы внутри клиента`; English clients show `Browser / Pages inside the client`.

## Checks and troubleshooting

- Hook log: `%LOCALAPPDATA%\EveJS\Igb\hook.log`.
- If the browser window is blank, verify WebView2 Runtime is installed and that `Igb.exe` sits in the root of `evejs-igb` (not in a `bin` subfolder).
- Do not reuse this mod with a different client build: the hooks are built for V24.02 / `3724492`.
- Verify file integrity with `SHA256SUMS.txt` (PowerShell: `Get-FileHash <file> -Algorithm SHA256`).

## Uninstall

Close the client and delete `<client directory>\mods\evejs-igb`. The `%LOCALAPPDATA%\EveJS\Igb\start.html` file may be kept or removed.
