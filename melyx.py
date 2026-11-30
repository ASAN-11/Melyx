"""MELYX - Command Beyond Earth. Tkinter GUI. Run: python melyx.py"""
import json
import random
import tkinter as tk
from tkinter import messagebox

import melyx_engine as E
import melyx_minigame as G

BG, PANEL, CYAN, BLUE = "#05070f", "#0b1226", "#00e5ff", "#2979ff"
GOLD, RED, ORANGE, TXT = "#ffc107", "#ff3d3d", "#ff9100", "#e8f1ff"
MONO = "Courier New"
W, H = 1180, 760
ARCHIVE_FILE = "melyx_archive.json"


def rank(total):
    for limit, name in ((500, "CADET"), (1500, "PILOT"), (3000, "CAPTAIN")):
        if total < limit:
            return name
    return "ADMIRAL"
HOW = ("Complete each objective to advance through the 7 mission stages.\n\n"
       "STATUS: run pre-launch checks (and check systems later)\nLAUNCH / PROCEED: perform the current stage action\n"
       "NAVIGATION: cycle SAFE / BALANCED / FAST (fast burns more fuel)\nSCAN: look for discoveries\n"
       "CREW: rest the crew   REPAIR: fix hull   INVENTORY: list supplies\n"
       "EMERGENCY: one-time backup reserves\n\nWhen an alert appears, choose a response carefully.\n"
       "Keep oxygen, hull and crew above zero and bring everyone home.")


class Btn(tk.Label):
    """Label-based button (looks the same on every OS) with hover/active states."""
    def __init__(self, parent, text, cmd, color=CYAN, width=16):
        super().__init__(parent, text=text, fg=color, bg=PANEL, width=width, pady=7, cursor="hand2",
                         font=(MONO, 10, "bold"), highlightthickness=1, highlightbackground=color)
        self.cmd, self.color = cmd, color
        self.bind("<Enter>", lambda e: self.config(bg=color, fg=BG))
        self.bind("<Leave>", lambda e: self.config(bg=PANEL, fg=color))
        self.bind("<Button-1>", lambda e: self.config(bg=GOLD))
        self.bind("<ButtonRelease-1>", lambda e: (self.config(bg=color), self.cmd()))


def lab(parent, text="", size=10, color=TXT, bold=False, **kw):
    return tk.Label(parent, text=text, fg=color, bg=kw.pop("bg", PANEL),
                    font=(MONO, size, "bold" if bold else "normal"), **kw)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MELYX - Command Beyond Earth")
        self.geometry(f"{W}x{H}")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.archive, self.best, self.playing, self.dialog = [], 0, False, None
        try:
            with open(ARCHIVE_FILE) as f:
                data = json.load(f)
            self.archive, self.best = data["archive"], data["best"]
        except (OSError, ValueError, KeyError, TypeError):
            pass
        self.diff, self.load = tk.StringVar(value="NORMAL"), tk.StringVar(value="EXTRA FUEL")
        self.callsign = tk.StringVar(value="COMMANDER")
        bar = tk.Menu(self)
        nav = tk.Menu(bar, tearoff=0)
        for label, fn in [("Main Screen", self.show_landing), ("Select Mission", self.show_select),
                          ("Training Simulator", self.show_training), ("Mission Archive", self.show_archive),
                          ("How To Play", lambda: messagebox.showinfo("How to play", HOW)), ("Exit", self.destroy)]:
            nav.add_command(label=label, command=lambda f=fn: self.go(f))
        bar.add_cascade(label="Navigate", menu=nav)
        self.config(menu=bar)
        self.bind("<Escape>", lambda e: self.go(self.show_landing))
        self.bind("<space>", lambda e: self.playing and self.act(E.advance))
        self.show_landing()

    def go(self, fn):
        """Navigate anywhere; ask before abandoning a live mission."""
        if self.playing and not self.s["over"]:
            if not messagebox.askyesno("Abandon mission?", "Leave the current mission? Progress will be lost."):
                return
        if self.dialog is not None:
            self.dialog.destroy()
            self.dialog = None
        self.playing = False
        fn()

    def save(self):
        try:
            with open(ARCHIVE_FILE, "w") as f:
                json.dump({"archive": self.archive, "best": self.best}, f)
        except OSError:
            pass

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    # ---------- landing ----------
    def starfield(self, c):
        stars = []
        for _ in range(160):
            x, y, r = random.randint(0, W), random.randint(0, H), random.choice([1, 1, 2])
            col = random.choice(["#ffffff", "#9fd8ff", "#5a6a8a"])
            stars.append((c.create_oval(x, y, x + r, y + r, fill=col, outline=""), r * 0.4))
        self.drift(c, stars)

    def drift(self, c, stars):
        if not c.winfo_exists():
            return
        for sid, sp in stars:
            c.move(sid, -sp, 0)
            if c.coords(sid)[2] < 0:
                c.move(sid, W, 0)
        self.after(60, lambda: self.drift(c, stars))

    def show_landing(self):
        self.clear()
        c = tk.Canvas(self, width=W, height=H, bg=BG, highlightthickness=0)
        c.pack()
        self.starfield(c)
        c.create_oval(780, 230, 1130, 580, fill="#0d2b5e", outline=CYAN, width=2)
        c.create_oval(820, 300, 960, 380, fill="#12418a", outline="")
        c.create_oval(1000, 420, 1080, 480, fill="#12418a", outline="")
        c.create_arc(700, 360, 1210, 470, start=200, extent=140, style="arc", outline=GOLD, width=3)
        c.create_polygon(560, 560, 640, 520, 700, 530, 740, 560, 700, 590, 640, 600, fill=PANEL, outline=CYAN, width=2)
        c.create_polygon(560, 560, 520, 530, 540, 560, 520, 590, fill=BLUE, outline=CYAN)
        c.create_oval(660, 540, 690, 570, fill=CYAN, outline="")
        c.create_text(90, 150, text="MELYX", anchor="w", fill=CYAN, font=(MONO, 76, "bold"))
        c.create_text(96, 225, text="COMMAND BEYOND EARTH.", anchor="w", fill=GOLD, font=(MONO, 18, "bold"))
        for i, (t, cmd, col) in enumerate([("START MISSION", self.show_select, CYAN),
                                           ("TRAINING SIMULATOR", self.show_training, GOLD),
                                           ("MISSION ARCHIVE", self.show_archive, BLUE),
                                           ("HOW TO PLAY", lambda: messagebox.showinfo("How to play", HOW), BLUE),
                                           ("EXIT", self.destroy, RED)]):
            c.create_window(96, 300 + i * 58, anchor="w", window=Btn(c, t, cmd, col, 22))

    # ---------- select / archive ----------
    def show_select(self):
        self.clear()
        self.configure(bg=BG)
        lab(self, "SELECT MISSION", 24, CYAN, True, bg=BG).pack(pady=24)
        row = tk.Frame(self, bg=BG)
        row.pack()
        for mid, m in E.MISSIONS.items():
            f = tk.Frame(row, bg=PANEL, highlightbackground=CYAN, highlightthickness=1, padx=16, pady=14)
            f.pack(side="left", padx=12)
            col = {"Easy": CYAN, "Hard": ORANGE, "Very Hard": RED}[m["diff"]]
            lab(f, f"MISSION 0{mid}", 10, GOLD, True).pack()
            lab(f, m["name"], 14, TXT, True).pack(pady=4)
            lab(f, f"Destination: {m['dest']}", 10).pack()
            lab(f, f"Difficulty: {m['diff']}", 11, col, True).pack(pady=4)
            lab(f, "\n".join("- " + o for o in m["obj"]), 9, "#9fb3d9", justify="left").pack(pady=8)
            Btn(f, "LAUNCH THIS MISSION", lambda i=mid: self.show_briefing(i), col, 24).pack()
        Btn(self, "BACK", self.show_landing, BLUE, 12).pack(pady=24)

    def show_archive(self):
        self.clear()
        lab(self, "MISSION ARCHIVE", 24, CYAN, True, bg=BG).pack(pady=24)
        lab(self, f"Rank: {rank(sum(a['score'] for a in self.archive))}   Best training score: {self.best}", 11, GOLD, bg=BG).pack()
        t = tk.Text(self, width=90, height=22, bg=PANEL, fg=TXT, font=(MONO, 11), relief="flat")
        t.pack()
        for a in self.archive[::-1] or [None]:
            t.insert("end", "No missions flown yet.\n" if a is None else
                     f"{a['mission']:<24} {a['ending']:<20} score {a['score']:>5}  success {a['success']}%  {a['days']} days\n")
        t.config(state="disabled")
        Btn(self, "BACK", self.show_landing, BLUE, 12).pack(pady=20)

    # ---------- dashboard ----------
    def skill(self):
        return min(0.12, round(self.best / 2500, 3))

    def show_briefing(self, mid):
        self.clear()
        m = E.MISSIONS[mid]
        lab(self, f"MISSION BRIEFING: {m['name']}", 20, CYAN, True, bg=BG).pack(pady=20)
        f = tk.Frame(self, bg=PANEL, highlightbackground=CYAN, highlightthickness=1, padx=30, pady=18)
        f.pack()
        lab(f, "COMMANDER CALLSIGN", 10, GOLD, True).pack(anchor="w")
        tk.Entry(f, textvariable=self.callsign, font=(MONO, 12), bg="#111a36", fg=TXT,
                 insertbackground=CYAN, width=24).pack(anchor="w", pady=6)
        for title, var, opts, tip in (("DIFFICULTY", self.diff, list(E.DIFFS), "Cadet: fewer events. Veteran: more events, higher score."),
                                      ("LOADOUT", self.load, list(E.LOADOUTS), "Each loadout trades away other supplies. Science kit improves scans.")):
            lab(f, title, 10, GOLD, True).pack(anchor="w", pady=(12, 2))
            row = tk.Frame(f, bg=PANEL)
            row.pack(anchor="w")
            for o in opts:
                tk.Radiobutton(row, text=o, value=o, variable=var, indicatoron=False, width=14, pady=6, bg=PANEL,
                               fg=TXT, selectcolor=BLUE, activebackground=CYAN,
                               font=(MONO, 10, "bold")).pack(side="left", padx=3)
            lab(f, tip, 9, "#9fb3d9").pack(anchor="w", pady=2)
        lab(f, f"Pilot skill bonus from training: -{self.skill() * 100:.0f}% event failure risk", 10, CYAN).pack(anchor="w", pady=10)
        row = tk.Frame(self, bg=BG)
        row.pack(pady=20)
        Btn(row, "BACK", self.show_select, BLUE, 14).pack(side="left", padx=8)
        Btn(row, "BEGIN MISSION", lambda: self.start(mid), GOLD, 20).pack(side="left", padx=8)

    def start(self, mid):
        name = self.callsign.get().strip().upper()[:16] or "COMMANDER"
        self.s = E.new_game(mid, self.diff.get(), self.load.get(), name, self.skill())
        self.shown, self.dialog, self.playing = 0, None, True
        E.log(self.s, f"Welcome aboard, Commander {name}. Loadout: {self.load.get()}. Difficulty: {self.diff.get()}.")
        self.build_dash()
        self.refresh()

    def build_dash(self):
        self.clear()
        top = tk.Frame(self, bg=PANEL, highlightbackground=CYAN, highlightthickness=1)
        top.pack(fill="x", padx=8, pady=6)
        lab(top, "MELYX", 16, CYAN, True).pack(side="left", padx=10, pady=6)
        Btn(top, "HOME", lambda: self.go(self.show_landing), BLUE, 7).pack(side="left", padx=6)
        self.t_id, self.t_phase, self.t_status, self.t_time = (lab(top, "", 10) for _ in range(4))
        for w in (self.t_time, self.t_status, self.t_phase, self.t_id):
            w.pack(side="right", padx=14)
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=8)
        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="y")
        self.cards = {}
        for k in E.RES:
            f = tk.Frame(left, bg=PANEL, highlightbackground="#1c2b55", highlightthickness=1, padx=8, pady=4)
            f.pack(fill="x", pady=3)
            top_row = tk.Frame(f, bg=PANEL)
            top_row.pack(fill="x")
            lab(top_row, k.upper() if k != "hull" else "HULL INTEGRITY", 9, "#9fb3d9", True).pack(side="left")
            v, wn = lab(top_row, "", 10, TXT, True), lab(top_row, "", 8)
            wn.pack(side="right", padx=4)
            v.pack(side="right")
            bar = tk.Canvas(f, width=250, height=12, bg="#111a36", highlightthickness=0)
            bar.pack(pady=2)
            self.cards[k] = (v, bar, wn)
        mid = tk.Frame(body, bg=PANEL, highlightbackground="#1c2b55", highlightthickness=1, padx=10, pady=8)
        mid.pack(side="left", fill="both", expand=True, padx=8, pady=3)
        self.info = lab(mid, "", 10, TXT, justify="left")
        self.info.pack(anchor="w")
        self.stagebar = tk.Canvas(mid, width=520, height=44, bg=PANEL, highlightthickness=0)
        self.stagebar.pack(pady=6)
        self.pct = lab(mid, "", 10, GOLD, True)
        self.pct.pack(anchor="w")
        self.objs = lab(mid, "", 10, TXT, justify="left")
        self.objs.pack(anchor="w", pady=6)
        self.nav = tk.Canvas(mid, width=520, height=110, bg="#070c1d", highlightthickness=0)
        self.nav.pack(pady=4)
        right = tk.Frame(body, bg=PANEL, highlightbackground="#1c2b55", highlightthickness=1)
        right.pack(side="left", fill="y", pady=3)
        lab(right, "COMMUNICATIONS LOG", 9, CYAN, True).pack()
        self.logbox = tk.Text(right, width=44, height=26, bg="#070c1d", fg=TXT, font=(MONO, 9),
                              wrap="word", relief="flat", state="disabled")
        sb = tk.Scrollbar(right, command=self.logbox.yview)
        self.logbox.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.logbox.pack(side="left")
        for tag, col in (("red", RED), ("gold", GOLD), ("cyan", CYAN)):
            self.logbox.tag_config(tag, foreground=col)
        ctl = tk.Frame(self, bg=BG)
        ctl.pack(pady=8)
        self.proceed = Btn(ctl, "PROCEED", lambda: self.act(E.advance), GOLD, 10)
        self.proceed.grid(row=0, column=0, padx=3)
        for i, (t, fn, col) in enumerate([("LAUNCH", E.launch, CYAN), ("STATUS", E.status, CYAN),
                                          ("NAVIGATION", E.navigation, CYAN), ("SCAN", E.scan, CYAN), ("COMMS", E.comms, CYAN),
                                          ("CREW", E.crew, CYAN), ("REPAIR", E.repair, CYAN),
                                          ("INVENTORY", E.inventory, CYAN), ("POWER SAVE", E.power_save, CYAN), ("EMERGENCY", E.emergency, RED)]):
            Btn(ctl, t, lambda f=fn: self.act(f), col, 10).grid(row=0, column=i + 1, padx=3)

    def act(self, fn):
        if self.dialog is None and not self.s["over"]:
            fn(self.s)
            self.refresh()

    def bar_color(self, v):
        return CYAN if v > 50 else ORANGE if v > 25 else RED

    def refresh(self):
        s, m = self.s, self.s["m"]
        r = s["res"]
        self.t_id.config(text=f"MISSION {m['id']}")
        self.t_phase.config(text="PHASE: " + E.STAGES[s["stage"]].upper())
        worst = min(r.values())
        status = "CRITICAL" if worst <= 25 else "DAMAGED" if r["hull"] < 50 else "NOMINAL"
        self.t_status.config(text="SHIP: " + status, fg=RED if status == "CRITICAL" else ORANGE if status == "DAMAGED" else CYAN)
        self.t_time.config(text=f"T+ {s['day']:02d} DAYS")
        for k, (v, bar, wn) in self.cards.items():
            val = r[k]
            v.config(text=f"{val:.0f}/100")
            bar.delete("all")
            bar.create_rectangle(0, 0, 250 * val / 100, 12, fill=self.bar_color(val), outline="")
            wn.config(text="CRITICAL" if val <= 25 else "OK", fg=RED if val <= 25 else "#4caf50")
        done = sum(s["done"])
        self.info.config(text=f"{m['name']}\nDestination: {m['dest']}   Difficulty: {m['diff']}\n"
                              f"Distance remaining: {s['dist_left']:.0f} {m['unit']}   Route: {s['route']}\n"
                              f"Est. travel: {m['dist'] / m['step']:.0f} legs each way   Condition: {self.t_status.cget('text')[6:]}")
        self.stagebar.delete("all")
        for i, name in enumerate(E.STAGES):
            x = i * 74
            col = GOLD if i == s["stage"] else CYAN if i < s["stage"] else "#1c2b55"
            self.stagebar.create_rectangle(x, 4, x + 70, 26, fill=col, outline="")
            self.stagebar.create_text(x + 35, 36, text=f"{i + 1}", fill=TXT, font=(MONO, 8))
        self.pct.config(text=f"MISSION COMPLETION: {done / 6 * 100:.0f}%   STAGE: {E.STAGES[s['stage']]}")
        lines = []
        for i, o in enumerate(m["obj"]):
            lines.append(("[x] " if s["done"][i] else "[>] " if i == s["stage"] else "[ ] ") + o)
        self.objs.config(text="\n".join(lines))
        label = ["RUN CHECKS", "LAUNCH", "ADVANCE", "LAND", "EXPLORE", "ADVANCE", "DONE"][s["stage"]]
        self.proceed.config(text=label)
        st = s["stage"]
        frac = 1 - s["dist_left"] / m["dist"] if st <= 2 else 1 if st < 5 else s["dist_left"] / m["dist"]
        self.nav.delete("all")
        self.nav.create_line(50, 55, 470, 55, fill="#1c2b55", dash=(4, 4))
        self.nav.create_oval(30, 35, 70, 75, fill=BLUE, outline=CYAN)
        self.nav.create_oval(450, 35, 490, 75, fill="#a0522d", outline=GOLD)
        self.nav.create_text(50, 92, text="EARTH", fill=TXT, font=(MONO, 8))
        self.nav.create_text(470, 92, text=m["dest"].upper(), fill=TXT, font=(MONO, 8))
        x = 50 + 420 * max(0, min(1, frac))
        self.nav.create_polygon(x - 10, 55, x + 8, 47, x + 8, 63, fill=GOLD, outline="")
        self.logbox.config(state="normal")
        for line in s["log"][self.shown:]:
            tag = "red" if ("ALERT" in line or "LOST" in line) else "gold" if "DISCOVERY" in line or "OBJECTIVE" in line else "cyan"
            self.logbox.insert("end", line + "\n", tag)
        self.shown = len(s["log"])
        self.logbox.config(state="disabled")
        self.logbox.see("end")
        if s["event"] is not None:
            self.show_event()
        elif s["over"]:
            self.after(900, self.show_debrief)

    def show_event(self):
        if self.dialog is not None:
            return
        name, desc, opts = self.s["event"]
        dec = self.s["dec"]
        col = GOLD if dec else RED
        self.bell()
        d = self.dialog = tk.Toplevel(self, bg=PANEL, highlightbackground=col, highlightthickness=3)
        d.title("EMERGENCY")
        d.geometry(f"560x340+{self.winfo_x() + 300}+{self.winfo_y() + 200}")
        d.transient(self)
        d.protocol("WM_DELETE_WINDOW", lambda: None)
        lab(d, name if dec else "EMERGENCY ALERT: " + name + " DETECTED", 14, col, True).pack(pady=16)
        lab(d, desc, 11).pack(pady=4)
        for i, (label, *_rest) in enumerate(opts):
            Btn(d, f"{i + 1}. {label}", lambda i=i: self.choose(i), CYAN if dec else ORANGE, 38).pack(pady=7)
        d.grab_set()

    def choose(self, i):
        E.resolve_event(self.s, i)
        self.dialog.destroy()
        self.dialog = None
        self.refresh()

    # ---------- training mini-game ----------
    def show_training(self):
        self.clear()
        lab(self, "TRAINING SIMULATOR: ASTEROID DODGE", 18, CYAN, True, bg=BG).pack(pady=10)
        self.train_msg = lab(self, f"Best score: {self.best}. Pilot bonus: -{self.skill() * 100:.0f}% event failure risk in missions.", 10, GOLD, bg=BG)
        self.train_msg.pack()
        self.game = G.DodgeGame(self, self.train_done)
        self.game.pack(pady=8)
        row = tk.Frame(self, bg=BG)
        row.pack(pady=6)
        Btn(row, "PLAY AGAIN", self.game.reset, CYAN, 16).pack(side="left", padx=8)
        Btn(row, "START MISSION", self.show_select, GOLD, 16).pack(side="left", padx=8)
        Btn(row, "MAIN SCREEN", self.show_landing, BLUE, 16).pack(side="left", padx=8)

    def train_done(self, score):
        self.best = max(self.best, score)
        self.save()
        self.train_msg.config(text=f"Score {score}. Best {self.best}. Pilot bonus: -{self.skill() * 100:.0f}% event failure risk.")

    # ---------- debrief ----------
    def show_debrief(self):
        if not self.winfo_exists() or not hasattr(self, "s") or not self.s["over"]:
            return
        res = E.results(self.s)
        self.archive.append({k: res[k] for k in ("mission", "ending", "score", "success", "days")})
        self.save()
        self.clear()
        col = {"LEGENDARY MISSION": GOLD, "SUCCESSFUL MISSION": CYAN, "PARTIAL SUCCESS": ORANGE}.get(res["ending"], RED)
        lab(self, "MISSION DEBRIEFING", 14, "#9fb3d9", True, bg=BG).pack(pady=(26, 4))
        lab(self, res["ending"], 30, col, True, bg=BG).pack()
        lab(self, res["text"], 11, TXT, bg=BG, wraplength=800).pack(pady=8)
        f = tk.Frame(self, bg=PANEL, highlightbackground=col, highlightthickness=1, padx=24, pady=14)
        f.pack(pady=10)
        r = res["res"]
        rows = [f"Objectives completed: {res['objectives']}/6", f"Mission duration: {res['days']} days",
                f"Crew survival: {'YES' if not self.s['failed'] and r['crew'] > 0 else 'NO'} (health {r['crew']:.0f}%)",
                "Resources left: " + "  ".join(f"{k.upper()} {r[k]:.0f}" for k in ("fuel", "oxygen", "energy", "food", "hull")),
                "Discoveries: " + (", ".join(res["disc"]) or "none"),
                f"Mission success: {res['success']}%", f"Commander score: {res['score']}",
                "Commander rank: " + rank(sum(a["score"] for a in self.archive))]
        for t in rows:
            lab(f, t, 11, GOLD if "score" in t else TXT, anchor="w", justify="left").pack(anchor="w", pady=2)
        row = tk.Frame(self, bg=BG)
        row.pack(pady=20)
        Btn(row, "REPLAY MISSION", lambda: self.start(self.s["mid"]), CYAN, 20).pack(side="left", padx=8)
        Btn(row, "SELECT MISSION", self.show_select, BLUE, 20).pack(side="left", padx=8)
        Btn(row, "MAIN SCREEN", self.show_landing, BLUE, 20).pack(side="left", padx=8)


if __name__ == "__main__":
    App().mainloop()
