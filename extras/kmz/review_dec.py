# Second answer check of the KMZ bank (Dec 2026): adds explanations to doubtful answers and flags three more.
import json, re, sys, os
repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = "Answer from the KMZ file ⚠ check this one"
N = {
"FIX-88": "⚠ A 0.3 mm open margin is large; burnishing only closes very small gaps. If the crown fits the die but not the tooth, the impression or die was inaccurate, so the usual answer is a new impression and remake. Burnishing is just the best of the options listed.",
"FIX-120": "⚠ The classic drawback of a zirconia core is opacity (low translucency); CAD/CAM fit is generally good. Marginal discrepancy is only the best of the options listed.",
"ORT-100": "⚠ A Class III child with a normal mandible has a deficient maxilla; the standard treatment is maxillary protraction (face mask), often with expansion. Pick face mask if it appears.",
"ORT-146": "⚠ This conflicts with ORT-124 (12-year-old, 10 mm reverse overjet → treat after growth). A 10 mm reverse overjet usually needs surgery once growth ends; 'immediately' can only mean starting the work-up or pre-surgical ortho.",
"PER-14": "⚠ Older texts blamed occlusal trauma; Carranza now says the cause of Stillman's clefts is unclear (often toothbrush trauma), and occlusal adjustment isn't proven to help.",
"PER-53": "GTR aims for regeneration (new attachment); it needs primary closure of the flap over the membrane, which is what 'primary healing' refers to.",
"PER-62": "Generalized bone loss is usually assessed with full-mouth periapicals or a panoramic; CBCT is kept for specific defects. CBCT is only the sensible option among those listed.",
"PED-6": "⚠ For multi-surface lesions in a high-risk child (heavy plaque), AAPD prefers stainless steel crowns; RMGI is the best only among the options given.",
"PED-34": "⚠ Sources differ: the hand is removed as soon as the child behaves, so many texts call HOME negative reinforcement rather than punishment. AAPD no longer recommends HOME.",
"PED-65": "⚠ ZOE resorbs more slowly than primary roots and can delay exfoliation (why iodoform pastes are preferred for pulpectomy). In a pulpotomy, ZOE is used as a sedative, sealing base over the radicular pulp.",
"REM-105": "⚠ Textbooks set the lower occlusal plane at the level of the tongue's lateral border; cheek biting is usually blamed on too little posterior overjet or a plane set too high. Treat this answer as doubtful.",
"REM-220": "⚠ With only 15–17 missing, the remaining teeth give a stable intercuspal position, and RPDs are normally made at maximum intercuspation; centric relation is used when MI is unstable or the occlusion is being rebuilt.",
}
def patch(bank):
    ids = {q["i"]: q for q in bank["q"]}
    for k, v in N.items():
        q = ids["KMZ-" + k]
        if v in q.get("n", ""): continue
        if q["c"] == "Answer from the KMZ file": q["c"] = W
        q["n"] = (q.get("n", "") + " " + v).strip()
    return bank
p = repo + "/extras/kmz/kmz.json"; b = patch(json.load(open(p, encoding="utf-8")))
json.dump(b, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
h = repo + "/index.html"; s = open(h, encoding="utf-8").read()
m = re.search(r'(<script id="bankkmz" type="application/json">)(.*?)(</script>)', s, re.S)
bb = patch(json.loads(m.group(2).replace("<\\/", "</")))
s = s[:m.start(2)] + json.dumps(bb, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + s[m.end(2):]
open(h, "w", encoding="utf-8").write(s); print("patched", len(N))
