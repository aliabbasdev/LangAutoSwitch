"""Handles Windows keyboard layouts: enumerating, naming, and switching.

We use WM_INPUTLANGCHANGEREQUEST instead of ActivateKeyboardLayout because
it lets us request a language change for a specific window/thread, rather
than affecting the whole system.
"""
import ctypes
from ctypes import wintypes
import locale

user32 = ctypes.WinDLL("user32", use_last_error=True)

WM_INPUTLANGCHANGEREQUEST = 0x0050

user32.GetKeyboardLayoutList.argtypes = [ctypes.c_int, ctypes.POINTER(wintypes.HKL)]
user32.GetKeyboardLayoutList.restype = ctypes.c_int

user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL

user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD

user32.GetKeyboardLayout.argtypes = [wintypes.DWORD]
user32.GetKeyboardLayout.restype = wintypes.HKL

user32.GetForegroundWindow.restype = wintypes.HWND


def list_installed_layouts() -> list[tuple[int, str]]:
    """Returns a list of (hkl, friendly_name) for every keyboard layout installed on the machine."""
    count = user32.GetKeyboardLayoutList(0, None)
    if count <= 0:
        return []
    buf = (wintypes.HKL * count)()
    user32.GetKeyboardLayoutList(count, buf)
    layouts = []
    seen = set()
    for hkl in buf:
        hkl_val = int(hkl)
        if hkl_val in seen:
            continue
        seen.add(hkl_val)
        layouts.append((hkl_val, layout_name(hkl_val)))
    return layouts


def layout_name(hkl_val: int) -> str:
    """Tries to translate the layout id into a readable name like ar_SA or en_US."""
    lcid = hkl_val & 0xFFFF
    try:
        name = locale.windows_locale.get(lcid)
    except Exception:
        name = None
    return name or f"0x{lcid:04X}"


def get_foreground_hwnd() -> int:
    return user32.GetForegroundWindow()


def switch_layout(hwnd: int, hkl_val: int) -> None:
    """Requests the given window to change its input (keyboard) language to hkl_val."""
    user32.PostMessageW(hwnd, WM_INPUTLANGCHANGEREQUEST, 0, hkl_val)
