# EVE Online In-game Browser Mode

In-game browser mod for EVE Online client **3724492 (V24.02)**, tested with EveJS Elysian **261125.3**. The browser host is a WebView2 window docked into the client UI.

- [English install guide](README_EN.md)
- [Инструкция на русском](README_RU.md)
- [Source code](SOURCE.md) / [Исходный код](SOURCE.md) — canonical source in `src/`
- [SHA256SUMS.txt](SHA256SUMS.txt)

## Quick start (EN)

Create a `mods` folder in the client directory if it does not exist (this is not a stock EVE folder). Copy `evejs-igb/` into `<client directory>\mods\`, so that the path is `<client directory>\mods\evejs-igb\Start-Igb.bat`. Then launch EVE via your launcher and open the browser from the neocom. The runtime start page is `%LOCALAPPDATA%\EveJS\Igb\start.html` (plain `Start page` by default). Labels use the client language (`EN`/`RU` supported, plus `de`, `fr`, `es`, `it`, `zh`, `ja`, `ko`).

## Кратко (RU)

Если в каталоге клиента нет папки `mods`, создайте её — это не стандартная папка EVE. Скопируйте `evejs-igb/` в `<каталог клиента>\mods\`, чтобы получился путь `<каталог клиента>\mods\evejs-igb\Start-Igb.bat`. Запустите игру через лаунчер и откройте браузер из неокома. Стартовая страница — `%LOCALAPPDATA%\EveJS\Igb\start.html`. Надписи зависят от языка клиента (`EN`/`RU` и др.).

## Download

Ready-to-copy archive (source + prebuilt host): [EveJS-Ingame-Browser-3724492.zip](https://github.com/xarsdanx/eve-online-ingame-browser-mode/releases/download/v3724492/EveJS-Ingame-Browser-3724492.zip). Verify it with `SHA256SUMS.txt` for the mod files; the ZIP hash is published in the GitHub release notes.

Source only, no `exe`/`dll`: [EveJS-Ingame-Browser-3724492-source.zip](https://github.com/xarsdanx/eve-online-ingame-browser-mode/releases/download/v3724492/EveJS-Ingame-Browser-3724492-source.zip). The same source is browsable in [`src/`](src/) and downloadable as the repository `Code` archive. See [SOURCE.md](SOURCE.md).
