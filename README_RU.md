# In-game Browser — инструкция на русском

Мод встроенного браузера для клиента **EVE Online 3724492 (V24.02)**, проверенный с сервером **EveJS Elysian 261125.3**. Браузер работает внутри игрового окна и использует WebView2.

## Что входит

```
evejs-igb/
  browser.py                         # игровая часть (Python 2.7)
  home.html                          # стартовая страница по умолчанию
  Igb.exe                            # WebView2-хост
  igbhook.dll, igbpatch.dll          # хуки/патчи окна клиента
  Microsoft.Web.WebView2.Core.dll
  Microsoft.Web.WebView2.WinForms.dll
  WebView2Loader.dll
  Start-Igb.bat                      # запуск хоста отдельно (для проверки)
  res/ui/texture/WindowIcons/evejsBrowser.png
README_RU.md, README_EN.md, SHA256SUMS.txt
```

## Исходный код

Исходники лежат в [`src/`](src/) и в отдельном архиве
[EveJS-Ingame-Browser-3724492-source.zip](https://github.com/xarsdanx/eve-online-ingame-browser-mode/releases/download/v3724492/EveJS-Ingame-Browser-3724492-source.zip).
Внутри `browser.py`, `home.html`, `Start-Igb.bat`, иконка, инструкции и
`SHA256SUMS-source.txt` — без `Igb.exe` и DLL. Подробности: [SOURCE.md](SOURCE.md).
Папка `evejs-igb/` ниже — готовый к установке пакет: те же исходники плюс
готовые бинарники хоста.

## Установка

1. Полностью закройте клиент EVE и лаунчер.
2. Если папки `mods` нет — создайте её в каталоге клиента. Это не стандартная папка EVE; она нужна EveJS-лаунчеру.
3. Скопируйте папку `evejs-igb` **целиком** в `<каталог клиента>\mods\`.
   Пример: `E:\EVE Online - 3724492\mods\evejs-igb`.
4. Убедитесь, что внутри папки есть `browser.py`, `Igb.exe`, DLL-файлы WebView2 и `res\ui\texture\WindowIcons\evejsBrowser.png`.
5. Запустите игру **только через лаунчер** (`launcher-characters.exe`) и войдите в персонажа.
6. Браузер открывается из игрового интерфейса (иконка в неокоме). Для отдельной проверки хоста можно запустить `Start-Igb.bat`.

## Стартовая страница и язык

- Рабочая стартовая страница создаётся по пути `%LOCALAPPDATA%\EveJS\Igb\start.html`. По умолчанию это простая страница с заголовком `Start page`; при желании замените файл своим HTML.
- Название и подсказка браузера берутся из языка клиента. Язык клиента задаётся в `%APPDATA%\EVEJS\client-language.txt` (`EN` или `RU`) и/или настройками клиента. Поддерживаются `en-us`, `ru`, `de`, `fr`, `es`, `it`, `zh`, `ja`, `ko`.
- Для русского клиента интерфейс показывает `Браузер / Страницы внутри клиента`, для английского — `Browser / Pages inside the client`.

## Проверка и устранение неполадок

- Лог хука: `%LOCALAPPDATA%\EveJS\Igb\hook.log`.
- Если окно браузера пустое — проверьте, что установлен WebView2 Runtime и что `Igb.exe` лежит в корне папки `evejs-igb`, а не в подпапке `bin`.
- Не запускайте-mod из другой версии клиента: сборки хуков завязаны на V24.02 / `3724492`.
- Для проверки целостности используйте `SHA256SUMS.txt` (PowerShell: `Get-FileHash <файл> -Algorithm SHA256`).

## Удаление

Закройте клиент и удалите папку `<каталог клиента>\mods\evejs-igb`. Файл `%LOCALAPPDATA%\EveJS\Igb\start.html` можно оставить или удалить.
