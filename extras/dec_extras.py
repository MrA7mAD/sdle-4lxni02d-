# Builds the December 2026 Recalls bank from extras/dec.py and adds/replaces it in index.html (idempotent).
# Also marks November questions that were asked again in December.
import json, re, sys, random, importlib.util, os
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = sys.argv[1] if len(sys.argv) > 1 else repo + "/index.html"
sp = importlib.util.spec_from_file_location("dec", repo + "/extras/dec.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
s = open(html, encoding="utf-8").read()
mm = re.search(r'(<script id="banknov" type="application/json">)(.*?)(</script>)', s, re.S); assert mm
nov = json.loads(mm.group(2).replace("<\\/", "</")); nid = {q["i"]: q for q in nov["q"]}
TAG = "December 2026 — "
for q in nov["q"]:
    if q.get("rep"): q["rep"] = [r for r in q["rep"] if not r.startswith(TAG)] or None
    if "rep" in q and not q["rep"]: del q["rep"]
def resolve(x):
    if x in nid: return x
    hit = [q["i"] for q in nov["q"] if q["q"].startswith(x)]; assert len(hit) == 1, x; return hit[0]
rng = random.Random(1203); bank = {"q": [], "img": {}}
for d in m.D:
    k = d["k"]; qid = "DEC3-%d" % k[0]; o = d["o"]; assert len(set(o)) == len(o)
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer marked in the source file"), "by": "3 Dec exam",
         "n": "From the '03 December 2026' SDLE review file (Q" + ", Q".join(map(str, k)) + ")." + d.get("n", "")}
    rep = []
    if len(k) > 1: rep.append("3 Dec exam — recalled %d times in the same file" % len(k))
    for x in sum((m.NOV.get(i, []) for i in k), []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nq = nid[i]; nq.setdefault("rep", []); nq["rep"].append(TAG + "3 Dec exam (" + qid + ")")
    if rep: q["rep"] = list(dict.fromkeys(rep))
    bank["q"].append(q)
for d in m.D10:
    k = d["k"]; qid = "DEC10-%d" % k[0]; o = d["o"]; assert len(set(o)) == len(o)
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "10 Dec exam",
         "n": "From the 10 December 2026 exam recall shared by Ahmad Abdullah (item " + str(k[0]) + ")."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "10 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
import io, base64
from PIL import Image
for d in m.D10B:
    qid = "DEC10-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    src = "the 'SDLE | 10 December 2026' revision file (Q" + d["k"][1:] + ")" if d["k"][0] == "P" else "a typed list of 10 Dec exam questions (item " + d["k"][1:] + ")"
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the source"), "by": "10 Dec exam", "n": "From " + src + "."}
    if d.get("img"):
        im = Image.open(repo + "/" + d["img"]).convert("RGB"); im.thumbnail((900, 900)); buf = io.BytesIO(); im.save(buf, "WEBP", quality=80)
        bank["img"][qid + "_0"] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(); q["pi"] = [qid + "_0"]
    rep = ["10 Dec exam — " + a for a in d.get("also", [])]
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "10 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D12:
    qid = "DEC12-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "12 Dec exam", "n": "From a scanned 12 December 2026 exam recall."}
    if d.get("img"):
        im = Image.open(repo + "/" + d["img"]).convert("RGB"); im.thumbnail((900, 900)); buf = io.BytesIO(); im.save(buf, "WEBP", quality=80)
        bank["img"][qid + "_0"] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(); q["pi"] = [qid + "_0"]
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "12 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D13:
    qid = "DEC13-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall sheet"), "by": "13 Dec exam", "n": "From the 13 December 2026 recalled-questions sheet (Q" + d["k"] + ")."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "13 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D14:
    qid = "DEC14-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "14 Dec exam", "n": "From a 14 December 2026 exam recall (item " + d["k"] + ")."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "14 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D15:
    qid = "DEC15-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "15 Dec exam", "n": "From a 15 December 2026 exam recall (item " + d["k"] + ")."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "15 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D15B:
    qid = "DEC15B-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "15 Dec exam", "n": "From a second 15 December 2026 exam recall (item " + d["k"] + ")."}
    bank["q"].append(q)
for d in m.D15C:
    qid = "DEC15C-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "15 Dec exam", "n": "From a third 15 December 2026 exam recall (item " + d["k"] + ")."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "15 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D15D:
    qid = "DEC15D-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "15 Dec exam", "n": "From candidates' WhatsApp recalls of the 15 December 2026 exam."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "15 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D15E:
    qid = "DEC15E-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer from the friend's answer key"), "by": "15 Dec exam", "n": "From a friend's polished 15 December 2026 post-exam recall answer key (Q" + d["k"] + ")."}
    rep = ["15 Dec exam — same key, " + a for a in d.get("also", [])]
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "15 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D17:
    qid = "DEC17-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "17 Dec exam", "n": "From a 17 December 2026 exam recall (item " + d["k"] + ")."}
    rep = []
    for x in d.get("nov", []):
        i = resolve(x); rep.append("November 2026 recalls (" + i + ")")
        nid[i].setdefault("rep", []); nid[i]["rep"].append(TAG + "17 Dec exam (" + qid + ")")
    if rep: q["rep"] = rep
    bank["q"].append(q)
for d in m.D17B:
    qid = "DEC17B-" + d["k"]; o = d["o"]; assert len(set(o)) == len(o), qid
    if d.get("card"):
        bank["q"].append({"i": qid, "s": d["s"], "q": d["q"], "o": o, "a": [0], "k": "card", "c": d.get("c", ""), "by": "17 Dec exam", "n": "From a second 17 December 2026 exam recall (item " + d["k"] + ")."}); continue
    idx = list(range(len(o))); rng.shuffle(idx)
    q = {"i": qid, "s": d["s"], "q": d["q"], "o": [o[i] for i in idx], "a": [idx.index(0)], "k": "mcq", "e": d["e"],
         "c": d.get("c", "Answer given in the recall"), "by": "17 Dec exam", "n": "From a second 17 December 2026 exam recall (item " + d["k"] + ")."}
    bank["q"].append(q)
did = {q["i"]: q for q in bank["q"]}
for k, v in m.REP17B.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("17 Dec exam (" + v + ")")
for k, v in m.REP17.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("17 Dec exam (" + v + ")")
for k, v in m.REP15E.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("15 Dec exam (" + v + ")")
for k, v in m.REP15D.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("15 Dec exam (" + v + ")")
for k, v in m.REP15C.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("15 Dec exam (" + v + ")")
for k, v in m.REP15B.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("15 Dec exam (" + v + ")")
for k, v in m.REP15.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("15 Dec exam (" + v + ")")
for k, v in m.REP14.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("14 Dec exam (" + v + ")")
for k, v in m.REP12.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("12 Dec exam (" + v + ")")
for k, v in m.REP10B.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("10 Dec exam (" + v + ")")
for k, v in m.NOTE10B.items(): did[k]["c"] += v
for k, v in m.REP10.items():
    did[k].setdefault("rep", []); did[k]["rep"].append("10 Dec exam (item " + v + ")")
json.dump(bank, open(repo + "/extras/dec.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
enc = lambda b: json.dumps(b, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
s = s[:mm.start(2)] + enc(nov) + s[mm.end(2):]
open(repo + "/extras/nov.json", "w", encoding="utf-8").write(json.dumps(nov, ensure_ascii=False, separators=(",", ":")))
tag = '<script id="bankdec" type="application/json">'
if tag in s:
    s = re.sub(r'(<script id="bankdec" type="application/json">).*?(</script>)', lambda x: x.group(1) + enc(bank) + x.group(2), s, count=1, flags=re.S)
else:
    i = s.find('<script id="banknov"'); s = s[:i] + tag + enc(bank) + '</script>\n' + s[i:]
    n = re.search(r'"nov":\{id:"nov".*?secs:(\[\[.*?\]\])\},', s, re.S); assert n
    entry = (' "dec":{id:"dec",tag:"Dec",name:"December 2026 Recalls",'
             'blurb:"Recalls from the December 2026 exams: the 3, 10, 12, 13, 14, 15 and 17 Dec exam recalls, as multiple choice. Questions asked again are tagged as repeated, including ones from November.",'
             'doc:"progressdec",ls:"sdle-dec26-progress-v1",lss:"sdle-dec26-session-v1",kindFilter:null,\n   secs:' + n.group(1) + '},\n')
    s = s[:n.start()] + entry + s[n.start():]
    s, c = re.subn(r'const ORDER=\["nov",', 'const ORDER=["dec","nov",', s, count=1); assert c == 1
s = s.replace('(B.id==="oct"||B.id==="nov")?srcList()', '(B.id==="oct"||B.id==="nov"||B.id==="dec")?srcList()')
s = s.replace(r'k.match(/^(\d+) (Oct|Nov)/)', r'k.match(/^(\d+) (Oct|Nov|Dec)/)')
open(html, "w", encoding="utf-8").write(s)
print("December bank:", len(bank["q"]), "questions;", sum(1 for q in bank["q"] if any(r.startswith("November") for r in q.get("rep", []))), "also asked in November")
