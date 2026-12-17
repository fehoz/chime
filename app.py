"""chime - several named countdown timers that ring a bell when done."""
import json
import os
import time
import tkinter as tk
from tkinter import messagebox, ttk

NAME = "chime"


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def parse_duration(text):
    """Accept '5' (minutes), '5:00', '1:30:00', '25m', '1h30m', '45s'. Returns seconds or None."""
    t = text.strip().lower().replace(" ", "")
    if not t:
        return None
    try:
        if ":" in t:
            parts = [int(p) for p in t.split(":")]
            if len(parts) > 3 or any(p < 0 for p in parts):
                return None
            secs = 0
            for p in parts:
                secs = secs * 60 + p
            return secs or None
        if t[-1] in "hms":
            total, num = 0, ""
            for ch in t:
                if ch.isdigit():
                    num += ch
                elif ch in "hms" and num:
                    total += int(num) * {"h": 3600, "m": 60, "s": 1}[ch]
                    num = ""
                else:
                    return None
            return total or None
        n = int(t)
        return n * 60 if n > 0 else None
    except ValueError:
        return None


def fmt(secs):
    secs = max(0, int(round(secs)))
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


class Timer:
    def __init__(self, name, total):
        self.name = name
        self.total = total
        self.left = float(total)
        self.running = False
        self.done = False
        self.t0 = 0.0

    def start(self):
        if not self.done and not self.running:
            self.running = True
            self.t0 = time.monotonic()

    def pause(self):
        if self.running:
            self.left = self.remaining()
            self.running = False

    def remaining(self):
        if self.running:
            return max(0.0, self.left - (time.monotonic() - self.t0))
        return self.left

    def reset(self):
        self.running = False
        self.done = False
        self.left = float(self.total)


class ChimeApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "timers.json")
        self.timers = []
        for item in self.load():
            self.timers.append(Timer(item["name"], item["total"]))
        root.title("chime")
        root.minsize(480, 360)
        self.name_var = tk.StringVar()
        self.dur_var = tk.StringVar(value="5:00")
        self.status = tk.StringVar(value="Add a timer: a name and a length like 25m, 90s or 1:30:00.")
        self.build()
        self.bind_keys()
        self.refresh()
        self.tick()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            return [d for d in data if isinstance(d, dict) and isinstance(d.get("total"), int)
                    and d["total"] > 0 and isinstance(d.get("name"), str)]
        except (OSError, ValueError, TypeError):
            return []

    def save(self):
        data = [{"name": t.name, "total": t.total} for t in self.timers]
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass

    def build(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)
        form = ttk.Frame(main)
        form.pack(fill="x")
        ttk.Label(form, text="Name").pack(side="left")
        self.name_entry = ttk.Entry(form, textvariable=self.name_var, width=18)
        self.name_entry.pack(side="left", padx=4)
        ttk.Label(form, text="Length").pack(side="left")
        dur = ttk.Entry(form, textvariable=self.dur_var, width=9)
        dur.pack(side="left", padx=4)
        ttk.Button(form, text="Add", command=self.add).pack(side="left")
        for e in (self.name_entry, dur):
            e.bind("<Return>", lambda ev: self.add())
        self.tree = ttk.Treeview(main, columns=("name", "left", "state"), show="headings", height=9)
        for col, text, w in (("name", "Timer", 200), ("left", "Time left", 100), ("state", "State", 90)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w)
        self.tree.pack(fill="both", expand=True, pady=8)
        self.tree.bind("<Double-1>", lambda e: self.toggle())
        row = ttk.Frame(main)
        row.pack(fill="x")
        ttk.Button(row, text="Start / Pause", command=self.toggle).pack(side="left")
        ttk.Button(row, text="Reset", command=self.reset).pack(side="left", padx=6)
        ttk.Button(row, text="Remove", command=self.remove).pack(side="left")
        ttk.Label(main, textvariable=self.status, foreground="#555", wraplength=440).pack(anchor="w", pady=(6, 0))

    def bind_keys(self):
        r = self.root
        r.bind("<space>", lambda e: self.toggle() if self.root.focus_get() is self.tree else None)
        r.bind("<Control-n>", lambda e: self.name_entry.focus_set())
        r.bind("<Control-r>", lambda e: self.reset())
        r.bind("<Delete>", lambda e: self.remove() if self.root.focus_get() is self.tree else None)
        r.bind("<Control-q>", lambda e: self.close())

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            self.status.set("Select a timer in the list first.")
            return None
        return self.timers[self.tree.index(sel[0])]

    def add(self):
        secs = parse_duration(self.dur_var.get())
        if secs is None or secs > 99 * 3600:
            self.status.set("Length not understood. Try 25m, 90s, 1h30m or 5:00.")
            return
        name = self.name_var.get().strip()[:30] or "Timer %d" % (len(self.timers) + 1)
        self.timers.append(Timer(name, secs))
        self.name_var.set("")
        self.save()
        self.refresh()
        self.status.set("Added '%s' (%s)." % (name, fmt(secs)))

    def toggle(self):
        t = self.selected()
        if t is None:
            return
        if t.done:
            t.reset()
        if t.running:
            t.pause()
        else:
            t.start()
        self.refresh()

    def reset(self):
        t = self.selected()
        if t:
            t.reset()
            self.refresh()

    def remove(self):
        sel = self.tree.selection()
        if sel:
            del self.timers[self.tree.index(sel[0])]
            self.save()
            self.refresh()

    def refresh(self):
        keep = self.tree.index(self.tree.selection()[0]) if self.tree.selection() else None
        self.tree.delete(*self.tree.get_children())
        for t in self.timers:
            state = "done" if t.done else ("running" if t.running else "paused" if t.left < t.total else "ready")
            self.tree.insert("", "end", values=(t.name, fmt(t.remaining()), state))
        kids = self.tree.get_children()
        if keep is not None and keep < len(kids):
            self.tree.selection_set(kids[keep])

    def tick(self):
        finished = []
        for t in self.timers:
            if t.running and t.remaining() <= 0:
                t.running = False
                t.done = True
                t.left = 0.0
                finished.append(t)
        self.refresh()
        for t in finished:
            self.ring(t)
        self.root.after(250, self.tick)

    def ring(self, t):
        self.status.set("'%s' is done." % t.name)
        for i in range(3):
            self.root.after(i * 400, self.root.bell)
        self.root.after(50, lambda: messagebox.showinfo("chime", "'%s' finished (%s)." % (t.name, fmt(t.total))))

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    ChimeApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
