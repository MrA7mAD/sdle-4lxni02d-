# Study screen shortcuts: E = next question, Q = previous, R = bookmark (in addition to the arrows and S).
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
if "/*QER-KEYS*/" in s: print("keys already"); sys.exit()
old = 'const k=e.key.toLowerCase(),qi=S.ids[S.idx],q=Q[qi],perm=permOf(qi);\n  if(q.k==="card"){'
assert s.count(old) == 1, "quiz keydown not found"
new = old.replace('\n  if(q.k==="card"){', '\n  /*QER-KEYS*/if(k==="e"){if(S.idx<S.ids.length-1)move(1);e.preventDefault();return}if(k==="q"){move(-1);e.preventDefault();return}if(k==="r"){const b=$("#bm");if(b)b.click();e.preventDefault();return}\n  if(q.k==="card"){')
s = s.replace(old, new, 1)
h = "' · <kbd>←</kbd><kbd>→</kbd> move · <kbd>S</kbd> save</span>'"
if h in s: s = s.replace(h, "' · <kbd>Q</kbd><kbd>E</kbd> or <kbd>←</kbd><kbd>→</kbd> move · <kbd>R</kbd> or <kbd>S</kbd> bookmark</span>'", 1)
open(p, "w", encoding="utf-8").write(s); print("keys added")
