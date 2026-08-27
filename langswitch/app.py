"""Wires together all the app's components: the watcher, tray icon, and settings window."""
import threading
import tkinter as tk

from . import config as cfg
from . import tray
from .gui import SettingsWindow
from .watcher import WindowWatcher


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()  # hide the empty root window; app stays running in the background

        cfg.load_config()  # make sure a config file exists

        self.watcher = WindowWatcher()
        self.watcher.start()

        self.settings_window: SettingsWindow | None = None
        self.icon = tray.build_tray_icon(self.open_settings, self.quit)

    def open_settings(self) -> None:
        def show():
            if self.settings_window and self.settings_window.winfo_exists():
                self.settings_window.lift()
                return
            self.settings_window = SettingsWindow(self.root, on_close=self._on_settings_closed)

        self.root.after(0, show)

    def _on_settings_closed(self) -> None:
        self.settings_window = None

    def quit(self) -> None:
        self.watcher.stop()
        self.icon.stop()
        self.root.after(0, self.root.destroy)

    def run(self) -> None:
        threading.Thread(target=self.icon.run, daemon=True).start()
        self.root.mainloop()


def main() -> None:
    App().run()
