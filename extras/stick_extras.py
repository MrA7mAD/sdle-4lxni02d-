# Right analog stick scrolls up/down — in Game mode and on the regular screens.
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
if "/*RSTICK*/" in s: print("stick already"); sys.exit()
js = r"""/*RSTICK*/{
let last=0;
function target(){const g=document.getElementById("game"),m=document.getElementById("mini");
  if(m&&getComputedStyle(m).display!=="none"&&m.offsetParent!==null)return null;
  if(g&&g.classList.contains("on"))return g;
  const l=document.getElementById("layer");if(l&&l.innerHTML){const sc=[...l.querySelectorAll("*")].find(e=>e.scrollHeight>e.clientHeight+4&&/auto|scroll/.test(getComputedStyle(e).overflowY));if(sc)return sc}
  return document.scrollingElement||document.documentElement}
function loop(t){requestAnimationFrame(loop);const dt=Math.min(50,t-(last||t));last=t;
  const pads=navigator.getGamepads?navigator.getGamepads():[];let y=0;
  for(const p of pads){if(!p||!p.axes||p.axes.length<4)continue;const v=p.axes[3];if(Math.abs(v)>Math.abs(y))y=v}
  if(Math.abs(y)<0.18)return;const el=target();if(!el)return;
  const sp=Math.sign(y)*Math.pow((Math.abs(y)-0.18)/0.82,1.6)*1.6*dt;el.scrollTop+=sp}
requestAnimationFrame(loop);
}
"""
anchor = "showPicker();\ndbHandles();\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + js, 1)
open(p, "w", encoding="utf-8").write(s); print("stick added")
