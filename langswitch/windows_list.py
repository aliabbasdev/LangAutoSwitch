"""Helper utilities for listing currently open windows (to make picking an app easier in the UI)."""
import ctypes
from ctypes import wintypes
import psutil

user32 = ctypes.WinDLL("user32", use_last_error=True)

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def list_open_apps() -> list[tuple[str, str]]:
    """Returns a list of (process_name.exe, window_title) for every currently visible open window."""
    results: list[tuple[str, str]] = []
    seen: set[str] = set()

    def callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value

        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        try:
            proc_name = psutil.Process(pid.value).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return True

        if proc_name.lower() in seen:
            return True
        seen.add(proc_name.lower())
        results.append((proc_name, title))
        return True

    user32.EnumWindows(WNDENUMPROC(callback), 0)
    return results
