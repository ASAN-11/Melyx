"""MELYX Training Simulator: Asteroid Dodge mini-game (Tkinter Canvas)."""
import random
import tkinter as tk

W, H = 700, 460
CYAN, BG, RED = "#00e5ff", "#05070f", "#ff3d3d"


class DodgeGame(tk.Frame):
    def __init__(self, parent, on_end):
        super().__init__(parent, bg=BG)
        self.on_end = on_end
        self.c = tk.Canvas(self, width=W, height=H, bg=BG, highlightthickness=1, highlightbackground=CYAN)
        self.c.pack()
        for seq, d in (("<Left>", -30), ("<a>", -30), ("<Right>", 30), ("<d>", 30)):
            self.c.bind(seq, lambda e, d=d: self.set_x(self.x + d))
        self.c.bind("<Motion>", lambda e: self.set_x(e.x))
        self.c.bind("<Button-1>", self.start)
        self.c.bind("<space>", self.start)
        self.c.bind("<Enter>", lambda e: self.c.focus_set())
        self.reset()

    def reset(self):
        self.state, self.x, self.lives, self.score, self.t, self.objs = "ready", W // 2, 3, 0, 0, []
        self.c.delete("all")
        for _ in range(70):
            x, y = random.randint(0, W), random.randint(0, H)
            self.c.create_oval(x, y, x + 2, y + 2, fill="#9fd8ff", outline="")
        self.ship = self.c.create_polygon(0, 0, 0, 0, 0, 0, fill=CYAN, outline="white")
        self.hud = self.c.create_text(10, 10, anchor="nw", fill="white", font=("Courier New", 12, "bold"))
        self.msg = self.c.create_text(W // 2, H // 2, fill=CYAN, justify="center", font=("Courier New", 16, "bold"),
                                      text="ASTEROID DODGE\nSteer: arrows / A-D / mouse\nDodge rocks, grab cyan cells (+10)\n\nClick or press SPACE to start")
        self.draw()

    def set_x(self, x):
        self.x = max(20, min(W - 20, x))
        if self.state != "play":
            self.draw()

    def start(self, e=None):
        if self.state == "ready":
            self.state = "play"
            self.c.itemconfig(self.msg, text="")
            self.loop()

    def draw(self):
        y = H - 40
        self.c.coords(self.ship, self.x, y - 22, self.x + 16, y + 16, self.x, y + 8, self.x - 16, y + 16)
        self.c.itemconfig(self.hud, text=f"SCORE {self.score}   LIVES {self.lives}")

    def remove(self, o):
        self.c.delete(o[0])
        self.objs.remove(o)

    def loop(self):
        if self.state != "play" or not self.winfo_exists():
            return
        self.t += 1
        if self.t % 15 == 0:
            self.score += 1
        if self.t % max(8, 28 - self.t // 70) == 0:
            cell = random.random() < 0.2
            r = 12 if cell else random.randint(12, 26)
            x = random.randint(r, W - r)
            col = CYAN if cell else random.choice(["#ff9100", "#ff3d3d", "#b0603a"])
            item = self.c.create_oval(x - r, -2 * r, x + r, 0, fill=BG if cell else col,
                                      outline=col, width=3 if cell else 1)
            self.objs.append((item, cell, r, 3 + random.random() * 2 + self.t / 500))
        self.c.itemconfig(self.ship, fill=CYAN)
        for o in self.objs[:]:
            item, cell, r, sp = o
            self.c.move(item, 0, sp)
            x1, y1, x2, y2 = self.c.coords(item)
            if abs((x1 + x2) / 2 - self.x) < r + 14 and abs((y1 + y2) / 2 - (H - 40)) < r + 16:
                if cell:
                    self.score += 10
                else:
                    self.lives -= 1
                    self.c.itemconfig(self.ship, fill=RED)
                self.remove(o)
            elif y1 > H:
                self.score += 0 if cell else 2
                self.remove(o)
        self.draw()
        if self.lives <= 0:
            self.state = "over"
            self.c.itemconfig(self.msg, text=f"GAME OVER\nScore: {self.score}")
            self.after(500, lambda: self.winfo_exists() and self.on_end(self.score))
            return
        self.after(30, self.loop)
