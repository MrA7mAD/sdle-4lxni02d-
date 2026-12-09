# Adds Dr. Mariam Abdo's compilation (NOVM-*) to the November bank and marks repeats on existing questions.
import json, re, sys, random, importlib.util, os
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = sys.argv[1] if len(sys.argv) > 1 else repo + "/index.html"
sp = importlib.util.spec_from_file_location("novm", repo + "/extras/novm.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
SRC = "Dr. Mariam Abdo's compilation"
bank = json.load(open(repo + "/extras/nov.json", encoding="utf-8"))
bank["q"] = [q for q in bank["q"] if not q["i"].startswith("NOVM-")]
for q in bank["q"]:
    if q.get("rep"): q["rep"] = [r for r in q["rep"] if not r.startswith(SRC)]
    if q.get("rep") == []: del q["rep"]
items = m.NEW + m.NEW2 + m.NEW3
for d in items: d.setdefault("also", [])
for key, dates in m.INTERNAL.items():
    hit = [d for d in items if d["q"].startswith(key)]; assert len(hit) == 1, key
    hit[0]["also"] += dates
rng = random.Random(1209); seen = set()
for k, d in enumerate(items, 1):
    assert d["q"] not in seen, d["q"]; seen.add(d["q"])
    o = d["o"]; assert len(o) >= 2 and len(set(o)) == len(o), d["q"]
    idx = list(range(len(o))); rng.shuffle(idx); qid = "NOVM-%d" % k
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer marked in the recall"), "by": "Dr. Mariam Abdo · Telegram Nov 2026",
         "n": "From Dr. Mariam Abdo's Telegram compilation of November 2026 recalls (" + d["d"] + ")." + d.get("n_extra", "")}
    if d["also"]: q["rep"] = [SRC + " — " + x for x in dict.fromkeys(d["also"])]
    bank["q"].append(q)
reps = {}
for R in (m.REP, m.REP2, m.REP3):
    for k, v in R.items(): reps.setdefault(k, []).extend(v)
ids = {q["i"]: q for q in bank["q"]}
for k, v in reps.items():
    q = ids[k]; q.setdefault("rep", [])
    q["rep"] += [SRC + " — " + x for x in dict.fromkeys(v)]
json.dump(bank, open(repo + "/extras/nov.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
s = open(html, encoding="utf-8").read()
payload = json.dumps(bank, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
s, n = re.subn(r'(<script id="banknov" type="application/json">).*?(</script>)', lambda mm: mm.group(1) + payload + mm.group(2), s, count=1, flags=re.S); assert n == 1
for q_ in ("\\'", "'"):
    old = "Alotaibi" + q_ + "s recall and Dr. Fhd" + q_ + "s November quiz,"
    if old in s: s = s.replace(old, "Alotaibi" + q_ + "s recall, Dr. Fhd" + q_ + "s November quiz and Dr. Mariam Abdo" + q_ + "s Telegram compilation,", 1)
open(html, "w", encoding="utf-8").write(s)
print(len(bank["q"]), "November questions;", len(items), "new from Dr. Mariam Abdo;", len(reps), "existing questions marked as repeated")
