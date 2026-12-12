from __future__ import annotations

import ctypes
import queue
import sys
import threading
import time
import tkinter as tk
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

VERSION = "0.9.0"

logger_instance = None


class TyperLogger:
    LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "TRACE", "VERBOSE"]

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.level_enabled = {level: True for level in self.LEVELS}
        self.log_files = []
        self._setup_log_files()

    def _setup_log_files(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_name = f"Typer_{VERSION}_{timestamp}.log"

        # Путь к exe файлу и его директория
        exe_path = Path(sys.executable)
        exe_dir = exe_path.parent

        locations = [
            exe_dir / log_name,  # Рядом с exe
            Path.cwd() / log_name,  # Рабочая директория
            Path.home() / "AppData" / "Local" / "Typer" / log_name,  # Локальная AppData
        ]

        for log_path in locations:
            try:
                log_path.parent.mkdir(parents=True, exist_ok=True)
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(f"=== Typer v{VERSION} started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
                    f.write(f"Log file: {log_path}\n")
                    f.write(f"EXE: {exe_path}\n")
                    f.write(f"CWD: {Path.cwd()}\n\n")
                self.log_files.append(log_path)
                print(f"LOG CREATED: {log_path}")
            except Exception as e:
                print(f"FAILED to create log at {log_path}: {e}", file=sys.stderr)

        if not self.log_files:
            print("ERROR: No log files could be created!", file=sys.stderr)

    def set_enabled(self, enabled: bool):
        self.enabled = enabled

    def set_level_enabled(self, level_name: str, enabled: bool):
        if level_name in self.level_enabled:
            self.level_enabled[level_name] = enabled

    def set_all_levels(self, enabled: bool):
        for level in self.level_enabled:
            self.level_enabled[level] = enabled

    def _write(self, level: str, message: str):
        if not self.enabled or not self.log_files:
            return
        if not self.level_enabled.get(level, False):
            return
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for log_file in self.log_files:
            try:
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(f"{timestamp} - {level} - {message}\n")
            except Exception as e:
                print(f"Failed to write to {log_file}: {e}", file=sys.stderr)

    def debug(self, message: str):
        self._write("DEBUG", message)

    def info(self, message: str):
        self._write("INFO", message)
        print(f"INFO: {message}")

    def warning(self, message: str):
        self._write("WARNING", message)
        print(f"WARNING: {message}")

    def error(self, message: str):
        self._write("ERROR", message)
        print(f"ERROR: {message}")

    def critical(self, message: str):
        self._write("CRITICAL", message)
        print(f"CRITICAL: {message}")

    def trace(self, message: str):
        self._write("TRACE", message)

    def verbose(self, message: str):
        self._write("VERBOSE", message)


if ctypes.sizeof(ctypes.c_void_p) == 8:
    ULONG_PTR = ctypes.c_ulonglong
else:
    ULONG_PTR = ctypes.c_ulong


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_ushort),
        ("wParamH", ctypes.c_ushort),
    ]


class INPUT_UNION(ctypes.Union):
    # Размер INPUT определяется самым крупным вариантом union (MOUSEINPUT).
    # Если оставить только KEYBDINPUT, SendInput на 64-bit Windows вернёт ERROR_INVALID_PARAMETER (87).
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("union",)
    _fields_ = [("type", ctypes.c_ulong), ("union", INPUT_UNION)]


INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_SCANCODE = 0x0008
KEYEVENTF_EXTENDEDKEY = 0x0001
VK_RETURN = 0x0D
VK_TAB = 0x09
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12
VK_RMENU = 0xA5
VK_NUMLOCK = 0x90
VK_LBUTTON = 0x01
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_APP_TOGGLE_NUMLOCK = 0x8001
WM_APP_TRAY = WM_APP_TOGGLE_NUMLOCK + 1
WM_TRAY_CALLBACK = 0x8002
WM_RBUTTONUP = 0x0205
WM_LBUTTONDBLCLK = 0x0203
NIM_ADD = 0
NIM_MODIFY = 1
NIM_DELETE = 2
NIF_MESSAGE = 1
NIF_ICON = 2
NIF_TIP = 4
IDI_APPLICATION = 32512
IMAGE_ICON = 1
LR_LOADFROMFILE = 0x0010
LR_DEFAULTSIZE = 0x0040
TPM_LEFTALIGN = 0
TPM_BOTTOMALIGN = 0x0020
TPM_RETURNCMD = 0x0100
MF_STRING = 0
MF_SEPARATOR = 0x0800
MF_GRAYED = 1
SW_HIDE = 0
SW_SHOW = 5
SW_SHOWNORMAL = 1
HOTKEY_START = 1
HOTKEY_STOP = 2
HOTKEY_NUMLOCK = 3
GA_ROOT = 2
SW_RESTORE = 9
SW_MAXIMIZE = 3
SW_MINIMIZE = 6
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_CHAR = 0x0102


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND), ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT), ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON), ("szTip", wintypes.WCHAR * 128),
        ("dwState", wintypes.DWORD), ("dwStateMask", wintypes.DWORD),
        ("szInfo", wintypes.WCHAR * 256), ("uTimeoutOrVersion", wintypes.UINT),
        ("szInfoTitle", wintypes.WCHAR * 64), ("dwInfoFlags", wintypes.DWORD),
        ("guidItem", ctypes.c_byte * 16), ("hBalloonIcon", wintypes.HICON),
    ]

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
user32.RegisterHotKey.restype = wintypes.BOOL
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.UnregisterHotKey.restype = wintypes.BOOL
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = ctypes.c_int
user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT]
user32.PeekMessageW.restype = wintypes.BOOL
user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostThreadMessageW.restype = wintypes.BOOL
user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.GetKeyState.argtypes = [ctypes.c_int]
user32.GetKeyState.restype = ctypes.c_short
user32.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
user32.GetCursorPos.restype = wintypes.BOOL
user32.WindowFromPoint.argtypes = [POINT]
user32.WindowFromPoint.restype = wintypes.HWND
user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
user32.GetAncestor.restype = wintypes.HWND
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.restype = ctypes.c_int
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int
user32.IsWindow.argtypes = [wintypes.HWND]
user32.IsWindow.restype = wintypes.BOOL
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetActiveWindow.argtypes = [wintypes.HWND]
user32.SetActiveWindow.restype = wintypes.HWND
user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
user32.AttachThreadInput.restype = wintypes.BOOL
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL
user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.SendMessageW.restype = wintypes.LPARAM
kernel32.GetCurrentThreadId.restype = wintypes.DWORD
user32.VkKeyScanExW.argtypes = [wintypes.WCHAR, wintypes.HKL]
user32.VkKeyScanExW.restype = ctypes.c_short
user32.MapVirtualKeyExW.argtypes = [wintypes.UINT, wintypes.UINT, wintypes.HKL]
user32.MapVirtualKeyExW.restype = wintypes.UINT
user32.GetKeyboardLayout.argtypes = [wintypes.DWORD]
user32.GetKeyboardLayout.restype = wintypes.HKL
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.LoadImageW.restype = wintypes.HANDLE
user32.DestroyIcon.argtypes = [wintypes.HICON]
user32.CreatePopupMenu.restype = wintypes.HANDLE
user32.AppendMenuW.argtypes = [wintypes.HANDLE, wintypes.UINT, ULONG_PTR, wintypes.LPCWSTR]
user32.TrackPopupMenu.argtypes = [wintypes.HANDLE, wintypes.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HWND, ctypes.c_void_p]
user32.TrackPopupMenu.restype = wintypes.UINT
user32.DestroyMenu.argtypes = [wintypes.HANDLE]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
shell32 = ctypes.WinDLL("shell32", use_last_error=True)
shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
shell32.Shell_NotifyIconW.restype = wintypes.BOOL


# Максимум событий SendInput за один вызов (ограничение Windows).
SEND_INPUT_BATCH_LIMIT = 32767


def _send_inputs_batched(key_inputs: list[KEYBDINPUT]) -> None:
    """Отправка последовательности клавиш батчами по SEND_INPUT_BATCH_LIMIT."""
    for start in range(0, len(key_inputs), SEND_INPUT_BATCH_LIMIT):
        _send_keyboard_inputs(key_inputs[start:start + SEND_INPUT_BATCH_LIMIT])


def build_char_inputs(character: str, layout: int) -> list[KEYBDINPUT]:
    """Полная последовательность нажатий/отпусков для одного символа (без отправки).

    Один вызов VkKeyScanExW на символ; для AltGr/Ctrl-комбинаций и Unicode-символов
    формируются соответствующие пакеты. Возвращает пустой список, если символ не
    может быть введён физически и не является управляющим.
    """
    if character == "\n":
        return [KEYBDINPUT(VK_RETURN, 0, 0, 0, 0), KEYBDINPUT(VK_RETURN, 0, KEYEVENTF_KEYUP, 0, 0)]
    if character == "\t":
        return [KEYBDINPUT(VK_TAB, 0, 0, 0, 0), KEYBDINPUT(VK_TAB, 0, KEYEVENTF_KEYUP, 0, 0)]

    mapped = user32.VkKeyScanExW(character, layout)
    if mapped != -1:
        vk = mapped & 0xFF
        shift_state = (mapped >> 8) & 0xFF
        inputs: list[KEYBDINPUT] = []
        if shift_state & 0x01:
            inputs.append(KEYBDINPUT(VK_SHIFT, 0, 0, 0, 0))
        inputs.append(KEYBDINPUT(vk, 0, 0, 0, 0))
        inputs.append(KEYBDINPUT(vk, 0, KEYEVENTF_KEYUP, 0, 0))
        if shift_state & 0x01:
            inputs.append(KEYBDINPUT(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0, 0))
        return inputs

    # Символ без физической клавиши — Unicode-пакеты (surrogate pairs для astral).
    logger.warning("Using Unicode input for character: %r", character)
    encoded = character.encode("utf-16-le", errors="surrogatepass")
    inputs = []
    for index in range(0, len(encoded), 2):
        code_unit = int.from_bytes(encoded[index:index + 2], "little")
        inputs.append(KEYBDINPUT(0, code_unit, KEYEVENTF_UNICODE, 0, 0))
        inputs.append(KEYBDINPUT(0, code_unit, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0))
    return inputs


def force_window_focus(hwnd: int) -> bool:
    """Агрессивный захват фокуса окна для сложных сценариев (VMware + RDP)."""
    global logger_instance
    if logger_instance:
        logger_instance.info(f"Attempting to force focus on window: {hwnd}")

    if not user32.IsWindow(hwnd):
        if logger_instance:
            logger_instance.error(f"Window {hwnd} is not valid")
        return False

    if not user32.IsWindowVisible(hwnd):
        if logger_instance:
            logger_instance.warning(f"Window {hwnd} is not visible, attempting to show")
        user32.ShowWindow(hwnd, SW_SHOW)

    user32.ShowWindow(hwnd, SW_RESTORE)
    time.sleep(0.05)

    foreground_hwnd = user32.GetForegroundWindow()
    current_thread_id = kernel32.GetCurrentThreadId()
    target_thread_id = user32.GetWindowThreadProcessId(hwnd, None)

    if logger_instance:
        logger_instance.debug(f"Current thread: {current_thread_id}, Target thread: {target_thread_id}")

    if current_thread_id != target_thread_id:
        if logger_instance:
            logger_instance.debug(f"Attaching thread input: {current_thread_id} -> {target_thread_id}")
        if user32.AttachThreadInput(current_thread_id, target_thread_id, True):
            if logger_instance:
                logger_instance.debug("Thread input attached successfully")
        else:
            if logger_instance:
                logger_instance.warning("Failed to attach thread input")

    user32.SetForegroundWindow(hwnd)
    user32.SetActiveWindow(hwnd)

    time.sleep(0.1)

    if current_thread_id != target_thread_id:
        user32.AttachThreadInput(current_thread_id, target_thread_id, False)
        if logger_instance:
            logger_instance.debug("Thread input detached")

    final_foreground = user32.GetForegroundWindow()
    success = final_foreground == hwnd

    if logger_instance:
        logger_instance.info(f"Force focus result: {success}, foreground={final_foreground}")

    return success


def _send_post_message(hwnd: int, vk: int, key_down: bool = True) -> None:
    """Отправка клавиши через PostMessage для приложений которые игнорируют SendInput."""
    global logger_instance
    message = WM_KEYDOWN if key_down else WM_KEYUP
    if logger_instance:
        logger_instance.trace(f"PostMessage: hwnd={hwnd}, vk={vk}, msg={'KEYDOWN' if key_down else 'KEYUP'}")
    user32.PostMessageW(hwnd, message, vk, 0)


def _send_keyboard_inputs(key_inputs: list[KEYBDINPUT]) -> None:
    global logger_instance
    events = (INPUT * len(key_inputs))(
        *(INPUT(type=INPUT_KEYBOARD, ki=key_input) for key_input in key_inputs)
    )
    sent = user32.SendInput(len(events), events, ctypes.sizeof(INPUT))
    if sent != len(events):
        error = ctypes.WinError()
        if logger_instance:
            logger_instance.error(f"SendInput failed: sent {sent}/{len(events)}, error: {error}")
        releases = [
            KEYBDINPUT(item.wVk, item.wScan, item.dwFlags | KEYEVENTF_KEYUP, 0, 0)
            for item in reversed(key_inputs[:sent])
            if not item.dwFlags & KEYEVENTF_KEYUP
        ]
        if releases:
            release_events = (INPUT * len(releases))(
                *(INPUT(type=INPUT_KEYBOARD, ki=item) for item in releases)
            )
            user32.SendInput(len(release_events), release_events, ctypes.sizeof(INPUT))
        raise error


def _send_key(vk: int = 0, scan: int = 0, unicode_key: bool = False) -> None:
    global logger_instance
    flags = KEYEVENTF_UNICODE if unicode_key else 0
    if logger_instance:
        logger_instance.trace(f"Sending key: vk={vk}, scan={scan}, unicode={unicode_key}")
    _send_keyboard_inputs([
        KEYBDINPUT(vk, scan, flags, 0, 0),
        KEYBDINPUT(vk, scan, flags | KEYEVENTF_KEYUP, 0, 0),
    ])


def _scan_code_input(vk: int, layout: int, key_up: bool = False) -> KEYBDINPUT:
    global logger_instance
    scan = user32.MapVirtualKeyExW(vk, 4, layout)
    if not scan:
        if logger_instance:
            logger_instance.error(f"No scan code for virtual key {vk}, layout {layout}")
        raise OSError(f"No scan code for virtual key {vk}.")
    extended = (scan & 0xFF00) in (0xE000, 0xE100)
    flags = KEYEVENTF_SCANCODE | (KEYEVENTF_EXTENDEDKEY if extended else 0)
    if key_up:
        flags |= KEYEVENTF_KEYUP
    if logger_instance:
        logger_instance.trace(f"Scan code: vk={vk}, scan={scan}, extended={extended}, key_up={key_up}")
    return KEYBDINPUT(0, scan & 0xFF, flags, 0, 0)


class GlobalHotkeys(threading.Thread):
    def __init__(self, events: queue.Queue[str]) -> None:
        super().__init__(daemon=True)
        self.events = events
        self.thread_id = 0
        self.registered_hotkeys: list[int] = []
        self.ready = threading.Event()

    def set_numlock_enabled(self, enabled: bool) -> bool:
        if not self.ready.wait(timeout=1) or not self.is_alive():
            return False
        return bool(user32.PostThreadMessageW(self.thread_id, WM_APP_TOGGLE_NUMLOCK, int(enabled), 0))

    def run(self) -> None:
        self.thread_id = kernel32.GetCurrentThreadId()
        message = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(message), None, 0, 0, 0)
        self.ready.set()
        numlock_is_on = bool(user32.GetKeyState(VK_NUMLOCK) & 1)
        hotkeys = (
            (HOTKEY_START, ord("C")),
            (HOTKEY_STOP, ord("X")),
        )
        for hotkey_id, key in hotkeys:
            if user32.RegisterHotKey(None, hotkey_id, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, key):
                self.registered_hotkeys.append(hotkey_id)
            else:
                error_code = ctypes.get_last_error()
                self.events.put(f"hotkey_error:{hotkey_id}:{error_code}")
                break

        if len(self.registered_hotkeys) != len(hotkeys):
            for hotkey_id in self.registered_hotkeys:
                user32.UnregisterHotKey(None, hotkey_id)
            self.registered_hotkeys.clear()
            return

        while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
            if message.message == WM_APP_TOGGLE_NUMLOCK:
                if message.wParam and HOTKEY_NUMLOCK not in self.registered_hotkeys:
                    if user32.RegisterHotKey(None, HOTKEY_NUMLOCK, MOD_NOREPEAT, VK_NUMLOCK):
                        self.registered_hotkeys.append(HOTKEY_NUMLOCK)
                        numlock_is_on = bool(user32.GetKeyState(VK_NUMLOCK) & 1)
                    else:
                        self.events.put("numlock_error")
                elif not message.wParam and HOTKEY_NUMLOCK in self.registered_hotkeys:
                    user32.UnregisterHotKey(None, HOTKEY_NUMLOCK)
                    self.registered_hotkeys.remove(HOTKEY_NUMLOCK)
            elif message.message == WM_HOTKEY:
                if message.wParam == HOTKEY_START:
                    self.events.put(f"start:{user32.GetForegroundWindow() or 0}")
                elif message.wParam == HOTKEY_STOP:
                    self.events.put("stop")
                elif message.wParam == HOTKEY_NUMLOCK:
                    # The state before the press chooses the action: OFF starts, ON stops.
                    if numlock_is_on:
                        self.events.put("stop")
                    else:
                        self.events.put(f"start:{user32.GetForegroundWindow() or 0}")
                    numlock_is_on = not numlock_is_on

        for hotkey_id in self.registered_hotkeys:
            user32.UnregisterHotKey(None, hotkey_id)
        self.registered_hotkeys.clear()

    def close(self) -> None:
        if self.thread_id:
            user32.PostThreadMessageW(self.thread_id, 0x0012, 0, 0)  # WM_QUIT


class TyperApp:
    def __init__(self, root: tk.Tk) -> None:
        global logger_instance
        self.root = root
        self.logger = TyperLogger(enabled=True)
        logger_instance = self.logger
        self.logger.info(f"Typer v{VERSION} starting")
        icon_root = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
        self._window_icons: dict[str, tk.PhotoImage] = {}
        for state, filename in (
            ("idle", "icon.png"),
            ("running", "icon-running.png"),
            ("stopping", "icon-stopping.png"),
            ("stopped", "icon-stopped.png"),
        ):
            icon_path = icon_root / filename
            if icon_path.is_file():
                try:
                    self._window_icons[state] = tk.PhotoImage(file=str(icon_path))
                except tk.TclError:
                    pass
        if "idle" in self._window_icons:
            self.root.iconphoto(True, self._window_icons["idle"])
        self.root.title(f"Typer v{VERSION} — ввод текста по горячей клавише")
        self.root.geometry("760x680")
        self.root.minsize(650, 560)
        self.settings = self._load_settings()

        self.events: queue.Queue[str] = queue.Queue()
        self.hotkeys = GlobalHotkeys(self.events)
        self.stop_event = threading.Event()
        self.worker: threading.Thread | None = None
        self.loaded_text = ""
        self.pasted_text = ""
        self.input_mode = tk.StringVar(value="file")
        self.previous_input_mode = "file"
        self.output_mode = tk.StringVar(value="active")
        self.numlock_enabled = tk.BooleanVar(value=False)
        self.target_hwnd: int | None = None
        self.target_window_title = ""
        self.selecting_window = False
        self.waiting_for_mouse_release = False
        self.file_path = tk.StringVar(value="Файл не выбран")
        self.target_label = tk.StringVar(value="Целевое окно: активное окно")
        self.delay_ms = tk.StringVar(value="15")
        self.status = tk.StringVar(value="Выберите текстовый файл")
        self.indicator_text = tk.StringVar(value="Ожидание")

        self.minimize_to_tray = tk.BooleanVar(value=self.settings.get("minimize_to_tray", False))
        self.start_minimized = tk.BooleanVar(value=self.settings.get("start_minimized", False))
        self.minimize_on_select = tk.BooleanVar(value=self.settings.get("minimize_on_select", True))
        self.aggressive_focus = tk.BooleanVar(value=self.settings.get("aggressive_focus", False))
        self.logging_enabled = tk.BooleanVar(value=self.settings.get("logging_enabled", True))
        self.log_levels = {
            "DEBUG": tk.BooleanVar(value=self.settings.get("log_debug", True)),
            "INFO": tk.BooleanVar(value=self.settings.get("log_info", True)),
            "WARNING": tk.BooleanVar(value=self.settings.get("log_warning", True)),
            "ERROR": tk.BooleanVar(value=self.settings.get("log_error", True)),
            "CRITICAL": tk.BooleanVar(value=self.settings.get("log_critical", True)),
            "TRACE": tk.BooleanVar(value=self.settings.get("log_trace", True)),
            "VERBOSE": tk.BooleanVar(value=self.settings.get("log_verbose", True)),
        }

        self.logger.set_enabled(self.logging_enabled.get())
        for level_name, var in self.log_levels.items():
            self.logger.set_level_enabled(level_name, var.get())



        self._build_ui()
        self._init_tray()
        self.hotkeys.start()
        self.root.after(60, self._process_events)
        self.root.protocol("WM_DELETE_WINDOW", self._close)
        self.root.bind("<Unmap>", self._on_unmap)
        if self.start_minimized.get():
            self.root.after(0, self._minimize)

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=18)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Автоматический ввод текста", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(
            frame,
            text="Выберите файл или вставьте текст, затем выберите место ввода.",
            wraplength=700,
        ).pack(anchor="w", pady=(5, 12))

        source_row = ttk.Frame(frame)
        source_row.pack(fill="x")
        ttk.Label(source_row, text="Источник текста:").pack(side="left")
        ttk.Radiobutton(
            source_row, text="Файл", variable=self.input_mode, value="file",
            command=self._set_input_mode,
        ).pack(side="left", padx=(10, 4))
        ttk.Radiobutton(
            source_row, text="Вставленный текст", variable=self.input_mode, value="text",
            command=self._set_input_mode,
        ).pack(side="left", padx=4)

        file_row = ttk.Frame(frame)
        file_row.pack(fill="x", pady=(8, 0))
        ttk.Button(file_row, text="Выбрать TXT…", command=self._choose_file).pack(side="left")
        ttk.Label(file_row, textvariable=self.file_path).pack(side="left", padx=10, fill="x", expand=True)

        ttk.Label(frame, text="Текст (в режиме файла — предпросмотр, в режиме текста — поле для вставки):").pack(
            anchor="w", pady=(10, 0)
        )
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill="both", expand=True, pady=(5, 4))
        self.source_editor = tk.Text(text_frame, height=12, wrap="word", font=("Segoe UI", 10))
        text_scroll = ttk.Scrollbar(text_frame, command=self.source_editor.yview)
        self.source_editor.configure(yscrollcommand=text_scroll.set)
        self.source_editor.pack(side="left", fill="both", expand=True)
        text_scroll.pack(side="right", fill="y")

        ttk.Label(frame, text="Куда вводить:").pack(anchor="w", pady=(6, 0))
        output_row = ttk.Frame(frame)
        output_row.pack(fill="x")
        ttk.Radiobutton(
            output_row, text="Текущее поле", variable=self.output_mode, value="active"
        ).pack(side="left", padx=(0, 8))
        ttk.Radiobutton(
            output_row, text="Выбранное окно", variable=self.output_mode, value="selected"
        ).pack(side="left", padx=8)
        ttk.Radiobutton(
            output_row, text="Щёлкнуть по полю", variable=self.output_mode, value="click"
        ).pack(side="left", padx=8)

        target_row = ttk.Frame(frame)
        target_row.pack(fill="x", pady=(3, 0))
        ttk.Button(
            target_row, text="Выбрать окно", command=self._select_target_window
        ).pack(side="left")
        ttk.Button(
            target_row, text="Поставить курсор", command=self._select_caret_target
        ).pack(side="left", padx=8)
        ttk.Button(
            target_row, text="Вставить из буфера", command=self._paste_to_window
        ).pack(side="left", padx=8)
        ttk.Label(target_row, textvariable=self.target_label).pack(side="left", padx=8, fill="x", expand=True)

        settings = ttk.Frame(frame)
        settings.pack(fill="x", pady=10)
        ttk.Label(settings, text="Задержка между символами, мс:").pack(side="left")
        ttk.Spinbox(settings, from_=0, to=1000, increment=1, width=7, textvariable=self.delay_ms).pack(side="left", padx=8)
        ttk.Checkbutton(
            settings,
            text="Нажать NumLock при OFF — запуск / при ON — стоп",
            variable=self.numlock_enabled,
            command=self._toggle_numlock_hotkey,
        ).pack(side="left", padx=(16, 0))

        window_options = ttk.Frame(frame)
        window_options.pack(fill="x", pady=(0, 8))
        ttk.Checkbutton(
            window_options,
            text="Сворачивать в трей при закрытии окна",
            variable=self.minimize_to_tray,
            command=self._save_settings,
        ).pack(side="left")
        ttk.Checkbutton(
            window_options,
            text="Запускать программу свёрнутой",
            variable=self.start_minimized,
            command=self._save_settings,
        ).pack(side="left", padx=(14, 0))
        ttk.Checkbutton(
            window_options,
            text="Сворачивать при выборе окна/курсора",
            variable=self.minimize_on_select,
            command=self._save_settings,
        ).pack(side="left", padx=(14, 0))
        ttk.Checkbutton(
            window_options,
            text="Агрессивный фокус (для VMware+RDP)",
            variable=self.aggressive_focus,
            command=self._save_settings,
        ).pack(side="left", padx=(14, 0))

        ttk.Separator(frame).pack(fill="x", pady=(0, 8))

        logging_frame = ttk.LabelFrame(frame, text="Логирование")
        logging_frame.pack(fill="x", pady=(0, 8))
        logging_first_row = ttk.Frame(logging_frame)
        logging_first_row.pack(fill="x", pady=4)
        ttk.Checkbutton(
            logging_first_row,
            text="Включить логирование",
            variable=self.logging_enabled,
            command=self._toggle_logging,
        ).pack(side="left", padx=8)
        ttk.Button(
            logging_first_row,
            text="Включить все уровни",
            command=self._enable_all_log_levels,
        ).pack(side="left", padx=4)
        ttk.Button(
            logging_first_row,
            text="Отключить все уровни",
            command=self._disable_all_log_levels,
        ).pack(side="left", padx=4)

        logging_levels_row = ttk.Frame(logging_frame)
        logging_levels_row.pack(fill="x", pady=4)
        for level_name, var in self.log_levels.items():
            ttk.Checkbutton(
                logging_levels_row,
                text=level_name,
                variable=var,
                command=lambda name=level_name: self._toggle_log_level(name),
            ).pack(side="left", padx=4)

        ttk.Separator(frame).pack(fill="x", pady=(0, 8))
        indicator_row = ttk.Frame(frame)
        indicator_row.pack(fill="x", pady=(0, 5))
        self.indicator_canvas = tk.Canvas(
            indicator_row, width=20, height=20, highlightthickness=0, background=self.root.cget("background")
        )
        self.indicator_canvas.pack(side="left", padx=(0, 6))
        self.indicator_dot = self.indicator_canvas.create_oval(3, 3, 17, 17, fill="#808080", outline="")
        ttk.Label(indicator_row, textvariable=self.indicator_text, font=("Segoe UI", 10, "bold")).pack(side="left")

        ttk.Label(frame, textvariable=self.status, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Label(
            frame,
            text="Старт: Ctrl+Shift+C    Остановка: Ctrl+Shift+X    NumLock (если разрешён): при OFF — запуск / при ON — стоп",
        ).pack(anchor="w", pady=(4, 0))
        self._set_input_mode()

    def _set_indicator(self, state: str, label: str) -> None:
        colors = {
            "idle": "#808080",
            "selecting": "#2878d0",
            "preparing": "#d99b00",
            "running": "#159447",
            "stopping": "#d97706",
            "stopped": "#808080",
            "finished": "#159447",
            "error": "#c62828",
        }
        self.indicator_canvas.itemconfigure(self.indicator_dot, fill=colors.get(state, colors["idle"]))
        self.indicator_text.set(label)
        icon_state = "running" if state in ("running", "finished") else "stopped" if state in (
            "preparing", "stopping", "stopped", "finished", "error"
        ) else "idle"
        icon = self._window_icons.get(icon_state)
        if icon is not None:
            try:
                self.root.iconphoto(True, icon)
            except tk.TclError:
                pass
        self._update_tray_icon(icon_state)

    def _init_tray(self) -> None:
        self._tray_hicons: dict[str, int] = {}
        for state, filename in (("idle", "icon.ico"), ("running", "icon-running.png"), ("stopped", "icon-stopped.png")):
            path = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / filename
            if path.is_file():
                hicon = user32.LoadImageW(None, str(path), IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
                if hicon:
                    self._tray_hicons[state] = int(hicon)
        if "idle" not in self._tray_hicons:
            self._tray_hicons["idle"] = int(user32.LoadImageW(None, None, IMAGE_ICON, 0, 0, 0) or 0)
        self._tray_data = NOTIFYICONDATAW()
        self._tray_data.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        self._tray_data.hWnd = self.root.winfo_id()
        self._tray_data.uID = 1
        self._tray_data.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        self._tray_data.uCallbackMessage = WM_TRAY_CALLBACK
        self._tray_data.hIcon = self._tray_hicons.get("idle", 0)
        self._tray_data.szTip = "Typer"
        self._tray_added = False
        self.root.bind("<Map>", self._on_map)
        self.root.bind("<Destroy>", self._on_destroy)
        # Shell tray callbacks are handled by the root window procedure.
        self._install_tray_message_handler()

    def _post_tray(self, command: str) -> None:
        self.events.put(f"tray:{command}")

    def _update_tray_icon(self, state: str) -> None:
        hicon = self._tray_hicons.get(state)
        if self._tray_added and hicon:
            self._tray_data.hIcon = hicon
            shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(self._tray_data))

    def _install_tray_message_handler(self) -> None:
        self._original_wndproc = None
        self._wndproc_callback = None
        try:
            get_wndproc = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
            set_wndproc = user32.SetWindowLongPtrW
            set_wndproc.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
            set_wndproc.restype = ctypes.c_void_p
            call_wndproc = user32.CallWindowProcW
            call_wndproc.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
            call_wndproc.restype = ctypes.c_ssize_t
            self._call_wndproc = call_wndproc
            self._wndproc_callback = get_wndproc(self._tray_wndproc)
            self._original_wndproc = set_wndproc(self.root.winfo_id(), -4, ctypes.cast(self._wndproc_callback, ctypes.c_void_p))
        except (AttributeError, OSError):
            self._original_wndproc = None

    def _tray_wndproc(self, hwnd: int, message: int, wparam: int, lparam: int) -> int:
        if message == WM_TRAY_CALLBACK:
            if lparam == WM_RBUTTONUP:
                self.root.after(0, self._show_tray_menu)
            elif lparam == WM_LBUTTONDBLCLK:
                self.root.after(0, self._show_window)
            return 0
        if self._original_wndproc:
            return self._call_wndproc(self._original_wndproc, hwnd, message, wparam, lparam)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    def _show_tray_menu(self) -> None:
        menu = user32.CreatePopupMenu()
        if not menu:
            return
        user32.AppendMenuW(menu, MF_STRING, 1, "Открыть программу")
        user32.AppendMenuW(menu, MF_STRING, 2, "Старт")
        user32.AppendMenuW(menu, MF_STRING, 3, "Стоп")
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        user32.AppendMenuW(menu, MF_STRING, 4, "Закрыть программу")
        point = POINT()
        user32.GetCursorPos(ctypes.byref(point))
        user32.SetForegroundWindow(self.root.winfo_id())
        command = user32.TrackPopupMenu(menu, TPM_LEFTALIGN | TPM_BOTTOMALIGN | TPM_RETURNCMD, point.x, point.y, 0, self.root.winfo_id(), None)
        user32.DestroyMenu(menu)
        if command in (1, 2, 3, 4):
            self._post_tray({1: "open", 2: "start", 3: "stop", 4: "close"}[command])

    def _on_map(self, _event: tk.Event) -> None:
        if not self._tray_added:
            self._tray_added = bool(shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self._tray_data)))

    def _on_destroy(self, _event: tk.Event) -> None:
        if self.root.winfo_exists() and self._original_wndproc:
            user32.SetWindowLongPtrW(self.root.winfo_id(), -4, self._original_wndproc)

    def _toggle_logging(self) -> None:
        self.logger.set_enabled(self.logging_enabled.get())
        self._save_settings()
        status = "включено" if self.logging_enabled.get() else "отключено"
        self.logger.info(f"Логирование {status}")

    def _enable_all_log_levels(self) -> None:
        self.logger.set_all_levels(True)
        for var in self.log_levels.values():
            var.set(True)
        self._save_settings()
        self.logger.info("Все уровни логирования включены")

    def _disable_all_log_levels(self) -> None:
        self.logger.set_all_levels(False)
        for var in self.log_levels.values():
            var.set(False)
        self._save_settings()
        self.logger.info("Все уровни логирования отключены")

    def _toggle_log_level(self, level_name: str) -> None:
        enabled = self.log_levels[level_name].get()
        self.logger.set_level_enabled(level_name, enabled)
        self._save_settings()
        status = "включен" if enabled else "отключен"
        self.logger.info(f"Уровень логирования {level_name} {status}")

    @staticmethod
    def _load_settings() -> dict[str, bool]:
        settings_path = Path.home() / "AppData" / "Roaming" / "Typer" / "settings.ini"
        settings: dict[str, bool] = {}
        try:
            for line in settings_path.read_text(encoding="utf-8").splitlines():
                key, separator, value = line.partition("=")
                if separator and key in (
                    "minimize_to_tray", "start_minimized", "minimize_on_select", "aggressive_focus",
                    "logging_enabled", "log_debug", "log_info", "log_warning",
                    "log_error", "log_critical", "log_trace", "log_verbose"
                ):
                    settings[key] = value.strip() == "1"
        except OSError:
            pass
        return settings

    def _save_settings(self) -> None:
        settings_path = Path.home() / "AppData" / "Roaming" / "Typer" / "settings.ini"
        try:
            settings_path.parent.mkdir(parents=True, exist_ok=True)
            settings_path.write_text(
                f"minimize_to_tray={int(self.minimize_to_tray.get())}\n"
                f"start_minimized={int(self.start_minimized.get())}\n"
                f"minimize_on_select={int(self.minimize_on_select.get())}\n"
                f"aggressive_focus={int(self.aggressive_focus.get())}\n"
                f"logging_enabled={int(self.logging_enabled.get())}\n"
                f"log_debug={int(self.log_levels['DEBUG'].get())}\n"
                f"log_info={int(self.log_levels['INFO'].get())}\n"
                f"log_warning={int(self.log_levels['WARNING'].get())}\n"
                f"log_error={int(self.log_levels['ERROR'].get())}\n"
                f"log_critical={int(self.log_levels['CRITICAL'].get())}\n"
                f"log_trace={int(self.log_levels['TRACE'].get())}\n"
                f"log_verbose={int(self.log_levels['VERBOSE'].get())}\n",
                encoding="utf-8",
            )
        except OSError:
            pass

    def _minimize(self) -> None:
        if self._tray_added:
            self.root.withdraw()
        else:
            self.root.iconify()

    def _on_unmap(self, _event: tk.Event) -> None:
        if self.root.state() == "iconic" and self.minimize_to_tray.get() and self._tray_added:
            self.root.after_idle(self.root.withdraw)

    def _show_window(self) -> None:
        self.root.deiconify()
        self.root.state("normal")
        self.root.lift()
        self.root.focus_force()

    def _tray_start(self) -> None:
        foreground_hwnd = int(user32.GetForegroundWindow() or 0)
        self._start_typing(foreground_hwnd)

    def _set_input_mode(self) -> None:
        if self.previous_input_mode == "text" and hasattr(self, "source_editor"):
            self.pasted_text = self.source_editor.get("1.0", "end-1c")
        self.previous_input_mode = self.input_mode.get()
        if self.input_mode.get() == "text":
            self.source_editor.configure(state="normal")
            self.source_editor.delete("1.0", "end")
            self.source_editor.insert("1.0", self.pasted_text)
            self.status.set("Вставьте или введите текст в поле выше.")
        else:
            self.source_editor.configure(state="normal")
            self.source_editor.delete("1.0", "end")
            self.source_editor.insert("1.0", self.loaded_text)
            self.source_editor.configure(state="disabled")
            if self.loaded_text:
                self.status.set(f"Готово: {len(self.loaded_text)} символов. Выберите окно для ввода.")

    def _toggle_numlock_hotkey(self) -> None:
        if not self.hotkeys.set_numlock_enabled(self.numlock_enabled.get()):
            self.numlock_enabled.set(False)
            self.status.set("Горячая клавиша NumLock недоступна.")
            return
        state = "разрешено" if self.numlock_enabled.get() else "запрещено"
        self.status.set(f"Управление через NumLock {state}.")

    def _select_target_window(self) -> None:
        self._begin_target_selection("selected")

    def _select_caret_target(self) -> None:
        self._begin_target_selection("click")

    def _paste_to_window(self) -> None:
        self._begin_target_selection("paste")

    def _paste_from_clipboard(self, hwnd: int) -> None:
        if self.input_mode.get() == "file":
            text_to_paste = self.loaded_text
        else:
            text_to_paste = self.source_editor.get("1.0", "end-1c")

        if not text_to_paste:
            self.logger.warning("No text to paste")
            self.status.set("Нет текста для вставки.")
            return

        self.logger.info(f"Pasting {len(text_to_paste)} characters from internal source")
        self._type_text_to_window(hwnd, text_to_paste)

    def _type_text_to_window(self, hwnd: int, text: str) -> None:
        if not user32.IsWindow(hwnd):
            self.logger.error(f"Invalid window: {hwnd}")
            return

        if self.aggressive_focus.get():
            force_window_focus(hwnd)
        else:
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)

        time.sleep(0.1)

        # M4: проверяем, что фокус действительно перешёл к целевому окну.
        if int(user32.GetForegroundWindow()) != int(hwnd):
            self.logger.warning(f"Failed to bring window {hwnd} into foreground; typing may land elsewhere")
            self.status.set("Не удалось перевести окно на передний план — ввод может попасть не туда.")

        keyboard_layout = user32.GetKeyboardLayout(user32.GetWindowThreadProcessId(hwnd, None))

        try:  # M3: парсинг задержки без необработанных исключений
            delay = max(0.0, float(self.delay_ms.get().replace(",", ".")) / 1000.0)
        except ValueError:
            self.logger.warning(f"Invalid delay value {self.delay_ms.get()!r}; using 0")
            delay = 0.0

        self.logger.info(f"Typing {len(text)} characters to window {hwnd}")
        pending: list[KEYBDINPUT] = []
        for character in text:
            if self.stop_event.is_set():
                break
            inputs = build_char_inputs(character, keyboard_layout)
            if len(pending) + len(inputs) > SEND_INPUT_BATCH_LIMIT:
                _send_keyboard_inputs(pending)
                pending = []
            pending.extend(inputs)
            # H5: ожидание по событию — Stop отрабатывает мгновенно.
            self.stop_event.wait(delay)
        if pending and not self.stop_event.is_set():
            _send_keyboard_inputs(pending)

        self.logger.info("Paste completed")
        self.status.set("Вставка завершена.")

    def _begin_target_selection(self, mode: str) -> None:
        if self.selecting_window:
            return
        self.output_mode.set(mode)
        self.selecting_window = True
        self.waiting_for_mouse_release = True
        self.selection_deadline = time.monotonic() + 15
        if mode == "click":
            self.status.set("Щёлкните именно в поле ввода в течение 15 секунд; щелчок будет передан приложению.")
            self._set_indicator("selecting", "Выберите место курсора")
        elif mode == "paste":
            self.status.set("Щёлкните по окну/полю для вставки из буфера в течение 15 секунд.")
            self._set_indicator("selecting", "Выберите место для вставки")
        else:
            self.status.set("Щёлкните по окну в течение 15 секунд; щелчок будет передан приложению.")
            self._set_indicator("selecting", "Выберите окно")
        if self.minimize_on_select.get():
            self.root.iconify()
        self.root.after(50, self._poll_target_selection)

    def _poll_target_selection(self) -> None:
        if not self.selecting_window:
            return
        if time.monotonic() >= self.selection_deadline:
            self.selecting_window = False
            self.root.deiconify()
            self.status.set("Выбор окна отменён по тайм-ауту.")
            self._set_indicator("idle", "Ожидание")
            return

        mouse_down = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)
        if self.waiting_for_mouse_release:
            if not mouse_down:
                self.waiting_for_mouse_release = False
            self.root.after(50, self._poll_target_selection)
            return

        if mouse_down:
            point = POINT()
            if user32.GetCursorPos(ctypes.byref(point)):
                hwnd = user32.GetAncestor(user32.WindowFromPoint(point), GA_ROOT)
                if hwnd and int(hwnd) != int(self.root.winfo_id()):
                    self.target_hwnd = int(hwnd)
                    length = user32.GetWindowTextLengthW(hwnd)
                    title_buffer = ctypes.create_unicode_buffer(max(length + 1, 2))
                    user32.GetWindowTextW(hwnd, title_buffer, len(title_buffer))
                    self.target_window_title = title_buffer.value or "Окно без заголовка"
                    self.target_label.set(f"Целевое окно: {self.target_window_title}")
                    self.root.title(f"Typer — выбрано: {self.target_window_title}")
                    self.selecting_window = False

                    if self.output_mode.get() == "paste":
                        self.root.deiconify()
                        self._paste_from_clipboard(hwnd)
                        mode_label = "Вставка выполнена"
                    else:
                        mode_label = "Поле выбрано" if self.output_mode.get() == "click" else "Окно выбрано"
                    self._set_indicator("idle", mode_label)
                    return

        self.root.after(50, self._poll_target_selection)

    def _choose_file(self) -> None:
        selected = filedialog.askopenfilename(title="Выберите текстовый файл", filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")])
        if not selected:
            return

        path = Path(selected)
        self.logger.info(f"Выбран файл: {path}")
        try:
            data = path.read_bytes()
        except OSError as exc:
            self.logger.error(f"Ошибка чтения файла {path}: {exc}")
            messagebox.showerror("Ошибка чтения файла", f"Не удалось прочитать файл:\n{exc}")
            return
        for encoding in ("utf-8-sig", "utf-16", "cp1251"):
            try:
                self.loaded_text = data.decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
                self.logger.info(f"Файл {path} успешно декодирован как {encoding}, {len(self.loaded_text)} символов")
                break
            except UnicodeDecodeError:
                continue
        else:
            self.logger.error(f"Не удалось определить кодировку файла {path}")
            messagebox.showerror("Ошибка", "Не удалось определить кодировку файла.")
            return

        self.file_path.set(str(path))
        self.input_mode.set("file")
        self._set_input_mode()
        self.status.set(f"Готово: {len(self.loaded_text)} символов. Выберите окно для ввода.")

    def _process_events(self) -> None:
        try:
            while True:
                event = self.events.get_nowait()
                if event.startswith("tray:"):
                    command = event.split(":", 1)[1]
                    if command == "open":
                        self._show_window()
                    elif command == "start":
                        self._tray_start()
                    elif command == "stop":
                        self._stop_typing()
                    elif command == "close":
                        self._close(force=True)
                elif event.startswith("start:"):
                    try:
                        foreground_hwnd = int(event.split(":", 1)[1])
                    except ValueError:
                        foreground_hwnd = 0
                    self._start_typing(foreground_hwnd)
                elif event == "stop":
                    self._stop_typing()
                elif event == "numlock_error":
                    self.numlock_enabled.set(False)
                    self.status.set("Не удалось зарегистрировать NumLock как горячую клавишу.")
                    self._set_indicator("error", "NumLock недоступен")
                    messagebox.showerror(
                        "NumLock недоступен",
                        "Windows не разрешила использовать NumLock как горячую клавишу. "
                        "Закройте программу, которая использует эту клавишу, или отключите опцию.",
                    )
                elif event == "target_error":
                    self.status.set("Не удалось активировать выбранное окно. Выберите его снова кнопкой Select.")
                    self._set_indicator("error", "Ошибка выбора поля/окна")
                elif event.startswith("hotkey_error:"):
                    _, hotkey_id, error_code = event.split(":", 2)
                    hotkey_name = "Ctrl+Shift+C" if hotkey_id == str(HOTKEY_START) else "Ctrl+Shift+X"
                    messagebox.showerror(
                        "Горячая клавиша занята",
                        f"Не удалось зарегистрировать {hotkey_name} (код Windows: {error_code}). "
                        "Закройте программу, которая использует это сочетание, и перезапустите Typer.",
                    )
                    self._set_indicator("error", "Горячая клавиша недоступна")
                elif event.startswith("progress:"):
                    done, total = event.split(":", 1)[1].split("/")
                    self.status.set(f"Печать: {done} из {total} символов. Ctrl+Shift+X — остановить.")
                elif event == "started":
                    self._set_indicator("running", "Идёт набор текста")
                elif event == "finished":
                    self.status.set("Готово: текст напечатан полностью.")
                    self._set_indicator("finished", "Набор завершён")
                elif event == "stopped":
                    self.status.set("Печать остановлена.")
                    self._set_indicator("stopped", "Набор остановлен")
                elif event.startswith("error:"):
                    self.status.set("Ошибка при вводе.")
                    self._set_indicator("error", "Ошибка ввода")
                    messagebox.showerror("Ошибка ввода", event.split(":", 1)[1])
        except queue.Empty:
            pass
        self.root.after(60, self._process_events)

    def _start_typing(self, foreground_hwnd: int) -> None:
        numlock_trigger_enabled = self.numlock_enabled.get()
        self.logger.info(f"Запуск печати, режим вывода: {self.output_mode.get()}")
        if self.input_mode.get() == "text":
            text_to_type = self.source_editor.get("1.0", "end-1c")
            self.pasted_text = text_to_type
        else:
            text_to_type = self.loaded_text
        if not text_to_type:
            message = "Сначала вставьте текст в поле выше." if self.input_mode.get() == "text" else "Сначала выберите непустой TXT-файл."
            self.status.set(message)
            self.logger.warning("Попытка запуска без текста")
            return
        if self.worker and self.worker.is_alive():
            self.logger.warning("Попытка запуска при уже работающем worker")
            return

        if self.output_mode.get() in ("selected", "click"):
            target_hwnd = self.target_hwnd
            if target_hwnd is None:
                message = "Сначала выберите поле кнопкой «Поставить курсор»." if self.output_mode.get() == "click" else "Сначала выберите целевое окно."
                self.status.set(message)
                self._set_indicator("error", "Цель не выбрана")
                self.logger.warning(f"Целевое окно не выбрано для режима {self.output_mode.get()}")
                return
        else:
            target_hwnd = foreground_hwnd
            if not target_hwnd or target_hwnd == int(self.root.winfo_id()):
                self.status.set("Перейдите в нужное поле, установите курсор и нажмите горячую клавишу.")
                self.logger.warning("Некорректное целевое окно")
                return
        try:
            delay = max(0.0, float(self.delay_ms.get().replace(",", ".")) / 1000.0)
        except ValueError:
            self.status.set("Укажите корректную задержку в миллисекундах.")
            self.logger.error("Некорректная задержка")
            return

        self.logger.info(f"Параметры печати: длина={len(text_to_type)}, задержка={delay}s, hwnd={target_hwnd}")
        self.stop_event.clear()
        self._set_indicator("preparing", "Подготовка ввода")
        self.worker = threading.Thread(
            target=self._type_text,
            args=(delay, text_to_type, target_hwnd, numlock_trigger_enabled),
            daemon=True,
        )
        self.worker.start()

    def _type_text(
        self, delay: float, text: str, target_hwnd: int | None, wait_for_numlock_release: bool
    ) -> None:
        try:
            keyboard_layout = 0
            if target_hwnd is not None:
                if not user32.IsWindow(target_hwnd) or not user32.IsWindowVisible(target_hwnd):
                    self.events.put("target_error")
                    return

                if self.aggressive_focus.get():
                    self.logger.info("Using aggressive focus mode")
                    if not force_window_focus(target_hwnd):
                        self.logger.warning("Aggressive focus failed, falling back to standard")
                        user32.ShowWindow(target_hwnd, SW_RESTORE)
                        user32.SetForegroundWindow(target_hwnd)
                else:
                    user32.ShowWindow(target_hwnd, SW_RESTORE)
                    user32.SetForegroundWindow(target_hwnd)

                focus_deadline = time.monotonic() + 1.0
                while user32.GetForegroundWindow() != target_hwnd and time.monotonic() < focus_deadline:
                    if self.stop_event.is_set():
                        self.events.put("stopped")
                        return
                    time.sleep(0.02)
                if user32.GetForegroundWindow() != target_hwnd:
                    self.logger.error(f"Failed to set foreground window: {target_hwnd}")
                    self.events.put("target_error")
                    return
                target_thread_id = user32.GetWindowThreadProcessId(target_hwnd, None)
                keyboard_layout = user32.GetKeyboardLayout(target_thread_id)

            # Дождаться отпускания клавиш запуска, чтобы не печатать символ хоткея.
            while (
                user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
                or user32.GetAsyncKeyState(VK_SHIFT) & 0x8000
                or (wait_for_numlock_release and user32.GetAsyncKeyState(VK_NUMLOCK) & 0x8000)
            ):
                if self.stop_event.is_set():
                    self.events.put("stopped")
                    return
                time.sleep(0.01)

            self.events.put("started")
            total = len(text)
            self.logger.info(f"Starting typing with delay: {delay}s, aggressive focus: {self.aggressive_focus.get()}")
            if delay == 0.0:
                # H1: батчевая отправка — накапливаем до SEND_INPUT_BATCH_LIMIT событий на вызов SendInput.
                pending: list[KEYBDINPUT] = []
                for index, character in enumerate(text, start=1):
                    if self.stop_event.is_set():
                        self.events.put("stopped")
                        return
                    inputs = build_char_inputs(character, keyboard_layout)
                    if len(pending) + len(inputs) > SEND_INPUT_BATCH_LIMIT:
                        _send_keyboard_inputs(pending)
                        pending = []
                    pending.extend(inputs)
                    if index == 1 or index % 25 == 0:
                        self.events.put(f"progress:{index}/{total}")
                if pending:
                    _send_keyboard_inputs(pending)
            else:
                for index, character in enumerate(text, start=1):
                    if self.stop_event.is_set():
                        self.events.put("stopped")
                        return
                    _send_inputs_batched(build_char_inputs(character, keyboard_layout))
                    if index == 1 or index % 25 == 0:
                        self.events.put(f"progress:{index}/{total}")
                    # H5: ожидание по событию — Stop отрабатывает мгновенно.
                    self.stop_event.wait(delay)
            self.events.put("finished")
        except Exception as exc:
            self.events.put(f"error:{exc}")

    def _stop_typing(self) -> None:
        self.logger.info("Остановка печати")
        self.stop_event.set()
        if self.worker and self.worker.is_alive():
            self._set_indicator("stopping", "Останавливаю набор")
        else:
            self._set_indicator("stopped", "Набор остановлен")

    def _close(self, force: bool = False) -> None:
        if not force and self.minimize_to_tray.get() and self._tray_added:
            self.root.withdraw()
            return
        self._save_settings()
        self.stop_event.set()
        self.hotkeys.close()
        if self._tray_added:
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self._tray_data))
            self._tray_added = False
        self.root.after(50, self._finish_close)

    def _finish_close(self) -> None:
        if self.worker and self.worker.is_alive():
            self.root.after(50, self._finish_close)
            return
        for hicon in self._tray_hicons.values():
            if hicon:
                user32.DestroyIcon(hicon)
        self.root.destroy()


def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    error_log_name = f"Typer_{VERSION}_ERROR_{timestamp}.log"
    error_log_path = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "logs" / error_log_name

    try:
        error_log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(error_log_path, "w", encoding="utf-8") as f:
            f.write(f"Typer v{VERSION} - Unhandled Exception\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Error Log: {error_log_path}\n")
            f.write("=" * 80 + "\n\n")
            import traceback
            f.write("".join(traceback.format_exception(exc_type, exc_value, exc_traceback)))
    except Exception as e:
        print(f"Failed to write error log: {e}", file=sys.stderr)

    sys.__excepthook__(exc_type, exc_value, exc_traceback)


def main() -> None:
    sys.excepthook = handle_exception

    root = tk.Tk()
    try:
        ttk.Style(root).theme_use("vista")
    except tk.TclError:
        pass
    try:
        app = TyperApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
