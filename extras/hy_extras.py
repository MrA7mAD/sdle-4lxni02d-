# High-yield bank: every question repeated across the Oct, Nov and Dec 2026 recall banks, duplicates merged
# (newest version kept), sorted by how often it was asked. Rebuilt from the live banks each time (idempotent).
import json, re, sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
def bank(b):
    m = re.search(r'<script id="bank%s" type="application/json">(.*?)</script>' % b, s, re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))
B = {b: bank(b) for b in ("oct", "nov", "dec")}
secs = {b: re.search(r'"%s":\{id:"%s".*?secs:(\[\[.*?\]\])\}' % (b, b), s, re.S).group(1) for b in B}
assert secs["oct"] == secs["nov"] == secs["dec"], "specialty lists differ"
Q = {}; PRI = {"oct": 0, "nov": 1, "dec": 2}
for b, d in B.items():
    for q in d["q"]: Q[q["i"]] = (b, q)
par = {k: k for k in Q}
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
IDRE = re.compile(r"\b(?:OCT|NOV|DEC|DEEMA)[A-Z0-9]*-[A-Za-z0-9]+\b")
for k, (b, q) in Q.items():
    for r in q.get("rep", []):
        for t in IDRE.findall(r):
            if t in Q and t != k: par[f(t)] = f(k)
# same question asked in different months but not cross-linked in the banks (checked by hand, Dec 2026)
MERGE = [["NOV4-112", "DEC15D-2"], ["DEC3-22", "OCT20S-40"], ["OCT20S-34", "NOV4-59"], ["OCT20S-34", "DEC10-52"], ["OCT20A-72", "DEC10-22"], ["OCT20A-33", "NOVM-98"], ["OCT10-40", "NOVM-87"], ["NOVM-106", "DEC10-14"], ["NOV4-59", "DEC10-52"], ["DEEMA-44", "NOV4-102"], ["DEEMA-40", "NOV4-85"], ["DEEMA-21", "NOV4-84"], ["OCT10-39", "NOVA-21"], ["OCT15-21", "NOV4-55"], ["OCT14-42", "NOVF-35"], ["NOVM-199", "DEC14-5"], ["OCT14-52", "NOV4-45"], ["DEEMA-6", "NOVM-155"], ["DEEMA-20", "NOV4-83"], ["NOVM-96", "DEC3-9"], ["OCT14-86", "NOVM-23"], ["OCT10-55", "NOV4-76"], ["OCT10-51", "NOVA-1"], ["OCT10-51", "NOV4-75"], ["OCT14-73", "NOVM-170"], ["NOVM-32", "DEC13-13"], ["OCT14-3", "NOV4-56"], ["OCT15-45", "DEC10-46"], ["OCT14-51", "NOV4-44"], ["OCT14-78", "NOVM-63"], ["NOVM-179", "DEC15D-9"], ["OCT10-21", "NOV4-65"], ["NOVA-20", "DEC3-28"], ["OCT14-58", "NOVM-110"], ["OCT14-50", "NOV4-34"], ["OCT-70", "DEC14-8"], ["OCT10-21", "NOV-27"], ["OCT10-39", "NOV4-54"], ["OCT15-29", "NOV-11"], ["NOVM-37", "DEC15-10"], ["OCT14-56", "NOV4-65"], ["NOV4-65", "DEC3-28"], ["NOVM-84", "DEC3-22"], ["NOV-27", "DEC3-28"], ["DEEMA-13", "NOV4-112"], ["OCT14-54", "NOV4-59"], ["OCT14-54", "DEC10-52"], ["OCT10-11", "NOV4-59"], ["OCT10-11", "DEC10-52"], ["OCT14-56", "NOV-27"], ["NOVM-65", "DEC10-51"], ["OCT14-71", "NOV4-55"], ["OCT10-21", "NOVA-20"], ["OCT14-68", "NOV4-76"], ["NOV4-66", "DEC10-15"], ["OCT14-34", "DEC3-20"], ["OCT10-12", "NOVM-179"], ["OCT10-21", "DEC3-28"], ["NOVA-14", "DEC10-P61"], ["DEEMA-11", "NOVM-4"], ["NOVM-171", "DEC3-29"], ["DEEMA-24", "NOVA-42"], ["OCT14-56", "NOVA-20"], ["OCT10-43", "DEC3-20"], ["OCT15-21", "NOVA-35"], ["OCT20A-5", "NOVM-172"], ["OCT14-56", "DEC3-28"], ["OCT10-12", "DEC15D-9"], ["NOVM-115", "DEC10-1"], ["OCT-24", "NOVA-15"], ["NOV4-68", "DEC3-45"], ["OCT15-28", "NOVS-18"], ["NOVA-30", "DEC3-31"], ["DEEMA-14", "DEC15E-11"], ["DEEMA-20", "DEC10-P1"], ["OCT20A-80", "DEEMA-36"], ["OCT-54", "NOV-1"], ["NOV-1", "DEC3-37"], ["DEEMA-26", "DEC10-9"]]
for a, b2 in MERGE:
    if a in Q and b2 in Q: par[f(a)] = f(b2)
groups = {}
for k in Q: groups.setdefault(f(k), []).append(k)
out = []; img = {}
for g in groups.values():
    extra = set()
    for k in g:
        for r in Q[k][1].get("rep", []):
            if not any(t in Q for t in IDRE.findall(r)): extra.add(r)
    times = len(g) + len(extra)
    if times < 2: continue
    rep_id = max(g, key=lambda k: (PRI[Q[k][0]], len(Q[k][1].get("rep", [])), k))
    b, q0 = Q[rep_id]; q = dict(q0)
    others = sorted(k for k in g if k != rep_id)
    q["rep"] = (["Same question in this bank set: " + ", ".join(others)] if others else []) + sorted(extra)
    q["by"] = q0.get("by", b.capitalize()) + " · " + b.capitalize()
    q["n"] = "Asked about %d times across the Oct–Dec 2026 recalls. " % times + q0.get("n", "")
    q["_t"] = times
    for key in q0.get("pi", []) + q0.get("xi", []):
        if key in B[b]["img"]: img[key] = B[b]["img"][key]
    out.append(q)
out.sort(key=lambda q: (-q["_t"], q["s"], q["i"]))
for q in out: del q["_t"]
hy = {"q": out, "img": img}
enc = json.dumps(hy, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
tag = '<script id="bankhy" type="application/json">'
if tag in s:
    s = re.sub(r'(<script id="bankhy" type="application/json">).*?(</script>)', lambda x: x.group(1) + enc + x.group(2), s, count=1, flags=re.S)
else:
    i = s.find('<script id="bankdec"'); s = s[:i] + tag + enc + '</script>\n' + s[i:]
    n = re.search(r' "dec":\{id:"dec"', s)
    entry = (' "hy":{id:"hy",tag:"HY",name:"High-yield repeats (Oct–Dec 2026)",'
             'blurb:"Every question that came up more than once in the October, November and December 2026 recalls, duplicates merged (newest wording kept) and sorted from most to least repeated. Progress here is tracked separately from the monthly banks.",'
             'doc:"progresshy",ls:"sdle-hy-progress-v1",lss:"sdle-hy-session-v1",kindFilter:null,\n   secs:' + secs["dec"] + '},\n')
    s = s[:n.start()] + entry + s[n.start():]
    s, c = re.subn(r'const ORDER=\["dec",', 'const ORDER=["hy","dec",', s, count=1); assert c == 1
s = s.replace('(B.id==="oct"||B.id==="nov"||B.id==="dec")?srcList()', '(B.id==="oct"||B.id==="nov"||B.id==="dec"||B.id==="hy")?srcList()')
open(p, "w", encoding="utf-8").write(s)
import collections
print("High-yield:", len(out), "questions;", collections.Counter(q["i"][:3] for q in out), "top:", [(q["i"]) for q in out[:5]])
