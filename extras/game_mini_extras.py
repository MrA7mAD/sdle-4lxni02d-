# Game mode mini-games: Road Dodge, Flap, Slingshot, Plaque Invaders.
# Touch, keyboard and controller all work; hints follow whichever was used last.
# Opened from the 🕹 button / X (controller) / M (keyboard) during questions, from the menu,
# or offered automatically every 30 answered questions. Idempotent.
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
if "/*GAME-MINI*/" in s:
    print("mini-games already present"); sys.exit(0)
def sub1(old, new):
    global s
    if new in s and old not in s.replace(new, ""):
        return  # hook already applied
    assert s.count(old) == 1, "anchor not found once: " + old[:70]
    s = s.replace(old, new, 1)

# ---- hooks into the game block ----
sub1('{k:"fix",t:"✖ Fix my mistakes",s:fixLabel()},',
     '{k:"fix",t:"✖ Fix my mistakes",s:fixLabel()},\n   {k:"mini",t:"🕹 Mini-games",s:"Road Dodge · Flap · Slingshot · Plaque Invaders"},')
sub1('function startRun(mode){', 'function startRun(mode){if(mode==="mini"){window.openMiniPicker&&openMiniPicker(false);return}')
sub1('function next(){const r=G.run;', 'function next(){const r=G.run;if((G.qc||0)>=30&&r.ans!=null&&window.openMiniPicker){G.qc=0;G.afterMini=1;return openMiniPicker(true)}')
sub1('if(b==="A")return answer(G.sel);if(b==="Y")', 'if(b==="X"){window.openMiniPicker&&openMiniPicker(false);return}if(b==="A")return answer(G.sel);if(b==="Y")')
sub1('    if(b==="A")return next();', '    if(b==="X"){window.openMiniPicker&&openMiniPicker(false);return}\n    if(b==="A")return next();')
sub1('let b=m[k];const lk=(k||"").toLowerCase();', 'let b=m[k];const lk=(k||"").toLowerCase();if(!b&&lk==="m"&&G.scr==="q")b="X";')
sub1("'<span>🔥 '+r.streak+'</span><span>⭐ '+r.score.toLocaleString()+'</span></div>';",
     "'<span>🔥 '+r.streak+'</span><span>⭐ '+r.score.toLocaleString()+'</span><span class=\"gminib\" data-mini title=\"Mini-game (X / M)\">🕹</span></div>';")
sub1('r.ans=oi;r.n++;', 'r.ans=oi;r.n++;G.qc=(G.qc||0)+1;')
sub1('function closeGame(){', '''window.__G={get G(){return G},drawQ:()=>drawQ(),next:()=>next(),drawMenu:()=>drawMenu(),toastG:m=>toastG(m),GS,gsave:()=>gsave(),lvl};
function closeGame(){window.closeMini&&closeMini(true);''')

css = r"""
<style>/*GAME-MINI-CSS*/
#game .gminib{cursor:pointer;padding:2px 8px;border-radius:10px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12)}
#mini{position:fixed;inset:0;z-index:9200;display:none;background:#070b14;color:#e7eef6;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-user-select:none;user-select:none;touch-action:none}
#mini.on{display:block}
#mini canvas{position:absolute;inset:0;width:100%;height:100%}
#mini .mpk{position:absolute;inset:0;overflow:auto;display:flex;flex-direction:column;align-items:center;padding:6vh 20px 30px;background:radial-gradient(90% 70% at 50% 0%,#1a2445,#070b14 70%)}
#mini h2{font-size:clamp(28px,4vw,46px);margin:0 0 6px;font-weight:800;background:linear-gradient(90deg,#9ad4ec,#bfb2ff);-webkit-background-clip:text;background-clip:text;color:transparent}
#mini .msub{color:#9fb0c3;margin:0 0 3vh;text-align:center}
#mini .mlist{display:grid;gap:12px;width:100%;max-width:560px}
#mini .mit{display:flex;gap:14px;align-items:center;padding:14px 18px;border-radius:16px;background:rgba(255,255,255,.05);border:1.5px solid rgba(255,255,255,.08);cursor:pointer;transition:transform .2s,border-color .2s,background .2s}
#mini .mit.sel{border-color:rgba(154,212,236,.8);background:rgba(124,198,228,.12);transform:translateY(-2px)}
#mini .mit .ic{font-size:30px;width:42px;text-align:center}
#mini .mit b{font-size:19px}#mini .mit small{display:block;color:#9fb0c3;font-size:13px;margin-top:2px}
#mini .mit .best{margin-left:auto;color:#f3d77e;font-size:13px;white-space:nowrap}
#mini .mhint{margin-top:auto;padding-top:18px;color:#8596aa;font-size:14px;text-align:center}
</style>
"""
import os
mjs=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"matter.min.js"),encoding="utf-8").read()
assert "</script" not in mjs
sub1("</head>", css + "<script>/*MATTER-JS*/" + mjs + "</script>\n</head>")

js = r"""
/*GAME-MINI*/
{
const GG=()=>window.__G;
let root=null,cv=null,cx=null,W=0,H=0,DPR=1,raf=0,last=0,cur=null,pick=null,brk=false;
// ---------------- input (touch / keyboard / controller) ----------------
const IN={l:0,r:0,u:0,d:0,a:0,b:0,aP:0,bP:0,last:"keys",tx:null,ty:null,down:0,downP:0,upP:0,sx:0,sy:0};
const KEYS={};let padPrev={a:0,b:0,u:0,d:0,l:0,r:0};
function readPad(){const o={a:0,b:0,u:0,d:0,l:0,r:0,ax:0,ay:0};for(const gp of navigator.getGamepads?navigator.getGamepads():[]){if(!gp)continue;const bt=i=>gp.buttons[i]&&(gp.buttons[i].pressed||gp.buttons[i].value>.5);
  if(bt(0)||bt(7)||bt(5))o.a=1;if(bt(1))o.b=1;if(bt(12))o.u=1;if(bt(13))o.d=1;if(bt(14))o.l=1;if(bt(15))o.r=1;const ax=gp.axes||[];o.ax=Math.abs(ax[0])>.25?ax[0]:0;o.ay=Math.abs(ax[1])>.25?ax[1]:0;if(o.ax<-.5)o.l=1;if(o.ax>.5)o.r=1;if(o.ay<-.5)o.u=1;if(o.ay>.5)o.d=1}return o}
function gather(){const p=readPad();const any=p.a||p.b||p.u||p.d||p.l||p.r||p.ax||p.ay;if(any)IN.last="pad";
  const k=c=>KEYS[c]?1:0;const ka=k(" ")||k("Enter")||k("w")||k("ArrowUp")&&cur&&cur.id==="flap";
  const a=p.a||k(" ")||k("Enter")||(cur&&cur.id==="flap"&&(k("ArrowUp")||k("w")))||(IN.down&&cur&&cur.id!=="sling"&&cur.id!=="road"?1:0);
  const b=p.b||k("Escape");IN.aP=(a&&!IN.a)||IN.kA;IN.bP=(b&&!IN.b)||IN.kB;IN.kA=0;IN.kB=0;IN.a=a;IN.b=b;
  IN.l=p.l||k("ArrowLeft")||k("a");IN.r=p.r||k("ArrowRight")||k("d");IN.u=p.u||k("ArrowUp")||k("w");IN.d=p.d||k("ArrowDown")||k("s");IN.ax=p.ax;IN.ay=p.ay;
  IN.nav={u:p.u&&!padPrev.u,d:p.d&&!padPrev.d,l:p.l&&!padPrev.l,r:p.r&&!padPrev.r};padPrev=p}
function onKey(e){if(!root||!root.classList.contains("on"))return;const k=e.key.length===1?e.key.toLowerCase():e.key;
  if(e.type==="keydown"){if(!KEYS[k])IN.last="keys";if(!e.repeat&&!pick){if(k===" "||k==="Enter"||(cur&&cur.id==="flap"&&(k==="ArrowUp"||k==="w")))IN.kA=1;if(k==="Escape")IN.kB=1}KEYS[k]=1;if(pick)pickKey(k);}else delete KEYS[k];
  if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"," ","Enter","Escape","Backspace"].includes(e.key)||/^[a-z]$/.test(k)){e.preventDefault()}e.stopImmediatePropagation()}
window.addEventListener("keydown",onKey,true);window.addEventListener("keyup",onKey,true);
function ptr(e){const r=cv.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]}
// ---------------- shell ----------------
document.addEventListener("click",e=>{if(e.target.closest&&e.target.closest("[data-mini]")){IN.last="touch";openMiniPicker(false)}});
const GAMES={};const best=id=>((GG().GS.mini||{})[id]||0);
function mk(){if(root)return;root=document.createElement("div");root.id="mini";root.innerHTML='<canvas></canvas><div class="mpk" hidden></div>';document.body.appendChild(root);
  cv=root.querySelector("canvas");cx=cv.getContext("2d");
  cv.addEventListener("pointerdown",e=>{IN.last="touch";IN.down=1;IN.downP=1;[IN.tx,IN.ty]=ptr(e);[IN.sx,IN.sy]=[IN.tx,IN.ty];cv.setPointerCapture(e.pointerId)});
  cv.addEventListener("pointermove",e=>{if(IN.down)[IN.tx,IN.ty]=ptr(e)});
  const up=e=>{if(!IN.down)return;IN.down=0;IN.upP=1};cv.addEventListener("pointerup",up);cv.addEventListener("pointercancel",up);
  root.querySelector(".mpk").addEventListener("click",e=>{const t=e.target.closest("[data-g]");if(!t)return;IN.last="touch";choose(t.dataset.g)})}
function size(){DPR=Math.min(2,devicePixelRatio||1);W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;cx.setTransform(DPR,0,0,DPR,0,0)}
window.addEventListener("resize",()=>{if(root&&root.classList.contains("on")){size();if(cur&&cur.g.resize)cur.g.resize(cur.st)}});
const LIST=[["road","🚗","Road Dodge","Weave through traffic on a foggy highway"],["flap","🦷","Flap","Fly the tooth through the gaps"],["sling","🎯","Slingshot","Knock the bacteria off their towers"],["inv","🪥","Plaque Invaders","Brush away the falling plaque"]];
let pi=0;
window.openMiniPicker=function(isBreak){mk();brk=!!isBreak;const g=GG();if(g)g.G.scr="mini";root.classList.add("on");size();cancelAnimationFrame(raf);cur=null;pick=true;pi=Math.min(pi,LIST.length);drawPick();
  const loopP=()=>{if(!pick)return;gather();if(IN.nav.u||IN.nav.d){pi=(pi+(IN.nav.u?-1:1)+LIST.length+1)%(LIST.length+1);drawPick()}if(IN.aP)activate();else if(IN.bP)closeMini();raf=requestAnimationFrame(loopP)};IN.a=1;IN.b=1;raf=requestAnimationFrame(loopP)};
function drawPick(){const p=root.querySelector(".mpk");p.hidden=false;
  p.innerHTML='<h2>'+(brk?'Break time!':'Mini-games')+'</h2><p class="msub">'+(brk?'30 questions done — play one round, then back to questions.':'Pick a game. Your score turns into bonus XP.')+'</p><div class="mlist">'+
  LIST.map(([id,ic,n,d],i)=>'<div class="mit'+(i===pi?' sel':'')+'" data-g="'+id+'"><span class="ic">'+ic+'</span><div><b>'+n+'</b><small>'+d+'</small></div><span class="best">'+(best(id)?'Best '+best(id).toLocaleString():'')+'</span></div>').join("")+
  '<div class="mit'+(pi===LIST.length?' sel':'')+'" data-g="back"><span class="ic">↩</span><div><b>'+(brk?'Skip':'Back')+'</b><small>Return to the questions</small></div></div></div>'+
  '<div class="mhint">'+hintTxt({touch:"Tap a game",keys:"↑ ↓ choose · Enter play · Esc back",pad:"D-pad choose · A play · B back"})+'</div>'}
function pickKey(k){if(k==="ArrowUp"||k==="ArrowDown"){pi=(pi+(k==="ArrowUp"?-1:1)+LIST.length+1)%(LIST.length+1);drawPick()}else if(k==="Enter"||k===" ")activate();else if(k==="Escape")closeMini()}
function activate(){choose(pi===LIST.length?"back":LIST[pi][0])}
function hintTxt(h){return h[IN.last]||h.keys}
function choose(id){if(id==="back")return closeMini();pick=null;root.querySelector(".mpk").hidden=true;start(id)}
function start(id){const g=GAMES[id];const st={t:0,score:0,over:0,ready:0,shake:0,parts:[]};cur={id,g,st};g.init(st);last=0;IN.a=1;IN.kA=0;IN.kB=0;IN.downP=0;IN.upP=0;cancelAnimationFrame(raf);raf=requestAnimationFrame(loop)}
window.closeMini=function(quiet){pick=null;cur=null;cancelAnimationFrame(raf);if(root){root.classList.remove("on");root.querySelector(".mpk").hidden=true}for(const k in KEYS)delete KEYS[k];
  const g=GG();if(!g||quiet)return;const G=g.G;if(G.on){if(G.run&&G.afterMini){G.afterMini=0;G.scr="q";g.next()}else if(G.run&&G.run.ids){G.scr="q";g.drawQ()}else{G.scr="menu";g.drawMenu()}}};
function finish(st){if(st.done)return;st.done=1;const g=GG(),GS=g.GS;GS.mini=GS.mini||{};const nb=st.score>(GS.mini[cur.id]||0);if(nb)GS.mini[cur.id]=st.score;st.newBest=nb;
  st.xp=Math.max(10,Math.round(st.score*(cur.g.xpk||1)));GS.xp+=st.xp;g.gsave();try{window.dispatchEvent(new CustomEvent("gfx",{detail:{t:"end"}}))}catch(e){}}
// ---------------- loop ----------------
function loop(ts){raf=requestAnimationFrame(loop);const dt=Math.min(.033,(ts-(last||ts))/1000);last=ts;if(!cur)return;gather();const{g,st}=cur;
  if(IN.bP&&!st.over){closeMini();return}
  if(!st.over){st.t+=dt;g.update(st,dt)}else{st.ot=(st.ot||0)+dt;if(st.ot>.6&&(IN.aP||IN.upP||IN.bP)){if(IN.bP||brk||GG().G.afterMini)closeMini();else{closeMini(true);openMiniPicker(false)}return}}
  for(let i=st.parts.length-1;i>=0;i--){const p=st.parts[i];p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=(p.g||0)*dt;if(p.life<=0)st.parts.splice(i,1)}
  cx.save();if(st.shake>0){cx.translate((Math.random()-.5)*st.shake,(Math.random()-.5)*st.shake);st.shake=Math.max(0,st.shake-dt*40)}
  g.draw(st,cx);for(const p of st.parts){cx.globalAlpha=Math.max(0,p.life/p.max);cx.fillStyle=p.c;cx.beginPath();cx.arc(p.x,p.y,p.r,0,7);cx.fill()}cx.globalAlpha=1;cx.restore();
  hud(st);if(st.over)overScreen(st);IN.downP=0;IN.upP=0}
function burst(st,x,y,c,n,sp){for(let i=0;i<(n||16);i++){const a=Math.random()*7,v=(sp||160)*(.3+Math.random());st.parts.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,g:300,r:1.5+Math.random()*2.5,c,life:.8,max:.8})}}
function txt(t,x,y,sz,col,al){cx.font="700 "+sz+"px system-ui,-apple-system,sans-serif";cx.textAlign=al||"center";cx.fillStyle=col||"#e7eef6";cx.fillText(t,x,y)}
function hud(st){txt(cur.g.name,18,30,16,"rgba(220,230,240,.7)","left");txt("Score "+Math.floor(st.score).toLocaleString(),W-18,30,18,"#f3d77e","right");
  if(!st.over&&st.t<4)txt(hintTxt(cur.g.hint),W/2,H-24,15,"rgba(220,230,240,"+Math.min(1,(4-st.t))*.8+")");
  if(!st.over)txt(IN.last==="pad"?"B quit":IN.last==="touch"?"":"Esc quit",W-18,H-16,12,"rgba(220,230,240,.35)","right")}
function overScreen(st){finish(st);cx.fillStyle="rgba(5,8,16,.72)";cx.fillRect(0,0,W,H);txt(st.win?"Well played!":"Game over",W/2,H*.36,Math.min(56,W*.09),"#bfb2ff");
  txt(Math.floor(st.score).toLocaleString()+" points"+(st.newBest?"  🏆 new best":""),W/2,H*.46,24,"#e7eef6");txt("+"+st.xp+" XP",W/2,H*.53,20,"#86e0b0");
  if(st.ot>.6)txt(hintTxt({touch:"Tap to continue",keys:"Enter to continue · Esc back",pad:"A to continue · B back"}),W/2,H*.64,17,"rgba(220,230,240,.8)")}
const rnd=(a,b)=>a+Math.random()*(b-a),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function steer(st,obj,speed,dt,minX,maxX){let dx=0;if(IN.l)dx-=1;if(IN.r)dx+=1;if(IN.ax)dx=IN.ax;if(IN.down&&IN.tx!=null){const d=IN.tx-obj.x;dx=Math.abs(d)<6?0:clamp(d/60,-1,1)}obj.x=clamp(obj.x+dx*speed*dt,minX,maxX)}

// ================= 1) ROAD DODGE =================
GAMES.road={name:"Road Dodge",xpk:.08,hint:{touch:"Hold and slide to steer",keys:"← → steer",pad:"Stick / D-pad to steer"},
 init(st){st.rw=Math.min(W*.62,520);st.rx=(W-st.rw)/2;st.car={x:W/2,y:H-130,w:42,h:76};st.cars=[];st.stars=[];st.sp=320;st.spawn=0;st.sst=1.2;st.off=0},
 resize(st){st.rw=Math.min(W*.62,520);st.rx=(W-st.rw)/2;st.car.y=H-130},
 update(st,dt){st.sp=320+st.t*9;st.off=(st.off+st.sp*dt)%60;st.score+=st.sp*dt*.05;const c=st.car;steer(st,c,460,dt,st.rx+c.w/2+6,st.rx+st.rw-c.w/2-6);
  st.spawn-=dt;if(st.spawn<=0){st.spawn=Math.max(.38,1-st.t*.012);const lanes=3,lw=st.rw/lanes,ln=Math.floor(Math.random()*lanes);st.cars.push({x:st.rx+lw*(ln+.5)+rnd(-lw*.15,lw*.15),y:-90,w:40,h:72,v:rnd(.35,.65),col:["#6b7c8f","#8a6f5c","#5f7d6a","#7a6a8c"][ln%4]});
    if(Math.random()<.45)st.stars.push({x:st.rx+rnd(30,st.rw-30),y:-30})}
  for(const o of st.cars){o.y+=st.sp*o.v*dt;if(Math.abs(o.x-c.x)<(o.w+c.w)/2-6&&Math.abs(o.y-c.y)<(o.h+c.h)/2-6){st.over=1;st.shake=16;burst(st,c.x,c.y,"#f5a3b3",30,260)}}
  for(const s of st.stars){s.y+=st.sp*dt;if(!s.got&&Math.hypot(s.x-c.x,s.y-c.y)<34){s.got=1;st.score+=50;burst(st,s.x,s.y,"#f3d77e",14)}}
  st.cars=st.cars.filter(o=>o.y<H+100);st.stars=st.stars.filter(s=>!s.got&&s.y<H+40);if(st.t>=90){st.over=1;st.win=1}},
 draw(st,c){c.fillStyle="#0b1016";c.fillRect(0,0,W,H);c.fillStyle="#161c24";c.fillRect(st.rx,0,st.rw,H);c.fillStyle="#232b35";c.fillRect(st.rx-6,0,6,H);c.fillRect(st.rx+st.rw,0,6,H);
  c.fillStyle="rgba(230,225,190,.5)";for(let l=1;l<3;l++){const x=st.rx+st.rw*l/3-2;for(let y=-60+st.off;y<H;y+=60)c.fillRect(x,y,4,30)}
  for(const s of st.stars){c.fillStyle="#f3d77e";star(c,s.x,s.y,11)}
  for(const o of st.cars)car(c,o.x,o.y,o.w,o.h,o.col,false);const k=st.car;
  const g=c.createRadialGradient(k.x,k.y-k.h,4,k.x,k.y-k.h-60,170);g.addColorStop(0,"rgba(255,240,200,.25)");g.addColorStop(1,"rgba(255,240,200,0)");c.fillStyle=g;c.fillRect(k.x-170,k.y-k.h-230,340,240);
  car(c,k.x,k.y,k.w,k.h,"#7cc6e4",true);
  const f=c.createLinearGradient(0,0,0,H*.45);f.addColorStop(0,"rgba(120,130,140,.85)");f.addColorStop(1,"rgba(120,130,140,0)");c.fillStyle=f;c.fillRect(0,0,W,H*.45);
  txt(Math.max(0,90-Math.floor(st.t))+"s",W/2,30,16,"rgba(220,230,240,.6)")}};
function car(c,x,y,w,h,col,me){c.fillStyle=col;rr(c,x-w/2,y-h/2,w,h,8);c.fill();c.fillStyle="rgba(10,14,20,.75)";rr(c,x-w/2+5,y-h/2+(me?12:h*.55),w-10,h*.25,4);c.fill();
  c.fillStyle=me?"rgba(255,245,210,.95)":"rgba(255,70,70,.9)";const ly=me?y-h/2+2:y+h/2-5;c.fillRect(x-w/2+4,ly,8,4);c.fillRect(x+w/2-12,ly,8,4)}
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function star(c,x,y,r){c.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,rr2=i%2?r*.45:r;c.lineTo(x+Math.cos(a)*rr2,y+Math.sin(a)*rr2)}c.closePath();c.fill()}

// ================= 2) FLAP =================
GAMES.flap={name:"Flap",xpk:25,hint:{touch:"Tap to flap",keys:"Space / ↑ to flap",pad:"A to flap"},
 init(st){st.b={x:W*.28,y:H*.45,vy:0};st.pipes=[];st.sp=0;st.go=0},
 update(st,dt){const b=st.b;if(!st.go){b.y=H*.45+Math.sin(st.t*3)*10;if(IN.aP||IN.downP){st.go=1;b.vy=-430}return}
  if(IN.aP||IN.downP)b.vy=-430;b.vy+=1450*dt;b.y+=b.vy*dt;const gap=Math.max(150,Math.min(210,H*.26)),sp=210+st.score*4;
  st.sp-=dt;if(st.sp<=0){st.sp=Math.max(1.05,1.6-st.score*.02);st.pipes.push({x:W+40,gy:rnd(H*.2+gap/2,H*.82-gap/2),gap,w:74,p:0})}
  for(const p of st.pipes){p.x-=sp*dt;if(!p.p&&p.x+p.w/2<b.x){p.p=1;st.score++;burst(st,b.x,b.y,"#9ad4ec",8,90)}
    if(Math.abs(p.x-b.x)<p.w/2+16&&(b.y-16<p.gy-p.gap/2||b.y+16>p.gy+p.gap/2))die(st)}
  st.pipes=st.pipes.filter(p=>p.x>-100);if(b.y>H-40||b.y<-40)die(st)},
 draw(st,c){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,"#17203a");g.addColorStop(1,"#3b4a6a");c.fillStyle=g;c.fillRect(0,0,W,H);
  c.fillStyle="rgba(255,255,255,.05)";for(let i=0;i<5;i++){const x=((i*300-st.t*30)%(W+300)+W+300)%(W+300)-150;c.beginPath();c.ellipse(x,H*.25+i*40%120,120,30,0,0,7);c.fill()}
  for(const p of st.pipes){for(const top of[1,0]){const y0=top?0:p.gy+p.gap/2,h=top?p.gy-p.gap/2:H-y0;c.fillStyle="#2d3e52";c.fillRect(p.x-p.w/2,y0,p.w,h);c.fillStyle="#3c536c";c.fillRect(p.x-p.w/2,y0,8,h);
    const ey=top?p.gy-p.gap/2-16:p.gy+p.gap/2;c.fillStyle="#9ad4ec";c.fillRect(p.x-p.w/2-6,ey,p.w+12,16);c.fillStyle="#e7eef6";for(let k=0;k<7;k++)c.fillRect(p.x-p.w/2-2+k*(p.w+4)/7,top?ey-10:ey+16,4,10)}}
  c.fillStyle="#1a2232";c.fillRect(0,H-40,W,40);tooth(c,st.b.x,st.b.y,Math.max(-.5,Math.min(.7,st.b.vy/700)));
  if(!st.go)txt(hintTxt(this.hint)+" to start",W/2,H*.62,20,"#e7eef6")}};
function die(st){if(st.over)return;st.over=1;st.shake=14;burst(st,st.b.x,st.b.y,"#f5a3b3",26,220)}
function tooth(c,x,y,rot){c.save();c.translate(x,y);c.rotate(rot);c.fillStyle="#f4f1ea";c.beginPath();c.moveTo(-18,-12);c.quadraticCurveTo(-18,-20,-8,-19);c.quadraticCurveTo(0,-15,8,-19);c.quadraticCurveTo(18,-20,18,-12);
  c.quadraticCurveTo(18,4,12,8);c.lineTo(8,20);c.quadraticCurveTo(5,23,3,18);c.lineTo(0,9);c.lineTo(-3,18);c.quadraticCurveTo(-5,23,-8,20);c.lineTo(-12,8);c.quadraticCurveTo(-18,4,-18,-12);c.fill();
  c.fillStyle="#1a2232";c.beginPath();c.arc(6,-7,2.6,0,7);c.fill();c.fillStyle="#f5a3b3";c.beginPath();c.arc(11,-1,2.2,0,7);c.fill();c.restore()}

// ================= 3) SLINGSHOT (Matter.js rigid-body physics) =================
GAMES.sling={name:"Slingshot",xpk:.05,hint:{touch:"Drag back from the slingshot and let go",keys:"↑ ↓ angle · ← → power · Space fire",pad:"Stick ↑↓ angle · ←→ power · A fire"},
 init(st){st.lv=0;st.ang=.55;st.pow=.75;slLoad(st)},
 resize(st){},
 update(st,dt){const M=window.Matter;if(!M){st.over=1;return}
  const sub=3;for(let i=0;i<sub;i++)M.Engine.update(st.eng,dt*1000/sub);st.lt+=dt;
  if(!st.ball&&!st.clear){if(IN.u)st.ang=clamp(st.ang+dt*.9,.05,1.4);if(IN.d)st.ang=clamp(st.ang-dt*.9,.05,1.4);if(IN.r)st.pow=clamp(st.pow+dt*.6,.2,1);if(IN.l)st.pow=clamp(st.pow-dt*.6,.2,1);
    if(IN.ax)st.pow=clamp(st.pow+IN.ax*dt*.6,.2,1);if(IN.ay)st.ang=clamp(st.ang-IN.ay*dt*.9,.05,1.4);
    if(IN.down&&IN.tx!=null&&Math.hypot(IN.sx-st.sx,IN.sy-st.sy)<130*st.sc){const dx=st.sx-IN.tx,dy=st.sy-IN.ty;st.drag=1;st.ang=clamp(-Math.atan2(dy,dx)*-1,-.3,1.4);st.ang=clamp(Math.atan2(-dy,dx)*-1*-1,.05,1.4);st.pow=clamp(Math.hypot(dx,dy)/(150*st.sc),.2,1)}
    if((st.drag&&IN.upP)||IN.aP){st.drag=0;if(st.shots>0)slFire(st)}if(!IN.down)st.drag=0}
  const b=st.ball;if(b){st.bt+=dt;const v=Math.hypot(b.velocity.x,b.velocity.y);if(st.bt>7||b.position.x>W+120||b.position.x<-120||(st.bt>1&&v<.15)){M.Composite.remove(st.eng.world,b);st.ball=null}}
  for(const m of st.bugs)if(!m.dead&&(m.position.y>H+80||m.position.x<-80||m.position.x>W+80))slKill(st,m);
  const moving=M.Composite.allBodies(st.eng.world).some(o=>!o.isStatic&&o.speed>.25);
  if(!st.clear&&st.bugs.every(m=>m.dead)){st.clear=1;st.score+=st.shots*1000;st.ct=0}
  if(st.clear){st.ct+=dt;if(st.ct>1.4){st.lv++;if(st.lv>=SLV.length){st.over=1;st.win=1}else slLoad(st)}}
  else if(st.shots<=0&&!st.ball){st.wait=(st.wait||0)+dt;if(st.wait>4||(st.wait>1.2&&!moving))st.over=1}else st.wait=0},
 draw(st,c){const M=window.Matter;const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,"#1d2740");g.addColorStop(1,"#4a5a78");c.fillStyle=g;c.fillRect(0,0,W,H);
  c.fillStyle="rgba(255,255,255,.05)";for(let i=0;i<4;i++){c.beginPath();c.ellipse((i*330+st.lt*12)%(W+300)-150,H*.2+i*37%90,140,32,0,0,7);c.fill()}
  c.fillStyle="#1a2016";c.fillRect(0,st.gy,W,H-st.gy);c.fillStyle="#2a3424";c.fillRect(0,st.gy,W,5);
  c.strokeStyle="#5a4632";c.lineWidth=8*st.sc;c.beginPath();c.moveTo(st.sx,st.gy);c.lineTo(st.sx,st.sy+22*st.sc);c.lineTo(st.sx-16*st.sc,st.sy-14*st.sc);c.moveTo(st.sx,st.sy+22*st.sc);c.lineTo(st.sx+16*st.sc,st.sy-14*st.sc);c.stroke();
  if(!st.ball&&st.shots>0&&!st.clear){const v=slSpeed(st);let x=st.sx,y=st.sy,vx=Math.cos(st.ang)*v,vy=-Math.sin(st.ang)*v;c.fillStyle="rgba(230,240,250,.6)";
    for(let i=0;i<24;i++){for(let k=0;k<4;k++){vy+=1000*.012;x+=vx*.012;y+=vy*.012}if(y>st.gy||x>W)break;c.beginPath();c.arc(x,y,Math.max(1,2.6-i*.07),0,7);c.fill()}
    if(st.drag){c.strokeStyle="rgba(90,70,50,.9)";c.lineWidth=3;const bx=st.sx-Math.cos(st.ang)*st.pow*60*st.sc,by=st.sy+Math.sin(st.ang)*st.pow*60*st.sc;c.beginPath();c.moveTo(st.sx-16*st.sc,st.sy-14*st.sc);c.lineTo(bx,by);c.lineTo(st.sx+16*st.sc,st.sy-14*st.sc);c.stroke();ballD(c,bx,by,st.br)}
    else ballD(c,st.sx,st.sy,st.br);c.fillStyle="#f3d77e";c.fillRect(st.sx-30,st.sy+44*st.sc,60*st.pow,5);c.strokeStyle="rgba(255,255,255,.3)";c.lineWidth=1;c.strokeRect(st.sx-30,st.sy+44*st.sc,60,5)}
  for(const o of st.blocks){if(o.gone)continue;const v=o.vertices;c.beginPath();c.moveTo(v[0].x,v[0].y);for(let i=1;i<v.length;i++)c.lineTo(v[i].x,v[i].y);c.closePath();
    c.fillStyle=o.mat==="stone"?"#7f8fa6":o.mat==="ice"?"rgba(170,220,240,.75)":"#8a6a48";c.fill();c.strokeStyle="rgba(0,0,0,.35)";c.lineWidth=2;c.stroke();
    if(o.hp<o.hp0*.55){c.save();c.translate(o.position.x,o.position.y);c.rotate(o.angle);c.strokeStyle="rgba(0,0,0,.5)";c.lineWidth=1.5;c.beginPath();c.moveTo(-o.w*.3,-o.h*.3);c.lineTo(0,0);c.lineTo(o.w*.2,o.h*.35);c.moveTo(0,0);c.lineTo(o.w*.3,-o.h*.1);c.stroke();c.restore()}
    if(o.mat==="wood"){c.save();c.translate(o.position.x,o.position.y);c.rotate(o.angle);c.strokeStyle="rgba(60,40,20,.35)";c.lineWidth=1;const L=Math.max(o.w,o.h)>o.w?0:1;for(let k=-1;k<=1;k++){c.beginPath();if(L){c.moveTo(-o.w/2+3,k*o.h/4);c.lineTo(o.w/2-3,k*o.h/4)}else{c.moveTo(k*o.w/4,-o.h/2+3);c.lineTo(k*o.w/4,o.h/2-3)}c.stroke()}c.restore()}}
  for(const m of st.bugs){if(m.dead)continue;const x=m.position.x,y=m.position.y,r=m.circleRadius;c.save();c.translate(x,y);c.rotate(m.angle);c.fillStyle="#7fcf8f";c.beginPath();for(let i=0;i<12;i++){const a=i/12*7,rr2=r*(i%2?1:.86);c.lineTo(Math.cos(a)*rr2,Math.sin(a)*rr2)}c.fill();
    c.fillStyle="#fff";c.beginPath();c.arc(-r*.3,-r*.2,r*.28,0,7);c.arc(r*.3,-r*.2,r*.28,0,7);c.fill();c.fillStyle="#123";c.beginPath();c.arc(-r*.25,-r*.15,r*.13,0,7);c.arc(r*.35,-r*.15,r*.13,0,7);c.fill();c.restore()}
  if(st.ball)ballD(c,st.ball.position.x,st.ball.position.y,st.br,st.ball.angle);
  txt("Level "+(st.lv+1)+" / "+SLV.length+"  ·  Shots "+("● ".repeat(st.shots).trim()||"—"),W/2,30,16,"rgba(220,230,240,.75)");if(st.clear&&!st.over)txt("Level clear!",W/2,H*.38,40,"#86e0b0")}};
function ballD(c,x,y,r,a){c.save();c.translate(x,y);c.rotate(a||0);c.fillStyle="#cfd8e3";c.beginPath();c.arc(0,0,r,0,7);c.fill();c.strokeStyle="rgba(40,50,70,.5)";c.lineWidth=2;c.beginPath();c.arc(0,0,r*.6,-.6,1.2);c.stroke();c.restore()}
function slSpeed(st){return (430+st.pow*560)*Math.sqrt(st.sc)}
function slFire(st){const M=Matter;st.shots--;const v=slSpeed(st);const b=M.Bodies.circle(st.sx,st.sy,st.br,{density:.008,restitution:.35,friction:.4,frictionAir:.0015,label:"ball"});
  M.Body.setVelocity(b,{x:Math.cos(st.ang)*v/60,y:-Math.sin(st.ang)*v/60});M.Composite.add(st.eng.world,b);st.ball=b;st.bt=0}
// levels: [x from base, y of bottom above ground, w, h, material] ; bugs: [x, y-bottom, r]
const SLV=[
 {b:[[0,0,22,100,"wood"],[110,0,22,100,"wood"],[55,100,150,18,"wood"]],m:[[55,0,17],[55,118,16]]},
 {b:[[0,0,40,40,"stone"],[44,0,40,40,"stone"],[88,0,40,40,"stone"],[22,40,40,40,"stone"],[66,40,40,40,"stone"],[44,80,40,40,"stone"],[160,0,20,90,"wood"],[240,0,20,90,"wood"],[200,90,110,16,"wood"]],m:[[200,0,17],[44,120,16],[200,106,16]]},
 {b:[[0,0,20,80,"wood"],[90,0,20,80,"wood"],[45,80,130,16,"wood"],[10,96,20,70,"wood"],[80,96,20,70,"wood"],[45,166,110,16,"wood"],[25,182,18,60,"ice"],[65,182,18,60,"ice"],[45,242,70,14,"stone"]],m:[[45,0,17],[45,96,16],[45,182,14],[45,256,15]]},
 {b:[[0,0,24,120,"stone"],[70,0,24,120,"stone"],[35,120,110,18,"wood"],[220,0,24,120,"stone"],[290,0,24,120,"stone"],[255,120,110,18,"wood"],[145,138,250,14,"wood"],[145,152,22,50,"ice"],[110,0,40,40,"wood"],[180,0,40,40,"wood"]],m:[[35,0,17],[255,0,17],[100,152,15],[190,152,15],[145,40,15]]}];
function slLoad(st){const M=window.Matter;st.sc=clamp(Math.min(W/1100,H/760),.55,1.15);st.gy=H-70;st.sx=Math.max(80,W*.13);st.sy=st.gy-115*st.sc;st.br=13*st.sc;
  if(!M){return}const eng=M.Engine.create({enableSleeping:true});eng.gravity.y=1;st.eng=eng;st.lt=0;st.clear=0;st.wait=0;st.ball=null;st.shots=3;
  const ground=M.Bodies.rectangle(W/2,st.gy+50,W*4,100,{isStatic:true,friction:.9,label:"ground"});M.Composite.add(eng.world,ground);
  const L=SLV[st.lv],sc=st.sc,span=Math.max(...L.b.map(q=>q[0]+q[2]/2)),bx=clamp(W*.62-span*sc/2,st.sx+260*sc,W-span*sc-40);
  st.blocks=L.b.map(([x,y,w,h,mat])=>{const o=M.Bodies.rectangle(bx+x*sc,st.gy-(y+h/2)*sc,w*sc,h*sc,{density:mat==="stone"?.004:mat==="ice"?.0015:.0022,friction:.7,frictionStatic:1,restitution:.05,label:"block",sleepThreshold:30});
    o.mat=mat;o.w=w*sc;o.h=h*sc;o.hp0=o.hp=mat==="stone"?260:mat==="ice"?60:130;return o});
  st.bugs=L.m.map(([x,y,r])=>{const o=M.Bodies.circle(bx+x*sc,st.gy-(y+r)*sc,r*sc,{density:.0015,friction:.6,restitution:.15,label:"bug"});o.hp=1;return o});
  M.Composite.add(eng.world,[...st.blocks,...st.bugs]);
  M.Events.on(eng,"collisionStart",e=>{if(st.lt<.6)return;for(const pr of e.pairs){const A=pr.bodyA,B=pr.bodyB,rv=Math.hypot(A.velocity.x-B.velocity.x,A.velocity.y-B.velocity.y)*60;
    for(const[o,other] of [[A,B],[B,A]]){if(o.label==="bug"&&!o.dead&&rv>(other.label==="ball"?40:110))slKill(st,o);
      if(o.label==="block"&&!o.gone&&rv>120){const mass=other.isStatic?o.mass:Math.min(o.mass,other.mass)*(other.label==="ball"?2.2:1);o.hp-=rv*mass*.18;if(o.hp<=0)slBreak(st,o)}}}})}
function slKill(st,m){if(m.dead)return;m.dead=1;st.score+=500;burst(st,m.position.x,m.position.y,"#7fcf8f",22,220);Matter.Composite.remove(st.eng.world,m)}
function slBreak(st,o){o.gone=1;st.score+=50;const col=o.mat==="stone"?"#9aa7b8":o.mat==="ice"?"#bfe6f5":"#a07a52";burst(st,o.position.x,o.position.y,col,26,200);Matter.Composite.remove(st.eng.world,o);
  const M=Matter;if(o.w*o.h>900){const pcs=[];const n=2;for(let i=0;i<n;i++){const w=o.w/n,h=o.h,p=M.Bodies.rectangle(o.position.x+(i-.5)*w*.6,o.position.y,Math.max(8,w*.8),Math.max(8,h*.5),{density:.002,friction:.7,label:"chip"});M.Body.setVelocity(p,{x:o.velocity.x+(i-.5)*2,y:o.velocity.y-1.5});M.Body.setAngle(p,o.angle);pcs.push(p);p.mat=o.mat;p.w=Math.max(8,w*.8);p.h=Math.max(8,h*.5);p.hp0=p.hp=9999;p.label="block";st.blocks.push(p)}M.Composite.add(st.eng.world,pcs)}}

// ================= 4) PLAQUE INVADERS =================
GAMES.inv={name:"Plaque Invaders",xpk:.06,hint:{touch:"Hold and slide to move — it fires on its own",keys:"← → move · Space fire",pad:"Stick / D-pad move · A fire"},
 init(st){st.ship={x:W/2,y:H-70};st.shots=[];st.drops=[];st.cd=0;st.lives=3;st.wave=0;wave(st)},
 resize(st){st.ship.y=H-70},
 update(st,dt){const s=st.ship;steer(st,s,480,dt,30,W-30);st.cd-=dt;if((IN.a||IN.down)&&st.cd<=0){st.cd=.3;st.shots.push({x:s.x,y:s.y-26})}
  for(const b of st.shots)b.y-=680*dt;st.shots=st.shots.filter(b=>b.y>-20&&!b.hit);
  let minX=1e9,maxX=-1e9,maxY=0;const alive=st.en.filter(e=>!e.dead);for(const e of alive){minX=Math.min(minX,e.x);maxX=Math.max(maxX,e.x);maxY=Math.max(maxY,e.y)}
  if(alive.length){if((st.dir>0&&maxX+st.dir*st.esp*dt>W-30)||(st.dir<0&&minX+st.dir*st.esp*dt<30)){st.dir*=-1;for(const e of alive)e.y+=20}else for(const e of alive)e.x+=st.dir*st.esp*dt}
  for(const e of alive)for(const b of st.shots)if(!b.hit&&Math.abs(b.x-e.x)<e.r&&Math.abs(b.y-e.y)<e.r){b.hit=1;e.dead=1;st.score+=100;burst(st,e.x,e.y,e.col,14)}
  st.dt2=(st.dt2||0)-dt;if(st.dt2<=0&&alive.length){st.dt2=Math.max(.35,1.2-st.wave*.15);const e=alive[Math.floor(Math.random()*alive.length)];st.drops.push({x:e.x,y:e.y+10})}
  for(const d of st.drops){d.y+=260*dt;if(Math.abs(d.x-s.x)<24&&Math.abs(d.y-s.y)<16){d.hit=1;hitShip(st)}}st.drops=st.drops.filter(d=>d.y<H+20&&!d.hit);
  if(alive.length&&maxY>s.y-30){st.lives=0;hitShip(st)}
  if(!st.en.some(e=>!e.dead)){st.wave++;st.score+=300;wave(st)}},
 draw(st,c){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,"#0b1226");g.addColorStop(1,"#1d1530");c.fillStyle=g;c.fillRect(0,0,W,H);c.fillStyle="rgba(255,255,255,.5)";for(let i=0;i<60;i++){c.fillRect((i*137.5)%W,(i*91.3+st.t*20*(1+i%3))%H,1.4,1.4)}
  for(const e of st.en){if(e.dead)continue;const wob=Math.sin(st.t*4+e.x*.05)*2;c.fillStyle=e.col;c.beginPath();for(let i=0;i<14;i++){const a=i/14*7,r=e.r*(i%2?1:.8)+wob*.5;c.lineTo(e.x+Math.cos(a)*r,e.y+Math.sin(a)*r)}c.fill();
    c.fillStyle="#fff";c.beginPath();c.arc(e.x-4,e.y-2,3.5,0,7);c.arc(e.x+4,e.y-2,3.5,0,7);c.fill();c.fillStyle="#123";c.beginPath();c.arc(e.x-4,e.y-1,1.6,0,7);c.arc(e.x+4,e.y-1,1.6,0,7);c.fill()}
  c.fillStyle="#9ad4ec";for(const b of st.shots){c.fillRect(b.x-2,b.y-10,4,14)}c.fillStyle="#c9e27a";for(const d of st.drops){c.beginPath();c.arc(d.x,d.y,5,0,7);c.fill()}
  const s=st.ship;if(!(st.inv>0&&Math.floor(st.inv*10)%2)){c.fillStyle="#7cc6e4";rr(c,s.x-30,s.y-6,60,14,7);c.fill();c.fillStyle="#e7eef6";for(let i=0;i<8;i++)c.fillRect(s.x-22+i*6,s.y-22,3,16);c.fillStyle="#b9a0ff";rr(c,s.x-24,s.y-8,48,6,3);c.fill()}
  st.inv=Math.max(0,(st.inv||0)-1/60);txt("Wave "+(st.wave+1)+"  ·  "+"❤️".repeat(Math.max(0,st.lives)),W/2,30,16,"rgba(220,230,240,.8)")}};
function wave(st){const cols=Math.min(9,Math.floor((W-120)/62)),rows=4;st.en=[];const ox=(W-(cols-1)*62)/2;const C=["#7fcf8f","#c9e27a","#e6c86e","#e69a8c"];
  for(let r=0;r<rows;r++)for(let k=0;k<cols;k++)st.en.push({x:ox+k*62,y:80+r*52,r:17,col:C[r%4]});st.dir=1;st.esp=40+st.wave*18;st.drops=[]}
function hitShip(st){if(st.inv>0&&st.lives>0)return;st.lives--;st.inv=1.5;st.shake=12;burst(st,st.ship.x,st.ship.y,"#f5a3b3",24,220);if(st.lives<=0)st.over=1}
}
"""
anchor = "showPicker();\ndbHandles();\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + js, 1)
open(p, "w", encoding="utf-8").write(s)
print("mini-games added")
