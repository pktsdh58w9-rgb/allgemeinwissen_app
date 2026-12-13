#!/usr/bin/env python3
"""Kleiner Tracker: fuegt Mahlzeiten zur Tagesdatei hinzu und berechnet Summen.

  python3 nutrition/track.py add "Haferflocken mit Milch" --kcal 380 --protein 16 --carbs 55 --fat 9 [--fiber 6] [--sugar 12] [--date 2026-12-13] [--time 08:15]
  python3 nutrition/track.py remove <id> [--date ...]
  python3 nutrition/track.py show [--date ...]
"""
import argparse, json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Berlin")
BASE = os.path.dirname(os.path.abspath(__file__))
KEYS = ["kcal", "protein", "carbs", "fat", "fiber", "sugar"]


def path_for(date):
    return os.path.join(BASE, "days", f"{date}.json")


def load(date):
    p = path_for(date)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"date": date, "entries": [], "totals": {k: 0 for k in KEYS}}


def save(day):
    day["totals"] = {k: round(sum(e.get(k, 0) or 0 for e in day["entries"]), 1) for k in KEYS}
    day["updated"] = datetime.now(TZ).isoformat(timespec="minutes")
    with open(path_for(day["date"]), "w") as f:
        json.dump(day, f, ensure_ascii=False, indent=2)
        f.write("\n")


def show(day):
    with open(os.path.join(BASE, "goals.json")) as f:
        goals = json.load(f)
    print(f"== {day['date']} ==")
    for e in day["entries"]:
        print(f"[{e['id']}] {e['time']} {e['name']}: {e['kcal']} kcal | P {e['protein']} / KH {e['carbs']} / F {e['fat']}")
    t = day["totals"]
    for k in KEYS:
        print(f"  {k:8} {t.get(k, 0):>7} / {goals.get(k, '-')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["add", "remove", "show"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--date", default=datetime.now(TZ).strftime("%Y-%m-%d"))
    ap.add_argument("--time", default=datetime.now(TZ).strftime("%H:%M"))
    for k in KEYS:
        ap.add_argument(f"--{k}", type=float, default=0)
    a = ap.parse_args()
    day = load(a.date)
    if a.cmd == "add":
        if not a.arg:
            sys.exit("Name fehlt")
        nid = max([e["id"] for e in day["entries"]] + [0]) + 1
        day["entries"].append({"id": nid, "time": a.time, "name": a.arg, **{k: getattr(a, k) for k in KEYS}})
        save(day)
    elif a.cmd == "remove":
        day["entries"] = [e for e in day["entries"] if str(e["id"]) != a.arg]
        save(day)
    show(day)


if __name__ == "__main__":
    main()
