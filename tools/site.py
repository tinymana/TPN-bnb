"""Makes site/data.json from the recipe box and the scripts.   python tools/site.py"""
import glob, json, os, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, ROOT); os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp())
from show import program as P, script
# how somebody's feeling -> the recipes for it
MOOD = {"heartbroken": ["The Week After Soup", "Cinnamon Toast for the Brokenhearted", "Grilled Cheese, No Questions", "The Long Hug", "Rice and Patience", "The Stovetop Mac", "The Quiet One"], "furious": ["Shredded", "Pink and Furious", "Salt, Lime, Attitude", "Slept On It", "Day-Old Love", "The Getaway Burrito", "The Cold Shoulder"], "in a rush": ["The Five-Minute Scramble", "Slept On It", "Leftovers With Potential", "Salt, Lime, Attitude", "Pink and Furious", "The Getaway Burrito", "The Sensible Egg"], "in love": ["The Big Dramatic Pancake", "The Friday Waffle", "Peach, Please", "Fun Guys", "The Make-Up Pancakes", "Hot Mess Eggs"], "on my own": ["Fold Him", "One Mug, No Witnesses", "The Sensible Egg", "Cinnamon Toast for the Brokenhearted", "The Five-Minute Scramble", "Salt, Lime, Attitude"], "sorry": ["The Make-Up Pancakes", "The Friday Waffle", "Gone Soft", "Second Chance Muffins", "Day-Old Love"], "feeding a crowd": ["What's in There Anyway", "Corn and Circumstance", "Drop Everything Biscuits", "The Second Chance Muffins", "Gone Soft", "Clusters", "The Quiet One"]}
R = [{"id": "".join(c if c.isalnum() else "-" for c in r["title"].lower()).strip("-").replace("--", "-"), "title": r["title"], "kind": r["kind"], "sub": r["sub"], "time": r["time"], "in": r["in"], "out": r["out"], "rows": r["rows"], "steps": [{k: s[k] for k in ("title", "text", "time", "heat", "until", "say")} for s in r["steps"]], "allergens": r["allergens"]} for r in P.box()]; names = {r["title"] for r in R}; MOOD = {k: [("The " + t if "The " + t in names else t) for t in v] for k, v in MOOD.items()}
for k, v in MOOD.items():
    for t in v: assert t in names, (k, t)
L, F = [], []
for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "shelf", "*.txt"))):
    s = script.load(f)
    if s["kind"] == "letters": p = next(iter(s["panels"].values())); T = [l["text"] for l in s["lines"] if l["who"] != "do"]; i = next(i for i, l in enumerate([l for l in s["lines"] if l["who"] != "do"]) if l["look"] == "card"); L.append({"title": s["title"], "text": p["text"], "from": p["from"], "answer": T[i + 1:]})
    if s["kind"] == "flags":
        p = next(iter(s["panels"].values())); V = [l["text"] for l in s["lines"] if l["who"] != "do" and l["look"] == "card"]
        for (c, t), v in zip(p["rows"], V): F.append({"c": c, "t": t, "v": v})
json.dump({"recipes": R, "moods": MOOD, "letters": L, "flags": F}, open(os.path.join(ROOT, "site", "data.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(len(R), "recipes,", len(L), "letters,", len(F), "flags")
