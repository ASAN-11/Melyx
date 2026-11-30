"""MELYX game engine: pure Python logic, no Tkinter. Can be tested on its own."""
import random

RES = ["fuel", "oxygen", "energy", "food", "hull", "crew"]
STAGES = ["Pre-Launch", "Launch", "Space Travel", "Mission Operations",
          "Landing & Exploration", "Return Journey", "Debriefing"]
# route: (speed, fuel multiplier, event multiplier)
ROUTES = {"SAFE": (0.8, 0.7, 0.7), "BALANCED": (1.0, 1.0, 1.0), "FAST": (1.4, 1.6, 1.4)}
DIFFS = {"CADET": (0.7, 0.8), "NORMAL": (1.0, 1.0), "VETERAN": (1.4, 1.3)}  # (event mult, score mult)
LOADOUTS = {"EXTRA FUEL": {"oxygen": 85, "food": 85}, "LIFE SUPPORT": {"fuel": 85, "energy": 90},
            "SCIENCE KIT": {"fuel": 90, "energy": 90}}
SITE = ("SELECT LANDING SITE", "Orbital mapping shows three possible landing zones.",
        [("SAFE PLAINS", {"fuel": -4}, .1, {"hull": -8}),
         ("CRATER RIM (RISKY, RICH SCIENCE)", {"fuel": -6, "discovery": 1}, .4, {"hull": -20}),
         ("ORBITAL SURVEY ONLY", {"energy": -5}, 0, {})])
DISCOVERIES = ["Subsurface ice deposit", "Unusual mineral crystals", "Magnetic anomaly",
               "Ancient impact basin", "Organic-like compounds", "Radio pulse source"]

MISSIONS = {
    1: {"id": "M-01", "name": "LUNAR EXPEDITION", "dest": "Moon", "diff": "Easy",
        "dist": 384, "unit": "thousand km", "step": 96, "burn": 6, "chance": 0.22, "upkeep": 1.0,
        "obj": ["Complete pre-launch checks", "Complete the launch", "Reach lunar orbit",
                "Land safely", "Explore surface & collect data", "Return safely to Earth"]},
    2: {"id": "M-02", "name": "MARS EXPEDITION", "dest": "Mars", "diff": "Hard",
        "dist": 225, "unit": "million km", "step": 25, "burn": 4, "chance": 0.33, "upkeep": 1.3,
        "obj": ["Complete pre-launch checks", "Launch to Mars", "Survive the interplanetary journey",
                "Land on Mars", "Explore & collect samples", "Return to Earth"]},
    3: {"id": "M-03", "name": "DEEP SPACE EXPEDITION", "dest": "Unknown Region", "diff": "Very Hard",
        "dist": 400, "unit": "million km", "step": 40, "burn": 3.5, "chance": 0.40, "upkeep": 1.5,
        "obj": ["Complete pre-launch checks", "Launch into deep space", "Navigate the unfamiliar region",
                "Investigate unidentified objects", "Complete exploration", "Return successfully"]},
}

# (name, description, [(label, safe effects, fail chance, fail effects), x3])
EVENTS = [
    ("METEOR SHOWER", "Micrometeoroids are bearing down on the hull.",
     [("ACTIVATE EMERGENCY SHIELDS", {"energy": -12}, .1, {"hull": -10}),
      ("CHANGE FLIGHT TRAJECTORY", {"fuel": -8}, .3, {"hull": -18}),
      ("MAINTAIN CURRENT COURSE", {}, .7, {"hull": -30})]),
    ("ENGINE MALFUNCTION", "Main engine pressure is unstable.",
     [("RUN DIAGNOSTICS", {"energy": -8}, .2, {"fuel": -10}),
      ("REROUTE FUEL FLOW", {"fuel": -6}, .35, {"fuel": -12, "crew": -5}),
      ("IGNORE WARNING", {}, .65, {"fuel": -18, "hull": -10})]),
    ("OXYGEN LEAK", "Cabin pressure is dropping.",
     [("SEAL COMPARTMENT", {"energy": -6}, .15, {"oxygen": -10}),
      ("PATCH WITH CREW EVA", {"food": -4}, .35, {"oxygen": -12, "crew": -10}),
      ("IGNORE THE LEAK", {}, .8, {"oxygen": -25, "crew": -8})]),
    ("SOLAR STORM", "Radiation levels are spiking.",
     [("SHELTER IN SHIELDED MODULE", {"energy": -8, "food": -3}, .1, {"crew": -8}),
      ("DIVERT POWER TO SHIELDS", {"energy": -15}, .2, {"crew": -10}),
      ("MAINTAIN CURRENT COURSE", {}, .6, {"crew": -22, "energy": -10})]),
    ("COMMUNICATION FAILURE", "Contact with Earth has been lost.",
     [("REALIGN ANTENNA", {"energy": -5}, .25, {"energy": -8}),
      ("SWITCH TO BACKUP RELAY", {"energy": -10}, .1, {"energy": -5}),
      ("CONTINUE WITHOUT CONTACT", {}, .5, {"fuel": -8, "crew": -4})]),
    ("NAVIGATION ERROR", "Star tracker reports course drift.",
     [("RECALIBRATE", {"energy": -6}, .15, {"fuel": -6}),
      ("MANUAL CORRECTION", {"fuel": -8}, .3, {"fuel": -10}),
      ("TRUST AUTOPILOT", {}, .6, {"fuel": -16})]),
    ("UNKNOWN OBJECT", "An unidentified object appears on sensors.",
     [("SCAN FROM A DISTANCE", {"energy": -5, "discovery": 1}, .1, {"energy": -4}),
      ("APPROACH AND STUDY", {"fuel": -6, "discovery": 1}, .4, {"hull": -15}),
      ("AVOID THE OBJECT", {"fuel": -3}, 0, {})]),
]

ENDINGS = {
    "LEGENDARY MISSION": "Flawless command. The crew returned healthy, the ship is in great shape and your discoveries will be studied for decades.",
    "SUCCESSFUL MISSION": "All objectives were completed and the crew came home safely. Mission Control is proud.",
    "PARTIAL SUCCESS": "The mission ended with some goals achieved, but heavy damage or losses limit the result.",
    "MISSION FAILED": "The mission was lost before it could be completed. Review your decisions and try again, Commander.",
}


def clamp(v):
    return max(0, min(100, v))


def log(s, msg):
    s["log"].append(f"[Day {s['day']:02d}] {msg}")


def change(s, key, amount):
    s["res"][key] = clamp(round(s["res"][key] + amount, 1))


def new_game(mid, diff="NORMAL", loadout="EXTRA FUEL", name="COMMANDER", skill=0.0):
    m = MISSIONS[mid]
    res = {k: 100 for k in RES}
    res.update(LOADOUTS[loadout])
    s = {"mid": mid, "m": m, "stage": 0, "day": 0, "route": "BALANCED", "dist_left": m["dist"],
         "res": res, "done": [False] * 6, "disc": [], "log": [], "event": None, "dec": False,
         "over": False, "failed": False, "cause": "", "explore": 0, "reserve": False, "psave": False,
         "sited": False, "diff": diff, "kit": loadout == "SCIENCE KIT", "name": name, "skill": skill}
    log(s, f"Mission {m['id']} {m['name']} initialised. Destination: {m['dest']}.")
    log(s, "Run STATUS to complete pre-launch checks.")
    return s


def busy(s):
    return s["over"] or s["event"] is not None


def check_end(s):
    r = s["res"]
    why = cause = ""
    if r["crew"] <= 0:
        why = "The crew did not survive."
    elif r["oxygen"] <= 0:
        why = "Oxygen reserves were exhausted."
    elif r["hull"] <= 0:
        why = "The hull was breached and the spacecraft was lost."
    elif r["fuel"] <= 0 and s["stage"] in (2, 5) and s["dist_left"] > 0:
        why, cause = "Out of fuel. The spacecraft is stranded.", "fuel"
    if why:
        s["over"], s["failed"], s["cause"] = True, True, cause
        log(s, "MISSION LOST: " + why)
    return s["over"]


def complete(s):
    st = s["stage"]
    s["done"][st] = True
    log(s, "OBJECTIVE COMPLETE: " + s["m"]["obj"][st])
    s["stage"] += 1
    if s["stage"] == 4:
        s["dist_left"] = s["m"]["dist"]
    if s["stage"] == 6:
        s["over"] = True
        log(s, "Touchdown on Earth. Mission complete!")


def add_discovery(s):
    left = [d for d in DISCOVERIES if d not in s["disc"]]
    if left:
        d = random.choice(left)
        s["disc"].append(d)
        log(s, "DISCOVERY: " + d)


def tick(s, fuel=0.0):
    """One unit of mission time: consume resources, maybe trigger an event."""
    m = s["m"]
    _, fm, em = ROUTES[s["route"]]
    s["day"] += 1
    if fuel:
        change(s, "fuel", -fuel * fm)
    u = m["upkeep"]
    change(s, "oxygen", -1.5 * u)
    change(s, "food", -1.2 * u)
    change(s, "energy", -1.2 * u * (0.5 if s["psave"] else 1))
    r = s["res"]
    if r["oxygen"] < 20 or r["food"] < 10:
        change(s, "crew", -4)
        log(s, "ALERT: Crew health declining from low supplies.")
    if r["energy"] <= 0:
        change(s, "oxygen", -3)
    if not check_end(s) and s["stage"] in (2, 3, 4, 5) and random.random() < m["chance"] * em * DIFFS[s["diff"]][0]:
        s["event"] = random.choice(EVENTS)
        log(s, "EMERGENCY ALERT: " + s["event"][0] + " DETECTED")


def advance(s):
    if busy(s):
        return
    st, m = s["stage"], s["m"]
    if st == 0:
        status(s)
        return
    if st == 1:
        change(s, "fuel", -8)
        change(s, "energy", -5)
        log(s, "Ignition! Liftoff successful.")
        tick(s)
        if not s["over"]:
            complete(s)
    elif st in (2, 5):
        s["dist_left"] = max(0, s["dist_left"] - m["step"] * ROUTES[s["route"]][0])
        tick(s, m["burn"])
        if s["over"]:
            return
        log(s, f"Distance remaining: {s['dist_left']:.0f} {m['unit']}.")
        if s["dist_left"] <= 0:
            s["dist_left"] = 0
            complete(s)
    elif st == 3:
        if not s["sited"]:
            s["sited"], s["event"], s["dec"] = True, SITE, True
            log(s, "DECISION REQUIRED: choose a landing site.")
            return
        change(s, "fuel", -8)
        log(s, "Beginning descent procedure...")
        if random.random() < 0.3:
            change(s, "hull", -10)
            log(s, "Rough landing! Hull damaged.")
        tick(s)
        if not s["over"]:
            complete(s)
    elif st == 4:
        s["explore"] += 1
        change(s, "energy", -4)
        log(s, f"Surface exploration {s['explore']}/3 complete.")
        if random.random() < 0.5:
            add_discovery(s)
        tick(s)
        if not s["over"] and s["explore"] >= 3:
            complete(s)
    check_end(s)


def launch(s):
    if busy(s):
        return
    if s["stage"] == 1:
        advance(s)
    else:
        log(s, "LAUNCH is only available during the launch stage.")


def status(s):
    if busy(s):
        return
    r = s["res"]
    if s["stage"] == 0:
        log(s, "All systems checked. Ready for launch.")
        complete(s)
    else:
        low = [k.upper() for k in RES if r[k] <= 25]
        log(s, "STATUS: " + ("CRITICAL - " + ", ".join(low) if low else "all systems nominal."))


def navigation(s):
    if busy(s):
        return
    names = list(ROUTES)
    s["route"] = names[(names.index(s["route"]) + 1) % 3]
    log(s, f"Flight path set to {s['route']}.")


def scan(s):
    if busy(s):
        return
    if s["stage"] < 2:
        log(s, "Sensors need the ship to be in flight.")
        return
    if s["psave"]:
        log(s, "Power save is ON: sensors offline.")
        return
    change(s, "energy", -3)
    if random.random() < (0.65 if s["kit"] else 0.4):
        add_discovery(s)
    else:
        log(s, "SCAN: nothing unusual detected.")
    check_end(s)


def crew(s):
    if busy(s):
        return
    change(s, "crew", 8)
    change(s, "food", -3)
    change(s, "oxygen", -2)
    log(s, f"Crew rested. Crew health {s['res']['crew']:.0f}%.")
    check_end(s)


def repair(s):
    if busy(s):
        return
    if s["psave"]:
        log(s, "Power save is ON: repair drones offline.")
        return
    if s["res"]["energy"] < 8:
        log(s, "Not enough energy to power repair drones.")
        return
    change(s, "energy", -8)
    change(s, "hull", 15)
    log(s, f"Repairs done. Hull {s['res']['hull']:.0f}%.")


def inventory(s):
    if busy(s):
        return
    log(s, "INVENTORY: " + ", ".join(f"{k.upper()} {s['res'][k]:.0f}" for k in RES))


def emergency(s):
    if busy(s):
        return
    if s["reserve"]:
        log(s, "Emergency reserves already used.")
        return
    s["reserve"] = True
    change(s, "oxygen", 20)
    change(s, "energy", 15)
    change(s, "fuel", 10)
    log(s, "Emergency reserves released: +20 oxygen, +15 energy, +10 fuel.")


def apply_effects(s, effects):
    for k, v in effects.items():
        if k == "discovery":
            add_discovery(s)
        else:
            change(s, k, v)


def resolve_event(s, i):
    name, _, opts = s["event"]
    label, safe, fail_p, fail = opts[i]
    apply_effects(s, safe)
    if random.random() < max(0, fail_p - s["skill"]):
        apply_effects(s, fail)
        log(s, f"{name}: '{label}' had complications!")
    else:
        log(s, f"{name}: '{label}' worked.")
    s["event"], s["dec"] = None, False
    check_end(s)


def results(s):
    r, n = s["res"], sum(s["done"])
    success = n / 6 * 70 + (r["hull"] + r["crew"]) / 200 * 20 + min(len(s["disc"]), 3) / 3 * 10
    if s["failed"]:
        success = min(success, 45)
    score = int(success * 10 + sum(r[k] for k in ("fuel", "oxygen", "energy", "food"))
                + len(s["disc"]) * 50 - s["day"] * 5)
    if s["failed"]:
        ending = "PARTIAL SUCCESS" if s["cause"] == "fuel" and n >= 4 else "MISSION FAILED"
    elif success >= 88 and len(s["disc"]) >= 2:
        ending = "LEGENDARY MISSION"
    elif success >= 70:
        ending = "SUCCESSFUL MISSION"
    else:
        ending = "PARTIAL SUCCESS"
    return {"mission": s["m"]["name"], "ending": ending, "text": ENDINGS[ending], "objectives": n,
            "days": s["day"], "crew_alive": r["crew"] > 0 and not s["failed"] or r["crew"] > 0,
            "crew": r["crew"], "res": dict(r), "disc": list(s["disc"]),
            "success": round(success), "score": max(0, int(score * DIFFS[s["diff"]][1])), "name": s["name"]}


def comms(s):
    if busy(s):
        return
    change(s, "energy", -2)
    if random.random() < 0.4:
        change(s, "fuel", 5)
        log(s, "COMMS: Mission Control sent an optimised burn plan (+5 fuel).")
    else:
        log(s, random.choice(["COMMS: Earth reports all clear.", "COMMS: Mission Control confirms your trajectory.",
                              "COMMS: Message from home: we are proud of you, Commander."]))
    check_end(s)


def power_save(s):
    if busy(s):
        return
    s["psave"] = not s["psave"]
    log(s, "POWER SAVE " + ("ON: energy use halved, scan/repair offline." if s["psave"] else "OFF."))
