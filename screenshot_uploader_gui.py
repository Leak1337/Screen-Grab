"""Screen Grab desktop application."""

import threading
import webbrowser
from datetime import datetime
from pathlib import Path
from queue import Empty, SimpleQueue
from tkinter import filedialog, messagebox

import customtkinter as ctk
import mss
import mss.tools
import pyperclip

import storage
from uploads import IMAGE_TYPES, PROVIDERS, upload

BACKGROUND = "#0B1018"
SURFACE = "#131D29"
CONTROL = "#223245"
ACCENT = "#54E4B0"
MUTED = "#A5B6CA"
ERROR = "#FF8696"
DELAYS = {"Instant": 0, "2 seconds": 2000, "5 seconds": 5000}
NO_KEY = "No API key"
WITH_KEY = "API key required"
GROUPS = {
    NO_KEY: [name for name, host in PROVIDERS.items() if not host.key_name],
    WITH_KEY: [name for name, host in PROVIDERS.items() if host.key_name],
}


def monitors() -> dict[str, int]:
    options = {"All screens": 0}
    try:
        with mss.MSS() as screen:
            for index in range(1, len(screen.monitors)):
                options[f"Monitor {index}"] = index
    except mss.exception.ScreenShotError:
        pass  # File uploads are still available.
    return options


def capture(index: int) -> bytes:
    with mss.MSS() as screen:
        if index >= len(screen.monitors):
            raise RuntimeError(
                "Display disconnected. Restart to refresh the display list."
            )
        frame = screen.grab(screen.monitors[index])
        return mss.tools.to_png(frame.rgb, frame.size)


def panel(parent):
    frame = ctk.CTkFrame(parent, fg_color=SURFACE, corner_radius=14)
    frame.pack(fill="x", pady=(0, 12))
    return frame


def button(parent, text, command, **options):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        height=34,
        width=70,
        fg_color=CONTROL,
        hover_color="#354D68",
        corner_radius=8,
        **options,
    )


def menu(parent, choices, **options):
    return ctk.CTkOptionMenu(
        parent,
        values=list(choices),
        height=34,
        fg_color=CONTROL,
        button_color="#304860",
        button_hover_color="#415E7D",
        **options,
    )


class ScreenGrab(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BACKGROUND)
        self.title("Screen Grab")
        self.geometry("880x680")
        self.minsize(760, 560)
        self.busy = False
        self.results = SimpleQueue()
        self.displays = monitors()
        self.settings = storage.load_settings()
        self.history = storage.load_history()
        self.provider = self.settings["provider"]
        self.session_keys = {
            name: storage.get_key(self.settings, name) for name in PROVIDERS
        }

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=18)
        header = ctk.CTkFrame(self.body, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(header, text="Screen Grab", font=("Segoe UI", 26, "bold")).pack(
            side="left"
        )
        ctk.CTkLabel(
            header, text="Ctrl + Shift + S    •    Capture & upload", text_color=MUTED
        ).pack(side="right")

        self.build_destination()
        self.build_capture()
        self.build_history()
        self.show_destination()
        self.render_history()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Control-Shift-S>", self.start_capture)

    def build_destination(self):
        card = panel(self.body)
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(14, 8))
        ctk.CTkLabel(row, text="Upload to", font=("Segoe UI", 14, "bold")).pack(
            side="left"
        )
        group = WITH_KEY if PROVIDERS[self.provider].key_name else NO_KEY
        self.last_choice = {label: names[0] for label, names in GROUPS.items()}
        self.last_choice[group] = self.provider
        self.group = ctk.CTkSegmentedButton(
            row,
            values=list(GROUPS),
            command=self.change_group,
            height=34,
            selected_color="#12634F",
            selected_hover_color="#19785E",
            unselected_color=CONTROL,
            unselected_hover_color="#354D68",
        )
        self.group.set(group)
        self.group.pack(side="left", padx=(14, 0))
        self.destination = menu(
            row, GROUPS[group], command=self.change_provider, width=152
        )
        self.destination.set(self.provider)
        self.destination.pack(side="left", padx=14)
        self.key_status = ctk.CTkLabel(row, text="", text_color=ACCENT)
        self.key_status.pack(side="right")

        self.credentials = ctk.CTkFrame(card, fg_color="transparent")
        self.key = ctk.CTkEntry(
            self.credentials,
            show="•",
            height=34,
            fg_color=BACKGROUND,
            border_color=CONTROL,
        )
        self.key.pack(side="left", fill="x", expand=True)
        self.key.bind("<KeyRelease>", self.update_key_status)
        self.show = ctk.CTkCheckBox(
            self.credentials, text="Show", width=68, command=self.toggle_key
        )
        self.show.pack(side="left", padx=10)
        button(self.credentials, "Save key", self.save_key).pack(
            side="left", padx=(0, 6)
        )
        button(self.credentials, "Clear", self.clear_key, text_color=ERROR).pack(
            side="left"
        )
        self.anonymous = ctk.CTkLabel(
            card,
            text="Anonymous upload   •   Anyone with the link can view the image.",
            text_color=MUTED,
        )

    def build_capture(self):
        card = panel(self.body)
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(16, 12))
        self.monitor = menu(row, self.displays, width=140)
        self.monitor.pack(side="left")
        self.delay = menu(row, DELAYS, width=120)
        self.delay.pack(side="left", padx=10)
        self.auto_copy = ctk.CTkSwitch(row, text="Copy link automatically")
        self.auto_copy.select()
        self.auto_copy.pack(side="right")

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(fill="x", padx=16)
        self.snap = ctk.CTkButton(
            actions,
            text="Capture & upload",
            command=self.start_capture,
            height=44,
            fg_color=ACCENT,
            text_color=BACKGROUND,
            hover_color="#87F3CC",
            font=("Segoe UI", 15, "bold"),
        )
        self.snap.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.choose = button(actions, "Upload file…", self.choose_file)
        self.choose.pack(side="left", fill="both", expand=True)

        self.status = ctk.CTkLabel(card, text="", text_color=MUTED)
        self.status.pack(anchor="w", padx=16, pady=(8, 2))
        self.progress = ctk.CTkProgressBar(
            card, height=4, fg_color=CONTROL, progress_color=ACCENT
        )
        self.progress.pack(fill="x", padx=16, pady=(0, 14))
        self.progress.set(0)

    def build_history(self):
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.pack(fill="x", pady=(2, 10))
        self.count = ctk.CTkLabel(row, text="", font=("Segoe UI", 16, "bold"))
        self.count.pack(side="left")
        button(row, "Clear all", self.clear_history, text_color=ERROR).pack(
            side="right"
        )
        button(row, "Export", self.export).pack(side="right", padx=8)
        self.listing = ctk.CTkScrollableFrame(
            self.body, fg_color=SURFACE, corner_radius=14
        )
        self.listing.pack(fill="both", expand=True)

    def report(self, text, color=MUTED):
        self.status.configure(text=text, text_color=color)

    def persist(self, **changes):
        settings = {**self.settings, **changes}
        try:
            storage.write_json(storage.CONFIG, settings)
        except OSError as exc:
            messagebox.showerror("Could not save settings", str(exc))
            return False
        self.settings = settings
        return True

    def change_group(self, group):
        self.destination.configure(values=GROUPS[group])
        self.change_provider(self.last_choice[group])

    def change_provider(self, name):
        self.last_choice[self.group.get()] = name
        self.destination.set(name)
        self.session_keys[self.provider] = self.key.get().strip()
        self.provider = name
        self.show_destination()
        self.persist(provider=name)

    def show_destination(self):
        self.show.deselect()
        self.toggle_key()
        self.key.delete(0, "end")
        self.key.configure(placeholder_text=f"{self.provider} API key")
        if self.session_keys[self.provider]:
            self.key.insert(0, self.session_keys[self.provider])
        self.credentials.pack_forget()
        self.anonymous.pack_forget()
        if PROVIDERS[self.provider].key_name:
            self.credentials.pack(fill="x", padx=16, pady=(0, 16))
        else:
            self.anonymous.pack(anchor="w", padx=16, pady=(0, 16))
        self.update_key_status()
        self.report(f"Ready to upload to {self.provider}")

    def update_key_status(self, event=None):
        required = bool(PROVIDERS[self.provider].key_name)
        present = bool(self.key.get().strip())
        text = "Key entered" if present else "Key missing"
        lifetime = PROVIDERS[self.provider].lifetime
        self.key_status.configure(
            text=text
            if required
            else (f"Expires in {lifetime}" if lifetime else "No account needed"),
            text_color=ERROR if required and not present else ACCENT,
        )

    def toggle_key(self):
        self.key.configure(show="" if self.show.get() else "•")

    def save_key(self):
        value = self.key.get().strip()
        if not value:
            self.report("Enter an API key first.", ERROR)
            return
        if not messagebox.askyesno(
            "Save API key", "Store this key locally in plain text?"
        ):
            return
        if self.persist(**{PROVIDERS[self.provider].key_name: value}):
            self.report(f"{self.provider} key saved locally.", ACCENT)

    def clear_key(self):
        name = PROVIDERS[self.provider].key_name
        if self.persist(**{name: ""}):
            self.session_keys[self.provider] = storage.get_key(
                self.settings, self.provider
            )
            self.show_destination()
            self.report(
                "Saved key cleared."
                + (" Environment key active." if self.key.get() else "")
            )

    def ready(self):
        if self.busy:
            return False
        if PROVIDERS[self.provider].key_name and not self.key.get().strip():
            self.report(f"Enter a {self.provider} key or select Catbox.", ERROR)
            self.key.focus_set()
            return False
        return True

    def start_capture(self, event=None):
        if self.ready():
            index = self.displays[self.monitor.get()]
            self.set_busy(True)
            self.withdraw()
            self.after(150 + DELAYS[self.delay.get()], self.capture_screen, index)
        return "break"

    def capture_screen(self, index):
        try:
            content = capture(index)
        except (
            mss.exception.ScreenShotError,
            OSError,
            RuntimeError,
            ValueError,
        ) as exc:
            self.set_busy(False)
            self.report(f"Capture failed. {exc}", ERROR)
            return
        finally:
            self.deiconify()
            self.lift()
        self.start_upload(content)

    def choose_file(self):
        if not self.ready():
            return
        patterns = " ".join("*" + ext for ext in IMAGE_TYPES)
        path = filedialog.askopenfilename(filetypes=[("Images", patterns)])
        if path:
            self.set_busy(True)
            self.start_upload(Path(path))

    def set_busy(self, busy):
        self.busy = busy
        for widget in (self.snap, self.choose, self.destination, self.group):
            widget.configure(state="disabled" if busy else "normal")
        if busy:
            self.progress.configure(mode="indeterminate")
            self.progress.start()
        else:
            self.progress.stop()
            self.progress.configure(mode="determinate")
            self.progress.set(0)

    def start_upload(self, source: Path | bytes):
        provider = self.provider
        key = self.key.get().strip()
        self.report(f"Uploading to {provider}…", ACCENT)

        def worker():
            try:
                if isinstance(source, Path):
                    url = upload(
                        provider, key, source.suffix.lower(), source.read_bytes()
                    )
                else:
                    url = upload(provider, key, ".png", source)
                self.results.put(url)
            except (OSError, ValueError, RuntimeError, MemoryError) as exc:
                self.results.put(exc)

        threading.Thread(target=worker, daemon=True).start()
        self.after(80, self.finish_upload, provider)

    def finish_upload(self, provider):
        try:
            result = self.results.get_nowait()
        except Empty:
            self.after(80, self.finish_upload, provider)
            return
        self.set_busy(False)
        if isinstance(result, Exception):
            self.report(f"Upload failed. {result}", ERROR)
            return

        self.history.insert(
            0,
            {
                "url": result,
                "provider": provider,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            },
        )
        del self.history[storage.LIMIT :]
        self.report("Upload complete. Link ready.", ACCENT)
        if self.auto_copy.get():
            self.copy_link(result)
        self.save_history()

    def copy_link(self, url):
        try:
            pyperclip.copy(url)
        except (pyperclip.PyperclipException, OSError):
            self.report("Clipboard unavailable. The link is in Recent uploads.", ERROR)
        else:
            self.report("Link copied to clipboard.", ACCENT)

    def open_link(self, url):
        self.copy_link(url)
        if not webbrowser.open(url):
            self.report("Could not open the browser.", ERROR)

    def render_history(self):
        for child in self.listing.winfo_children():
            child.destroy()
        self.count.configure(text=f"Recent uploads   ·   {len(self.history)}")
        if not self.history:
            ctk.CTkLabel(
                self.listing,
                text="Your upload links will appear here.",
                text_color=MUTED,
            ).pack(pady=32)
        for index, entry in enumerate(self.history):
            url = entry["url"]
            row = ctk.CTkFrame(self.listing, fg_color=BACKGROUND, corner_radius=10)
            row.pack(fill="x", padx=6, pady=4)
            for label, action in (
                ("Remove", lambda i=index: self.remove(i)),
                ("Open", lambda link=url: self.open_link(link)),
                ("Copy", lambda link=url: self.copy_link(link)),
            ):
                button(row, label, action).pack(side="right", padx=4)
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=12, pady=6)
            stamp = entry["created_at"].replace("T", " ")
            ctk.CTkLabel(
                info,
                text=f"{entry['provider']}    {stamp}",
                text_color=ACCENT,
                height=20,
            ).pack(anchor="w")
            preview = url if len(url) <= 52 else url[:32] + "…" + url[-17:]
            ctk.CTkLabel(info, text=preview, font=("Consolas", 12), height=22).pack(
                anchor="w"
            )

    def save_history(self):
        self.render_history()
        try:
            storage.write_json(storage.HISTORY, self.history)
        except OSError:
            self.report("Could not save local history.", ERROR)

    def remove(self, index):
        self.history.pop(index)
        self.save_history()

    def clear_history(self):
        if self.history and messagebox.askyesno(
            "Clear local history",
            "Remove all local links? Hosted images will remain online.",
        ):
            self.history.clear()
            self.save_history()

    def export(self):
        if not self.history:
            self.report("No links to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile="screen-grab-history.json",
        )
        if path:
            try:
                storage.write_json(Path(path), self.history)
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc))
            else:
                self.report("History exported.", ACCENT)

    def close(self):
        if not self.busy or messagebox.askyesno(
            "Upload in progress", "Close anyway? The host may still receive the image."
        ):
            self.destroy()


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")
    ScreenGrab().mainloop()
