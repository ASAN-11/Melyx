# 🚀 MELYX: Command Beyond Earth

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![GUI](https://img.shields.io/badge/GUI-Tkinter-00e5ff) ![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

**MELYX** is an interactive space mission simulator. You are the commander: plan the mission, manage limited resources, react to emergencies, explore, and bring the crew home safely.

Built in Python with Tkinter as my final project for **Stanford's Code in Place X**.

<!-- Add screenshots here, e.g. ![Dashboard](screenshots/dashboard.png) -->

## ✨ Features
- **3 missions:** Lunar Expedition (Easy), Mars Expedition (Hard), Deep Space Expedition (Very Hard)
- **Mission control dashboard:** live resource cards (fuel, oxygen, energy, food, hull, crew), 7-stage tracker, objectives, route map and scrollable comms log
- **7 random emergencies** (meteor shower, oxygen leak, solar storm and more), each with 3 responses that carry different risks
- **Decisions that matter:** landing-site choice, SAFE / BALANCED / FAST flight paths, loadout and difficulty selection
- **Controls:** Proceed, Launch, Status, Navigation, Scan, Comms, Crew, Repair, Inventory, Power Save, Emergency
- **4 endings:** Legendary, Successful, Partial Success, Mission Failed, with a full debriefing and score
- **Training simulator:** an Asteroid Dodge mini-game; a good score gives a pilot bonus in missions
- **Mission archive and commander ranks** (Cadet, Pilot, Captain, Admiral), saved between sessions

## ▶️ Run it
1. Install [Python 3.8+](https://www.python.org/downloads/) (Tkinter is included on Windows and macOS; on Linux run `sudo apt install python3-tk`).
2. Clone the repo:
   ```bash
   git clone https://github.com/<your-username>/melyx.git
   cd melyx
   ```
3. Start the game:
   ```bash
   python melyx.py
   ```
No extra packages are needed.

## 🎮 How to play
1. Choose a mission, set your callsign, difficulty and loadout.
2. Press **STATUS** to run pre-launch checks, then **LAUNCH**.
3. Use **PROCEED/ADVANCE** to move through travel, landing, exploration and the return journey.
4. When an alert appears, pick a response carefully.
5. Keep **oxygen, hull and crew above zero** and bring everyone home.

**Shortcuts:** `Space` = proceed, `Esc` = main screen. The **Navigate** menu jumps to any screen.

**Tips:** SAFE route saves fuel but takes longer; scanning and the crater-rim landing find more discoveries; EMERGENCY reserves can be used once per mission.

## 🗂️ Project structure
```
melyx/
├── melyx.py           # Tkinter interface: screens, dashboard, pop-ups
├── melyx_engine.py    # Game logic only (no GUI code): state, events, scoring
├── melyx_minigame.py  # Asteroid Dodge training game
├── README.md
└── .gitignore
```
The engine is separate from the interface, so it can be tested on its own:
```python
import melyx_engine as E
s = E.new_game(1)
E.status(s); E.launch(s)
print(s["log"])
```

## 🧠 Python concepts used
Variables and data types, conditionals, loops, functions, **dictionaries** (missions, resources, game state), **lists** (objectives, log, discoveries, events), the `random` module, arithmetic and string formatting. Tkinter is used only in the interface files.

## ⚠️ Code in Place note
The Code in Place browser IDE does not open Tkinter windows, so run MELYX locally (VS Code, PyCharm or IDLE). The game logic in `melyx_engine.py` has no GUI code, so a console version can be built on it.

## 📜 License
MIT License. Free to use, learn from and modify.

## 👤 Author
Created by **Ashish Anand** for Stanford Code in Place X.
