# LangAutoSwitch

A small open-source Windows utility (Python) that watches the currently
active application and automatically switches your keyboard input language
based on a rule you set — e.g. Arabic for WhatsApp, English for VS Code —
without ever touching Win+Space manually.

## How it works

1. **Watching the active window**: a background thread (`WindowWatcher`)
   checks every 300ms which app is currently in the foreground.
2. **Applying the rule**: if a saved rule matches that process, it posts a
   `WM_INPUTLANGCHANGEREQUEST` message to the window to switch its input
   language automatically.
3. **Settings**: a simple Tkinter window (a table: process + language)
   reachable from a system tray icon.
4. **Autostart**: a settings option to enable/disable launching the app
   automatically at Windows startup (via the `Run` key in the registry, no
   admin rights required).

## Project structure

```
lang-switcher/
├── main.py                 # entry point
├── requirements.txt
├── langswitch/
│   ├── config.py            # load/save rules (JSON in %APPDATA%)
│   ├── keyboard.py          # enumerate/switch keyboard layouts (WinAPI)
│   ├── windows_list.py      # list currently open windows (for easy picking in the UI)
│   ├── watcher.py           # background watcher that applies the rules
│   ├── autostart.py         # enable/disable autostart with Windows
│   ├── gui.py                # settings window (Tkinter)
│   ├── tray.py               # system tray icon (pystray)
│   └── app.py                # wires everything together
```

## Running it (Windows only)

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Once it's running, you'll see a new icon in the system tray — click it to
open the settings window, add a rule (pick an app from the list of open
windows or type its process name manually, then pick a language), and check
"Run automatically at Windows startup" if you want.

## Building a standalone .exe (optional)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name LangAutoSwitch main.py
```

The resulting file will be in the `dist/` folder.

## Ideas for future development

- Use `SetWinEventHook` instead of polling to reduce CPU usage further.
- Support rules based on window title, not just process name — useful for a
  browser with tabs that need different languages.
- Add a proper translation layer for the UI (currently in Arabic) to
  support more languages.

## License

MIT — use it, modify it, and share it however you like.
