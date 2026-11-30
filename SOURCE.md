# Source code / Исходный код

The in-game browser mod is published here as **source**, separately from the
ready-to-install package. GitHub's `Code` tab also serves the complete source tree.

Мод встроенного браузера опубликован здесь как **исходный код**, отдельно от
готового к установке пакета. Вкладка `Code` на GitHub тоже отдаёт полное дерево исходников.

## Canonical source (`src/`)

| File | What it is |
| --- | --- |
| `src/browser.py` | Client-side Python 2.7 module loaded by EVE `3724492 (V24.02)`; creates the neocom button and the in-client WebView window. |
| `src/home.html` | Default start page. It is intentionally plain `Start page`. The runtime page lives at `%LOCALAPPDATA%\EveJS\Igb\start.html`. |
| `src/Start-Igb.bat` | Small batch file used to launch the WebView2 host manually when testing. |
| `src/res/ui/texture/WindowIcons/evejsBrowser.png` | UI icon asset used by `browser.py`. |

## Ready-to-install package (`evejs-igb/`)

`evejs-igb/` contains the same source files **plus prebuilt binaries**. It is the
folder you copy to `<client directory>\mods\`. To refresh its source files from
`src/`, run `powershell -ExecutionPolicy Bypass -File build_release.ps1`.

## Prebuilt components

`Igb.exe` (WebView2 host), `igbhook.dll`, `igbpatch.dll` and the Microsoft
WebView2 redistributable DLLs are shipped **as binaries**. Their native source
code is not part of this repository. Everything written for this mod — the
client-side logic, the start page, the launcher script and the icon — is in `src/`.

## Source-only download

The release asset `EveJS-Ingame-Browser-3724492-source.zip` contains only the
files from `src/`, the three README files, this file and
`SHA256SUMS-source.txt`. It does not contain `Igb.exe` or any DLL.

Для установки нужен именно `evejs-igb/` из основного архива; исходный архив
предназначен для чтения и сборки, а не для копирования в папку `mods`.
