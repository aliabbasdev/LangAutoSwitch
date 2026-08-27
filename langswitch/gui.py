"""The settings GUI window: a card-based layout with a rules table, add/remove, and autostart."""
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import ImageTk

from . import autostart
from . import config as cfg
from . import keyboard
from . import theme
from . import tray
from . import windows_list


def _configure_style(widget: tk.Misc) -> None:
    """Sets up a custom ttk theme so widgets (Treeview, Combobox) match our color palette.

    'clam' is used as the base theme because, unlike the native Windows theme,
    it actually respects custom colors/fonts for things like the Treeview.
    """
    style = ttk.Style(widget)
    style.theme_use("clam")

    style.configure(
        "App.Treeview",
        background=theme.CARD_BG,
        fieldbackground=theme.CARD_BG,
        foreground=theme.TEXT,
        rowheight=32,
        font=theme.FONT_BODY,
        borderwidth=0,
    )
    style.configure(
        "App.Treeview.Heading",
        background=theme.PRIMARY_LIGHT,
        foreground=theme.PRIMARY,
        font=theme.FONT_BODY_BOLD,
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "App.Treeview",
        background=[("selected", theme.ROW_SELECTED)],
        foreground=[("selected", theme.TEXT)],
    )
    style.map("App.Treeview.Heading", background=[("active", theme.PRIMARY_LIGHT)])

    style.configure("App.TCombobox", font=theme.FONT_BODY, padding=4)


def _make_button(parent, text, command, bg, hover_bg, fg="white"):
    """A flat, colored button with a hover effect, since plain ttk buttons ignore custom colors."""
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=hover_bg,
        activeforeground=fg,
        font=theme.FONT_BUTTON,
        bd=0,
        relief="flat",
        padx=16,
        pady=8,
        cursor="hand2",
    )
    btn.bind("<Enter>", lambda _e: btn.config(bg=hover_bg))
    btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
    return btn


class SettingsWindow(tk.Toplevel):
    def __init__(self, master, on_close=None):
        super().__init__(master)
        self.title("LangAutoSwitch")
        self.configure(bg=theme.BG)
        self.geometry("560x650")
        self.minsize(560, 650)
        self.resizable(False, False)
        self.on_close = on_close
        self.protocol("WM_DELETE_WINDOW", self._close)

        _configure_style(self)
        self._icon_img = ImageTk.PhotoImage(tray._generate_icon_image())
        self.iconphoto(False, self._icon_img)

        self.config_data = cfg.load_config()

        self._build_header()
        self._build_table_card()
        self._build_footer()

        self._refresh_table()

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=theme.BG)
        header.pack(fill="x", padx=24, pady=(20, 10))

        tk.Label(
            header,
            text="Automatic language switching",
            font=theme.FONT_TITLE,
            bg=theme.BG,
            fg=theme.TEXT,
        ).pack(anchor="e")

        tk.Label(
            header,
            text="Select the appropriate keyboard language for each program, and it will switch automatically.",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG,
            fg=theme.MUTED,
        ).pack(anchor="e", pady=(2, 0))

    def _build_table_card(self) -> None:
        card = tk.Frame(self, bg=theme.CARD_BG, highlightbackground=theme.BORDER, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=24, pady=10)

        inner = tk.Frame(card, bg=theme.CARD_BG)
        inner.pack(fill="both", expand=True, padx=16, pady=16)

        columns = ("process", "label")
        self.tree = ttk.Treeview(
            inner, columns=columns, show="headings", height=9, style="App.Treeview"
        )
        self.tree.heading("process", text="Program")
        self.tree.heading("label", text="Language")
        self.tree.column("process", width=300, anchor="e")
        self.tree.column("label", width=180, anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.tag_configure("odd", background=theme.ROW_ODD)
        self.tree.tag_configure("even", background=theme.ROW_EVEN)

        self.empty_hint = tk.Label(
            inner,
            text='No rules yet, click add a rule to start',
            font=theme.FONT_BODY,
            bg=theme.CARD_BG,
            fg=theme.MUTED,
        )

        btn_row = tk.Frame(card, bg=theme.CARD_BG)
        btn_row.pack(fill="x", padx=16, pady=(0, 16))

        add_btn = _make_button(
            btn_row, "Add a rule", self._open_add_dialog, theme.PRIMARY, theme.PRIMARY_HOVER
        )
        add_btn.pack(side="right")

        remove_btn = _make_button(
            btn_row, "Delete selected item", self._remove_selected, theme.DANGER, theme.DANGER_HOVER
        )
        remove_btn.pack(side="right", padx=(0, 10))

    def _build_footer(self) -> None:
        footer = tk.Frame(self, bg=theme.BG)
        footer.pack(fill="x", padx=24, pady=(0, 20))

        self.autostart_var = tk.BooleanVar(value=autostart.is_enabled())
        tk.Checkbutton(
            footer,
            text="Run the program automatically on Windows startup",
            variable=self.autostart_var,
            command=self._toggle_autostart,
            font=theme.FONT_BODY,
            bg=theme.BG,
            fg=theme.TEXT,
            activebackground=theme.BG,
            selectcolor=theme.CARD_BG,
            cursor="hand2",
        ).pack(anchor="e")

    def _refresh_table(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        rules = self.config_data.get("rules", [])
        for i, rule in enumerate(rules):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", values=(rule["process"], rule["label"]), tags=(tag,))

        if rules:
            self.empty_hint.pack_forget()
        else:
            self.empty_hint.pack(pady=30)

    def _remove_selected(self) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        process_name = self.tree.item(selection[0], "values")[0]
        cfg.remove_rule(self.config_data, process_name)
        self._refresh_table()

    def _toggle_autostart(self) -> None:
        if self.autostart_var.get():
            autostart.enable()
        else:
            autostart.disable()

    def _open_add_dialog(self) -> None:
        AddRuleDialog(self, on_add=self._handle_add)

    def _handle_add(self, process_name: str, hkl_val: int, label: str) -> None:
        cfg.add_rule(self.config_data, process_name, hkl_val, label)
        self._refresh_table()

    def _close(self) -> None:
        if self.on_close:
            self.on_close()
        self.destroy()


class AddRuleDialog(tk.Toplevel):
    def __init__(self, master, on_add):
        super().__init__(master)
        self.title("Add a new rule")
        self.configure(bg=theme.BG)
        self.geometry("420x360")
        self.resizable(False, False)
        self.on_add = on_add
        self.transient(master)
        self.grab_set()

        self._build_widgets()
        self._center_over(master)

    def _build_widgets(self) -> None:
        card = tk.Frame(self, bg=theme.CARD_BG, highlightbackground=theme.BORDER, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        inner = tk.Frame(card, bg=theme.CARD_BG)
        inner.pack(fill="both", expand=True, padx=18, pady=18)

        tk.Label(
            inner,
            text="Select a program from the currently open windows.",
            font=theme.FONT_BODY_BOLD,
            bg=theme.CARD_BG,
            fg=theme.TEXT,
        ).pack(anchor="e")

        self.apps = windows_list.list_open_apps()
        app_values = [f"{title}  —  {proc}" for proc, title in self.apps]
        self.app_combo = ttk.Combobox(
            inner, values=app_values, state="readonly", font=theme.FONT_BODY, style="App.TCombobox"
        )
        if app_values:
            self.app_combo.current(0)
        self.app_combo.pack(fill="x", pady=(6, 16), ipady=3)

        tk.Label(
            inner,
            text="Or type the program name manually (example: chrome.exe)",
            font=theme.FONT_BODY_BOLD,
            bg=theme.CARD_BG,
            fg=theme.TEXT,
        ).pack(anchor="e")
        self.manual_entry = tk.Entry(
            inner,
            font=theme.FONT_BODY,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=theme.BORDER,
            highlightcolor=theme.PRIMARY,
        )
        self.manual_entry.pack(fill="x", pady=(6, 16), ipady=4)

        tk.Label(
            inner, text="Required language", font=theme.FONT_BODY_BOLD, bg=theme.CARD_BG, fg=theme.TEXT
        ).pack(anchor="e")
        self.layouts = keyboard.list_installed_layouts()
        layout_values = [name for _, name in self.layouts]
        self.layout_combo = ttk.Combobox(
            inner, values=layout_values, state="readonly", font=theme.FONT_BODY, style="App.TCombobox"
        )
        if layout_values:
            self.layout_combo.current(0)
        self.layout_combo.pack(fill="x", pady=(6, 20), ipady=3)

        btn_row = tk.Frame(inner, bg=theme.CARD_BG)
        btn_row.pack(fill="x")

        save_btn = _make_button(btn_row, "Save", self._save, theme.PRIMARY, theme.PRIMARY_HOVER)
        save_btn.pack(side="right")

        cancel_btn = _make_button(
            btn_row, "Cancel", self.destroy, theme.SECONDARY, theme.SECONDARY_HOVER, fg=theme.TEXT
        )
        cancel_btn.pack(side="right", padx=(0, 10))

    def _center_over(self, master: tk.Misc) -> None:
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _save(self) -> None:
        manual = self.manual_entry.get().strip()
        if manual:
            process_name = manual
        elif self.apps:
            idx = self.app_combo.current()
            process_name = self.apps[idx][0]
        else:
            messagebox.showerror("Error", "You should choose a program.")
            return

        if not self.layouts:
            messagebox.showerror("Error", "Couldn't find any keyboard layouts installed on the device.")
            return

        idx = self.layout_combo.current()
        hkl_val, label = self.layouts[idx]
        self.on_add(process_name, hkl_val, label)
        self.destroy()
