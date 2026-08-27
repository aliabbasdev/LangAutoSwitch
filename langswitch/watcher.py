"""Watches the active (foreground) window and auto-switches the language per the saved rules.

We use simple polling every 300ms instead of a WinEventHook to keep the
code simpler and easier to maintain; the performance difference is
negligible for this kind of app.
"""
import ctypes
from ctypes import wintypes
import threading
import time

import psutil

from . import config as cfg
from . import keyboard


class WindowWatcher(threading.Thread):
    def __init__(self, poll_interval: float = 0.3):
        super().__init__(daemon=True)
        self.poll_interval = poll_interval
        self._stop_event = threading.Event()
        self._last_process: str | None = None

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            try:
                self._check_once()
            except Exception:
                # a transient error shouldn't kill the whole watcher service
                pass
            time.sleep(self.poll_interval)

    def _check_once(self) -> None:
        hwnd = keyboard.get_foreground_hwnd()
        if not hwnd:
            return

        process_name = self._get_process_name(hwnd)
        if not process_name or process_name == self._last_process:
            return
        self._last_process = process_name

        config = cfg.load_config()
        rule = cfg.get_rule_for_process(config, process_name)
        if rule:
            keyboard.switch_layout(hwnd, rule["hkl"])

    @staticmethod
    def _get_process_name(hwnd: int) -> str | None:
        pid = wintypes.DWORD()
        keyboard.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return None
        try:
            return psutil.Process(pid.value).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None
