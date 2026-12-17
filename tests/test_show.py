"""Run with: npm test. Uses a stand-in for Claude, so it costs nothing and needs no connection."""
import json, os, re, sys, tempfile, time, unittest
os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp()); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from show import engine as E, program as PR, script, viewers, writer
def claude(answers):
    L = list(answers); return lambda body: {"stop_reason": "end_turn", "usage": {"input_tokens": 1000, "output_tokens": 500}, "content": [{"type": "text", "text": json.dumps(L.pop(0))}]}
say = lambda t, **k: {"who": "desire", "text": t, "mood": "warm", "look": "cam", "act": "", "do": "", "arg": ""} | k
cue = lambda d, a="": {"who": "do", "text": "", "mood": "plain", "look": "cam", "act": "", "do": d, "arg": a}
NEW = {"title": "Corn Fritters for the Undecided", "serves": "Serves 2", "ingredients": [{"amount": "1 cup (150 g)", "item": "corn"}, {"amount": "1", "item": "egg"}, {"amount": "½ cup (60 g)", "item": "flour"}], "steps": [{"title": "Mix", "text": "Stir it all together.", "time": "", "heat": "", "until": ""}, {"title": "Fry", "text": "Spoon into hot oil and fry until gold.", "time": "3 min a side", "heat": "Medium", "until": "Gold"}], "allergens": "egg, wheat", "letter": {"text": "", "signed": ""}, "flags": [], "remember": "", "gags": [],
       "lines": [say("You can't decide between sweet and savory this morning, and I'm not going to push you. This one goes both ways and nobody's talking about it."), cue("show", "i"), say("Corn, an egg, a little flour, and that's a whole plan. I've started marriages with a lot less than that in the house, and one of them had a garage."), cue("show", "s0"), say("Stir it until it only just agrees with itself, and then you quit. Walk away from the bowl like you've got somewhere better to be.", act="whisk"), cue("show", "s1"), say("Now the oil's hot, and you let them down gently, a spoon at a time. Three minutes, and you turn them over. Don't fuss at them. They know what they're doing in there, even if you don't."), cue("hide"), say("Look at you. You had a can of corn and a bad mood, and now you've got breakfast. Salt on half of them and syrup on the other half, and you never have to choose a thing.")]}
FINE = {k: False for k in ("unsafe_food", "wont_work", "harmful_advice", "unkind", "too_blue", "off_show")} | {"reason": ""}


class Show(unittest.TestCase):
    @classmethod
    def setUpClass(c): E.setup(PR); c.P = E.P; c.P.stock()
    def tearDown(s): writer.SEND[0] = None

    def test_recipe_box(s):
        R = PR.box(); s.assertGreaterEqual(len(R), 25); s.assertEqual(len({r["title"] for r in R}), len(R))
        for r in R:
            x = PR.cooked(r); s.assertTrue(r["allergens"], r["title"]); shown = [l["arg"].split()[0] for l in x["lines"] if l.get("do") == "show"]; s.assertEqual(shown, ["i"] + [f"s{i}" for i in range(len(r["steps"]))]); PR.danger(x["panels"], " ".join(l.get("text", "") for l in x["lines"]))
            for a, b in r["rows"]: s.assertLess(len(a), 26, a); s.assertLess(len(b), 48, b)
            for p in x["panels"].values(): s.assertLess(len(p.get("text", "")), 215, r["title"])
            s.assertNotRegex(" ".join(l.get("say", "") for l in x["lines"]), r"[½¼¾⅓⅔°]")
    def test_soft_eggs_and_rice_come_with_a_warning(s):
        R = {r["title"]: " ".join(x["text"] for x in r["steps"]) for r in PR.box()}; s.assertIn("firm", R["The Five-Minute Scramble"]); s.assertIn("fridge within an hour", R["Leftovers With Potential"]); s.assertIn("firm yolks", R["Hot Mess Eggs"])
    def test_every_script_reads(s):
        d = os.path.join(E.ROOT, "episodes", "shelf"); L = [script.load(os.path.join(d, f)) for f in os.listdir(d)]; s.assertGreater(len(L), 30)
        for x in L:
            if x["kind"] == "letters":
                p = next(p for p in x["panels"].values()); s.assertIn("written for the show", p["note"]); read = re.sub(r"\W+", " ", " ".join(l.get("text", "") for l in x["lines"])).lower(); s.assertIn(re.sub(r"\W+", " ", p["text"]).lower().strip(), read, x["title"])
            if x["kind"] == "dish": s.assertTrue(x["sources"])
    def test_claude_writes_and_is_checked(s):
        writer.SEND[0] = claude([NEW, FINE]); x = s.P.write("recipe", "corn fritters"); s.assertEqual(set(x["panels"]), {"i", "s0", "s1"})
        for change in ({"ingredients": NEW["ingredients"] + [{"amount": "2", "item": "chicken thighs"}]}, {"steps": NEW["steps"] + [{"title": "Rest", "text": "Leave it.", "time": "", "heat": "", "until": ""}]}):
            writer.SEND[0] = claude([{**NEW, **change}, FINE])
            with s.assertRaises(script.Bad): s.P.write("recipe", "corn fritters")
        writer.SEND[0] = claude([NEW, {**FINE, "wont_work": True, "reason": "no liquid"}])
        with s.assertRaises(script.Bad): s.P.write("recipe", "corn fritters")
    def test_questions(s):
        E.S["chat"] = True; s.addCleanup(E.S.__setitem__, "chat", False); sub = lambda t, who: E.room.submit(who, "JaneDoe1987", t)[0]; s.assertEqual(sub("!ask he texted me after nine days, what do I do?", "a"), "ready"); s.assertEqual(sub("!ask my boyfriend hits me", "b"), "help"); s.assertEqual(sub("!ask I want to kill myself", "c"), "help"); s.assertEqual(sub("!ask my mom has cancer", "d"), "care"); s.assertEqual(sub("!ask I'm 14 and I like a boy", "e"), "hold"); s.assertEqual(sub("!ask fuck off", "f"), "rejected")
        E.PULSE["at"] = time.time(); s.P.answer_plain(); r = [dict(x) for x in s.P.mem.q("SELECT * FROM questions WHERE who='a'")][0]; s.assertEqual(r["status"], "made", r["why"]); x = next(q["seg"] for q in E.QUEUE if q["seg"]["kind"] == "ask"); s.assertTrue(any(l.get("arg") == "phone" for l in x["lines"])); E.PULSE["at"] = 0
        for who in "bcdef": s.assertNotEqual([dict(x) for x in s.P.mem.q("SELECT * FROM questions WHERE who=?", who)][:1] and [dict(x) for x in s.P.mem.q("SELECT * FROM questions WHERE who=?", who)][0]["status"], "made")
    def test_the_website_box_waits_for_her(s):
        R = E.room; S = E.S; R.mem.do("DELETE FROM questions"); R.out.clear(); web = lambda t, who: R.submit("web-" + who, "Rosa", t, "web")[0]; S["chat"] = False
        s.assertEqual(R.submit("x", "Al", "!ask should I text him?")[0], "ignored", "the chat is off"); s.assertEqual(web("He folds his pizza. Can I marry him?", "1"), "ready"); s.assertEqual(web("She never says good morning. What do I do?", "2"), "ready"); s.assertEqual(web("my husband hits me", "3"), "help")
        R.mem.do("UPDATE questions SET at=at-?", 2 * 86400); R.tidy(); s.assertEqual(len(R.waiting()), 2, "they keep for days"); s.assertEqual([r["status"] for r in R.mem.q("SELECT status FROM questions WHERE status='help'")], ["help"])
        E.QUEUE.clear(); E.PULSE["at"] = time.time(); s.P.answer_plain(); s.P.answer_plain(); Q = [q["seg"] for q in E.QUEUE if q["seg"]["kind"] == "ask"]; s.assertEqual(len(Q), 1, "one at a time"); s.assertIn("pizza", " ".join(l.get("text", "") for l in Q[0]["lines"]))
        R.out.clear(); r = R.next(); s.assertIn("pizza", r["text"], "one she never got to goes back in line"); R.mem.do("UPDATE questions SET status='aired', done=? WHERE n=?", time.time(), r["n"]); s.assertIsNone(R.next(), "not two in a row")
        R.mem.do("UPDATE questions SET done=done-? WHERE status='aired'", 26 * 60); s.assertIn("good morning", R.next()["text"]); R.mem.do("UPDATE questions SET at=at-?", 8 * 86400); R.tidy(); s.assertEqual(R.waiting(), []); s.assertFalse(R.mem.q("SELECT 1 FROM questions WHERE (text!='' OR name!='') AND status!='help'")); R.mem.do("DELETE FROM questions"); E.QUEUE.clear(); E.PULSE["at"] = 0
    def test_collecting_from_the_box(s):
        import http.server, threading; got = []
        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(h): got.append((h.headers["x-show"], h.headers["x-show-key"], json.loads(h.rfile.read(int(h.headers["content-length"]))))); b = json.dumps({"questions": [{"who": "a1", "name": "Bo", "text": "He salts his cereal. Is that a sign?"}]}).encode(); h.send_response(200); h.send_header("content-length", str(len(b))); h.end_headers(); h.wfile.write(b)
            def log_message(*a): pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); was = E.S["web_questions"], viewers.settings.keep
        try: viewers.settings.keep = lambda k, v: os.environ.__setitem__(k, v); os.environ.pop("SHOW_WEB_KEY", None); E.S["web_questions"] = f"http://127.0.0.1:{srv.server_port}/"; viewers.collect(E.room, E.S); viewers.collect(E.room, E.S)
        finally: E.S["web_questions"], viewers.settings.keep = was; srv.shutdown(); os.environ.pop("SHOW_WEB_KEY", None)
        s.assertEqual(got[0][0], "desire"); s.assertRegex(got[0][1], r"^[\w-]{40,100}$"); s.assertEqual(got[0][1], got[1][1]); s.assertEqual([r["text"] for r in E.room.waiting()], ["He salts his cereal. Is that a sign?"]); E.room.mem.do("DELETE FROM questions")
    def test_nobody_is_sent_to_the_chat(s):
        for d, _, F in os.walk(E.ROOT):
            for f in F:
                if f in ("lines.py", "index.html", "site.js") or "shelf" in d:
                    with open(os.path.join(d, f), encoding="utf-8") as h: t = h.read()
                    s.assertNotRegex(t, r"(?i)exclamation mark|!ask|live chat", f)
    def test_mostly_cooking(s):
        E.QUEUE.clear(); E.NOW.update(air=None); real = time.time; c = [real()]; time.time = lambda: c[0]; T = {}; air = ""
        try:
            while sum(T.values()) < 6 * 3600: E.PULSE["at"] = c[0]; q = E.after(air); E.give(q); d = E.length(q["seg"]); E.aired(q["air"]); air = q["air"]; k = q["seg"]["kind"]; T[k] = T.get(k, 0) + d; c[0] += d
        finally: time.time = real; E.PULSE["at"] = 0; E.QUEUE.clear()
        share = sum(v for k, v in T.items() if k in (*PR.COOK, "burnt", "technique", "pantry", "dish")) / sum(T.values()); print(f"\ncooking: {share:.0%}"); s.assertGreater(share, .62)
    def test_a_day_on_air(s):
        E.QUEUE.clear(); E.NOW.update(air=None); real = time.time; clock = [real()]; time.time = lambda: clock[0]; seen, total, air = [], 0., ""
        try:
            for slot in (0, 6 * 3600):                                                           # 6 AM and noon, 50 minutes each, the way the network runs it
                clock[0] += slot; t = 0
                while t < 50 * 60: E.PULSE["at"] = clock[0]; q = E.after(air); E.give(q); d = E.length(q["seg"]); E.aired(q["air"]); air = q["air"]; seen.append((q["seg"]["kind"], q["seg"]["id"])); clock[0] += d; t += d
        finally: time.time = real; E.PULSE["at"] = 0
        feat = [i for k, i in seen if k in E.P.FEATURES]; kinds = [k for k, _ in seen if k in E.P.FEATURES]; print(f"\n2 slots: {len(feat)} parts, {len(set(feat))} different. First hour: {kinds[:12]}"); one = feat[:len(feat) // 2]; s.assertEqual(len(one), len(set(one)), "nothing repeats inside a slot"); s.assertGreater(len(set(feat)), len(feat) * .75); s.assertLess(sum(a == b for a, b in zip(kinds, kinds[1:])), len(kinds) * .12)
if __name__ == "__main__": unittest.main()
