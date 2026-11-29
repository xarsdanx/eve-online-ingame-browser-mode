# Python 2.7. Loaded inside the EVE client. The window is a normal game window,
# so snapping, stacking and the caption belong to the client. Chromium follows
# the content rectangle written to the bridge file.
from __future__ import absolute_import

import codecs
import json
import os
import sys
import traceback

# Windows ACP here is 65001; Python 2.7 has no cp65001 alias and crashes
# while logging startup. This hook runs before autoexec, so register it here
# instead of patching the signed client archives.
def _register_cp65001():
    try:
        codecs.lookup("cp65001")
        return
    except LookupError:
        pass
    utf8 = codecs.lookup("utf-8")
    def find(name):
        if name.lower().replace("_", "-") == "cp65001":
            return utf8
        return None
    codecs.register(find)


_register_cp65001()

BRIDGE = None
WINDOWS = []
NEXT_ID = 1
LAST_PUBLISHED = None
LAST_COUNT = None
BROWSER_CLASS = None
PINNED_ROOT = None
COMMAND_READY = False
ICON = "res:/ui/texture/WindowIcons/evejsBrowser.png"
# The same languages prefs.languageID can be (localization.const).
BROWSER_TEXT = {
    "en-us": (u"Browser", u"Pages inside the client"),
    "de": (u"Browser", u"Seiten im Client"),
    "fr": (u"Navigateur", u"Pages dans le client"),
    "es": (u"Navegador", u"P\u00e1ginas dentro del cliente"),
    "it": (u"Browser", u"Pagine nel client"),
    "ru": (u"\u0411\u0440\u0430\u0443\u0437\u0435\u0440", u"\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u044b \u0432\u043d\u0443\u0442\u0440\u0438 \u043a\u043b\u0438\u0435\u043d\u0442\u0430"),
    "zh": (u"\u6d4f\u89c8\u5668", u"\u5ba2\u6237\u7aef\u5185\u7684\u9875\u9762"),
    "ja": (u"\u30d6\u30e9\u30a6\u30b6", u"\u30af\u30e9\u30a4\u30a2\u30f3\u30c8\u5185\u306e\u30da\u30fc\u30b8"),
    "ko": (u"\ube0c\ub77c\uc6b0\uc800", u"\ud074\ub77c\uc774\uc5b8\ud2b8 \uc548\uc758 \ud398\uc774\uc9c0"),
}
FRONT_LAYERS = ("modal", "menu", "dropdown", "hint", "systemmenu", "loading", "abovemain")


def mod_dir():
    return os.path.dirname(os.path.abspath(__file__))


def bridge_dir():
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP") or "."
    path = os.path.join(base, "EveJS", "Igb")
    if not os.path.isdir(path):
        os.makedirs(path)
    return path


def log(line):
    try:
        handle = open(os.path.join(bridge_dir(), "client.log"), "ab")
        handle.write((line + "\n").encode("utf-8", "replace"))
        handle.close()
    except Exception:
        pass


def ui():
    # Do not import carbonui.uicore from the hook thread: on V24.02 that
    # starts a circular localization import before the client has finished
    # booting. The client imports the module itself; reuse that instance.
    module = sys.modules.get("carbonui.uicore")
    if module is None:
        return None
    return getattr(module, "uicore", None)


def client_language():
    code = "en-us"
    try:
        import localization.internalUtil as internal
        found = internal.GetLanguageIDClient()
        if isinstance(found, basestring) and found:
            code = found.lower()
    except Exception:
        pass
    if code == "en":
        code = "en-us"
    if code not in BROWSER_TEXT:
        code = "en-us"
    return code


def browser_name():
    return BROWSER_TEXT[client_language()][0]


def browser_description():
    return BROWSER_TEXT[client_language()][1]


def session_charid():
    try:
        import __builtin__
        current = getattr(__builtin__, "session", None)
        value = getattr(current, "charid", None)
        if value:
            return value
    except Exception:
        pass
    # V24.02 EveJS sessions omit charid. The launcher passes the selected
    # pilot as /character:<id>, which is a reliable readiness signal here.
    try:
        import blue
        for arg in blue.pyos.GetArg() or ():
            text = str(arg)
            if text.lower().startswith("/character:"):
                value = text.split(":", 1)[1]
                return long(value) if value.isdigit() else None
    except Exception:
        pass
    return None


def absolute_rect(obj):
    if obj is None:
        return None
    getter = getattr(obj, "GetAbsolute", None)
    if getter is None:
        return None
    try:
        left, top, width, height = getter()
    except Exception:
        return None
    if width < 8 or height < 8:
        return None
    return [int(left), int(top), int(width), int(height)]


def inset_content(rect):
    left, top, width, height = rect
    edge = 8
    if width <= edge * 3 or height <= edge * 2:
        return rect
    return [left + edge, top, width - edge * 2, height - edge]


def intersects(a, b):
    return a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1]


def is_shown(obj):
    if obj is None or getattr(obj, "destroyed", False):
        return False
    if getattr(obj, "display", True) is False:
        return False
    try:
        if float(getattr(obj, "opacity", 1)) <= 0.01:
            return False
    except Exception:
        pass
    return True


def is_layer_plate(rect):
    # Empty full-screen layers report the whole desktop. A wide station
    # plate is the same kind of false cover: clipping it hides the page.
    desktop = desktop_rect()
    width = desktop["w"]
    height = desktop["h"]
    if width < 32 or height < 32:
        return False
    if rect[2] >= width * 0.92 and rect[3] >= height * 0.92:
        return True
    return rect[2] >= width * 0.85 and rect[3] >= height * 0.5


def front_covers(owner, content):
    covers = []
    try:
        children = list(ui().layer.main.children)
    except Exception:
        return covers
    if owner not in children:
        return covers
    mine = children.index(owner)
    for other in children[:mine]:
        if not is_shown(other):
            continue
        rect = absolute_rect(other)
        if rect and not is_layer_plate(rect) and intersects(rect, content):
            covers.append(rect)
    try:
        core = ui()
        for name in FRONT_LAYERS:
            layer = getattr(core.layer, name, None)
            if layer is None or not getattr(layer, "display", False):
                continue
            for child in list(getattr(layer, "children", []) or []):
                if not is_shown(child):
                    continue
                rect = absolute_rect(child)
                if rect and not is_layer_plate(rect) and intersects(rect, content):
                    covers.append(rect)
    except Exception:
        pass
    return covers


def desktop_rect():
    try:
        rect = absolute_rect(ui().desktop)
        if rect:
            return {"x": rect[0], "y": rect[1], "w": rect[2], "h": rect[3]}
    except Exception:
        pass
    return {"x": 0, "y": 0, "w": 0, "h": 0}


def live_windows():
    alive = []
    for wnd in WINDOWS:
        if wnd is None or getattr(wnd, "destroyed", False):
            continue
        alive.append(wnd)
    del WINDOWS[:]
    WINDOWS.extend(alive)
    return alive


def replace_file(src, dst):
    # os.rename on Windows fails while the host is reading state.json.
    # MoveFileEx replaces the destination in one step.
    import ctypes
    ok = ctypes.windll.kernel32.MoveFileExW(
        unicode(src), unicode(dst), 1 | 8)
    if ok:
        return True
    log("replace state failed %s" % ctypes.GetLastError())
    return False


def publish():
    global LAST_PUBLISHED, LAST_COUNT
    # The host uses this for the page language and its own menus.
    payload = {"desktop": desktop_rect(), "windows": [], "language": client_language()}
    for wnd in live_windows():
        try:
            if getattr(wnd, "minimized", False) or getattr(wnd, "collapsed", False):
                continue
            content = absolute_rect(getattr(wnd, "content", None))
            if content is None:
                content = absolute_rect(wnd)
            if content is None:
                continue
            owner = getattr(wnd, "stack", None) or wnd
            area = inset_content(content)
            payload["windows"].append({
                "id": str(getattr(wnd, "windowInstanceID", None) or "evejs-1"),
                "x": area[0],
                "y": area[1],
                "w": area[2],
                "h": area[3],
                "covers": front_covers(owner, area),
            })
        except Exception:
            log(traceback.format_exc())
    text = json.dumps(payload)
    if text == LAST_PUBLISHED:
        return
    path = os.path.join(bridge_dir(), "state.json")
    temp = path + ".tmp"
    handle = open(temp, "wb")
    handle.write(text.encode("ascii"))
    handle.close()
    if replace_file(temp, path):
        LAST_PUBLISHED = text
        count = len(payload["windows"])
        if count != LAST_COUNT:
            LAST_COUNT = count
            log("windows %d" % count)


def ensure_host():
    exe = os.path.join(mod_dir(), "Igb.exe")
    if not os.path.exists(exe):
        log("Igb.exe is missing from the mod folder")
        return
    try:
        import subprocess
        subprocess.Popen([exe])
    except Exception:
        log(traceback.format_exc())


def write_json(name, payload):
    path = os.path.join(bridge_dir(), name)
    temp = path + ".tmp"
    handle = open(temp, "wb")
    handle.write(json.dumps(payload).encode("utf-8"))
    handle.close()
    replace_file(temp, path)


def looks_like_web(value):
    if not isinstance(value, basestring):
        return False
    text = value.strip().lower()
    return text.startswith("http://") or text.startswith("https://")


def client_is_closing():
    # The caption close button runs CmdQuitGame. While that question is up,
    # a link or a leftover "open" command must not create a browser window.
    import __builtin__
    if getattr(__builtin__, "evejs_igb_quit", False):
        return True
    try:
        core = ui()
    except Exception:
        return False
    for owner in (getattr(core, "cmd", None), getattr(core, "commandHandler", None)):
        if owner is not None and getattr(owner, "isCmdQuitPending", False):
            return True
    return False


def discard_open_command():
    path = os.path.join(bridge_dir(), "command.json")
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def open_url(url):
    if client_is_closing():
        discard_open_command()
        log("link ignored while the client is closing")
        return
    text = url.strip()
    write_json("navigate.json", {"url": text})
    if BROWSER_CLASS is not None:
        open_browser()
    else:
        # This copy has no window class. The live loop opens one window for a
        # link. A file without a reason is ignored, so a stale "open" cannot
        # recreate a window the player just closed.
        write_json("command.json", {"cmd": "open", "reason": "link"})
    log("open %s" % text)


def install_link_hook():
    # Chat, profiles, bookmarks and bulletins all end in ShellExecute or in
    # the http/https handler on svc.link. Both are redirected here.
    try:
        import blue
        # On V24.02 blue.os.ShellExecute exists but is read-only; the
        # svc.link handler below covers web links there.
        current = getattr(blue.os, "ShellExecute", None)
        if current is not None and not getattr(current, "_evejs_igb", False):
            def shell_execute(*args, **kwargs):
                for part in args:
                    if looks_like_web(part):
                        open_url(part)
                        return
                return current(*args, **kwargs)
            shell_execute._evejs_igb = True
            try:
                blue.os.ShellExecute = shell_execute
            except AttributeError:
                pass
    except Exception:
        log(traceback.format_exc())
    try:
        import __builtin__
        service = __builtin__.sm.GetService("link")
        handlers = service._registry._handlers
        def web_handler(url, link_text=None):
            open_url(url)
        for scheme in ("http", "https"):
            if scheme not in handlers:
                continue
            item = handlers[scheme]
            if getattr(item, "_evejs_igb", False):
                continue
            item.handler = web_handler
            item._evejs_igb = True
    except Exception:
        log(traceback.format_exc())
    log("web links open in the browser")
    install_quit_guard()


def clear_stale_suppress():
    # The host hides the page while this file exists. A previous quit can
    # leave it behind, and the next session would stay blank.
    path = os.path.join(bridge_dir(), "suppress.json")
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def install_quit_guard():
    # The second script has its own globals. The flag lives on the builtin
    # so the window loop and this hook see the same close.
    import __builtin__
    try:
        core = ui()
    except Exception:
        log(traceback.format_exc())
        return
    owners = []
    for owner in (getattr(core, "cmd", None), getattr(core, "commandHandler", None)):
        if owner is not None and owner not in owners:
            owners.append(owner)
    try:
        import __builtin__ as builtin_module
        service = builtin_module.sm.GetService("cmd")
        if service is not None and service not in owners:
            owners.append(service)
    except Exception:
        pass
    for owner in owners:
        current = getattr(owner, "CmdQuitGame", None)
        if current is None or getattr(current, "_evejs_igb", False):
            continue
        def guarded(original):
            def quitting(*args, **kwargs):
                import __builtin__
                __builtin__.evejs_igb_quit = True
                try:
                    discard_open_command()
                    write_json("suppress.json", {"suppress": 1})
                except Exception:
                    pass
                try:
                    return original(*args, **kwargs)
                finally:
                    __builtin__.evejs_igb_quit = False
                    try:
                        path = os.path.join(bridge_dir(), "suppress.json")
                        if os.path.exists(path):
                            os.remove(path)
                    except Exception:
                        pass
            return quitting
        wrapped = guarded(current)
        wrapped._evejs_igb = True
        try:
            setattr(owner, "CmdQuitGame", wrapped)
            log("quit leaves the browser closed")
        except Exception:
            log(traceback.format_exc())


def is_showing(wnd):
    if wnd is None or getattr(wnd, "destroyed", False):
        return False
    if getattr(wnd, "minimized", False) or getattr(wnd, "collapsed", False):
        return False
    if getattr(wnd, "display", True) is False:
        return False
    return True


def is_browser_window(wnd):
    if wnd is None:
        return False
    if BROWSER_CLASS is not None:
        try:
            if isinstance(wnd, BROWSER_CLASS):
                return True
        except Exception:
            pass
    return getattr(getattr(wnd, "__class__", None), "__name__", "") == "EvejsBrowserWindow"


def button_parent(data):
    getter = getattr(data, "GetParent", None)
    if getter is not None:
        try:
            return getter()
        except Exception:
            pass
    return getattr(data, "_parent", None)


def button_is_command(data):
    # The pinned control. It must stay even though it uses the same icon.
    return getattr(data, "id", None) == "evejsBrowser" and getattr(data, "cmdName", None) == "OpenEvejsBrowser"


def button_is_window_entry(data):
    # NeocomSvc.OnWindowOpened -> ConstructWindowButtonData adds this.
    # The parent id is the window __guid__, which is not evejsBrowser, so a
    # lookup by that one id missed it and the icon stayed.
    if data is None or getattr(data, "destroyed", False) or button_is_command(data):
        return False
    wnd_cls = getattr(data, "wndCls", None)
    if wnd_cls is BROWSER_CLASS or getattr(wnd_cls, "__name__", "") == "EvejsBrowserWindow":
        return True
    if getattr(data, "id", None) == "form.EvejsBrowserWindow":
        return True
    wnd = getattr(data, "wnd", None)
    if is_browser_window(wnd):
        return True
    try:
        from eve.client.script.ui.shared.neocom.neocom.neocomConst import BTNTYPE_WINDOW
        icon = getattr(data, "iconPath", None) or ""
        if getattr(data, "btnType", None) == BTNTYPE_WINDOW and "evejsBrowser" in unicode(icon):
            return True
    except Exception:
        pass
    return False


def each_neocom_button(neo):
    roots = []
    try:
        roots = list(neo.GetAllRootNodes() or [])
    except Exception:
        root = getattr(neo, "mainBtnDataRoot", None)
        if root is not None:
            roots.append(root)
    seen = set()
    stack = list(roots)
    while stack:
        node = stack.pop()
        if node is None or id(node) in seen:
            continue
        seen.add(id(node))
        children = getattr(node, "children", None)
        if children:
            try:
                stack.extend(list(children))
            except Exception:
                pass
        yield node


def release_window_button():
    try:
        neo = sm.GetService("neocom")
    except Exception:
        return
    doomed = []
    seen = set()
    try:
        buttons = list(each_neocom_button(neo))
    except Exception:
        log(traceback.format_exc())
        return
    for data in buttons:
        if not button_is_window_entry(data) or id(data) in seen:
            continue
        top = data
        while True:
            parent = button_parent(top)
            if parent is None or button_is_command(parent) or not button_is_window_entry(parent):
                break
            top = parent
        if id(top) in seen or button_is_command(top):
            continue
        seen.add(id(top))
        doomed.append(top)
    for data in doomed:
        try:
            ident = getattr(data, "id", None)
            data.Remove()
            log("duplicate neocom button removed %s" % ident)
        except Exception:
            log(traceback.format_exc())


def install_neocom_guard():
    # ScatterEvent looks the method up when the window opens and runs it
    # later. Replacing it here stops ConstructWindowButtonData from planting
    # the second icon. The pinned command button is untouched.
    try:
        neo = sm.GetService("neocom")
    except Exception:
        return
    for name in ("OnWindowOpened", "OnWindowMinimized", "ConstructWindowButtonData", "_CheckConstructWindowButtonData"):
        current = getattr(neo, name, None)
        if current is None or getattr(current, "_evejs_igb", False):
            continue
        def wrapped(original):
            def guard(wnd, *args, **kwargs):
                if is_browser_window(wnd):
                    return None
                return original(wnd, *args, **kwargs)
            return guard
        guard = wrapped(current)
        guard._evejs_igb = True
        try:
            setattr(neo, name, guard)
            log("neocom ignores browser window via %s" % name)
        except Exception:
            log(traceback.format_exc())


def keep_primary_window():
    alive = live_windows()
    if not alive:
        return None
    keep = alive[0]
    for extra in alive[1:]:
        try:
            extra.Close()
        except Exception:
            log(traceback.format_exc())
    return keep


def open_browser():
    global NEXT_ID
    if client_is_closing():
        discard_open_command()
        log("browser stayed closed")
        return None
    # One carbon window. Further pages are tabs in the host, not new windows.
    discard_open_command()
    ensure_host()
    wnd = keep_primary_window()
    if wnd is not None:
        try:
            if not is_showing(wnd):
                wnd.Maximize()
            else:
                ui().registry.SetFocus(wnd)
        except Exception:
            log(traceback.format_exc())
        release_window_button()
        publish()
        return wnd
    ident = "evejs-%d" % NEXT_ID
    NEXT_ID += 1
    wnd = BROWSER_CLASS.Open(windowInstanceID=ident)
    if wnd is not None and wnd not in WINDOWS:
        WINDOWS.append(wnd)
    release_window_button()
    publish()
    return wnd


def toggle_browser():
    # The same neocom button shows the window and hides it again.
    if client_is_closing():
        discard_open_command()
        log("browser stayed closed")
        return None
    ensure_host()
    wnd = keep_primary_window()
    if wnd is not None and is_showing(wnd):
        try:
            wnd.Minimize(False)
        except Exception:
            log(traceback.format_exc())
        release_window_button()
        publish()
        log("browser hidden")
        return wnd
    wnd = open_browser()
    if wnd is not None:
        log("browser shown")
    return wnd


def take_command():
    path = os.path.join(bridge_dir(), "command.json")
    if not os.path.exists(path):
        return
    try:
        raw = open(path, "rb").read()
    except Exception:
        return
    try:
        os.remove(path)
    except Exception:
        pass
    try:
        command = json.loads(raw.decode("utf-8"))
    except Exception:
        return
    if client_is_closing():
        log("open ignored while the client is closing")
        return
    # "link" and "show" reveal the one browser window. "new" is the old
    # new-window command; tabs live in that same window, so it must not
    # create another carbon window or another neocom icon.
    reason = command.get("reason")
    if command.get("cmd") == "open" and reason in ("link", "show", "new"):
        open_browser()
    elif command.get("cmd") == "open":
        log("stale open ignored")


def mount_icon():
    import blue
    folder = os.path.join(mod_dir(), "res")
    current = blue.paths.GetSearchPath("res")
    if current is None:
        current = u""
    elif isinstance(current, basestring):
        current = unicode(current)
    else:
        current = u";".join([unicode(part) for part in current])
    if folder.lower() not in current.lower():
        joined = unicode(folder) if not current else unicode(folder) + u";" + current
        blue.paths.SetSearchPath("res", joined)


def ensure_command():
    global COMMAND_READY
    if COMMAND_READY:
        return
    core = ui()

    # The client walks every registered command on each session change to
    # bind hotkeys (CommandMap.LoadAllAccelerators). A command that is not a
    # real CommandMapping breaks that walk, and every hotkey after it stops
    # working, so build the client's own class around a named function.
    def OpenEvejsBrowser(*args, **kwargs):
        toggle_browser()

    OpenEvejsBrowser.nameFunc = browser_name
    OpenEvejsBrowser.descriptionFunc = browser_description
    try:
        from carbonui.services.command import CommandMapping
        command = CommandMapping(OpenEvejsBrowser, None, "window")
    except Exception:
        log(traceback.format_exc())

        class BrowserCommand(object):
            name = "OpenEvejsBrowser"
            shortcut = None
            category = "window"
            isLocked = False
            ignoreModifierKey = False
            repeatable = False
            hint = None
            callback = staticmethod(OpenEvejsBrowser)

            def GetName(self):
                return browser_name()

            def GetDescription(self):
                return browser_name()

            def GetIcon(self):
                return None

            def GetShortcutAsString(self):
                return u""

            def GetDetailedDescription(self):
                return browser_description()

            def GetAccelerator(self):
                return None

            def SetShortcut(self, shortcut):
                self.shortcut = shortcut

        command = BrowserCommand()
    core.cmd.commandMap.AddCommand(command)
    COMMAND_READY = True


def ensure_button():
    global PINNED_ROOT
    neo = sm.GetService("neocom")
    root = getattr(neo, "mainBtnDataRoot", None)
    if root is None:
        return
    if PINNED_ROOT is root:
        return
    if neo.GetBtnData("evejsBrowser"):
        PINNED_ROOT = root
        return
    from eve.client.script.ui.shared.neocom.neocom.btnData.btnDataFactory import ConstructBtnData
    from eve.client.script.ui.shared.neocom.neocom.neocomConst import BTNTYPE_CMD
    ConstructBtnData(
        parent=root,
        btnID="evejsBrowser",
        btnType=BTNTYPE_CMD,
        label=browser_name(),
        iconPath=ICON,
        cmdName="OpenEvejsBrowser",
        isRemovable=True,
        isDraggable=True,
    )
    neo.UpdateNeocomButtons()
    PINNED_ROOT = root
    log("neocom button added")


def loop():
    import blue
    while True:
        try:
            ensure_button()
            install_neocom_guard()
            release_window_button()
            keep_primary_window()
            take_command()
            publish()
        except Exception:
            log(traceback.format_exc())
        blue.synchro.SleepWallclock(30)


def install():
    global BROWSER_CLASS
    from carbonui.control.window import Window

    class EvejsBrowserWindow(Window):
        __guid__ = "form.EvejsBrowserWindow"
        default_windowID = "evejsBrowser"
        default_caption = browser_name()
        default_width = 960
        default_height = 640
        default_minSize = (420, 280)
        default_isStackable = True
        default_isLockable = True
        default_isCollapseable = True
        default_isOverlayable = False
        default_isKillable = True
        default_isMinimizable = True
        default_isCompactable = False
        default_iconNum = ICON

        def ApplyAttributes(self, attributes):
            Window.ApplyAttributes(self, attributes)
            self.SetCaption(browser_name())
            if self not in WINDOWS:
                WINDOWS.append(self)
            # OnWindowOpened already ran inside ApplyAttributes and planted
            # the window's own neocom button. Drop it before it is drawn.
            release_window_button()

        def Close(self, *args, **kwargs):
            # The caption cross closed this window. Forget a queued open so
            # the loop does not build another one on the next tick.
            discard_open_command()
            if self in WINDOWS:
                WINDOWS.remove(self)
            try:
                return Window.Close(self, *args, **kwargs)
            finally:
                publish()

    BROWSER_CLASS = EvejsBrowserWindow
    mount_icon()
    install_link_hook()
    ensure_command()
    ensure_button()
    install_neocom_guard()
    release_window_button()
    import uthread
    uthread.new(loop)
    log("neocom browser ready")


def boot():
    import blue
    announced = False
    log("waiting for the character session")
    while True:
        try:
            core = ui()
            layer = getattr(core, "layer", None)
            ready = getattr(layer, "main", None) is not None and session_charid()
        except Exception:
            ready = False
            if not announced:
                log(traceback.format_exc())
                announced = True
        if ready:
            break
        blue.synchro.SleepWallclock(500)
    try:
        install()
    except Exception:
        log(traceback.format_exc())


def main():
    import __builtin__
    if getattr(__builtin__, "evejs_igb_loaded", False):
        install_link_hook()
        return
    __builtin__.evejs_igb_loaded = True
    __builtin__.evejs_igb_link_hook = install_link_hook
    clear_stale_suppress()
    import uthread
    uthread.new(boot)


main()
