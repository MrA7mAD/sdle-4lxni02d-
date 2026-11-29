# Game mode only: animated background scenes (a new scene for each question) and answer effects.
# Hooks into game_extras via small "gfx" events. Idempotent.
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
if "/*GAME-FX*/" in s:
    print("game fx already present"); sys.exit(0)
def sub1(old, new):
    global s
    assert s.count(old) == 1, "anchor not found once: " + old[:70]
    s = s.replace(old, new, 1)
E = 'window.dispatchEvent(new CustomEvent("gfx",{detail:'
# hooks in the game code
sub1("const fr=!!r.fresh;r.fresh=false;", "const fr=!!r.fresh;r.fresh=false;if(fr)setTimeout(()=>" + E + "{t:\"q\"}})),0);")
sub1('''pop(r.mode==="surv"?"💔":"✖","#f5a3b3");sfx.bad();rumble(260,.9)}
  drawQ()}''', '''pop(r.mode==="surv"?"💔":"✖","#f5a3b3");sfx.bad();rumble(260,.9)}
  drawQ();{const el=root().querySelectorAll(".gop")[k],rc=el?el.getBoundingClientRect():null;''' + E + '''{t:ok?"ok":"bad",x:rc?rc.left+rc.width/2:innerWidth/2,y:rc?rc.top+rc.height/2:innerHeight/2,combo:ok&&r.streak%3===0}}))}}''')
sub1("function drawMenu(){const it=menuItems();", "function drawMenu(){" + E + "{t:\"menu\"}}));const it=menuItems();")
sub1("function closeGame(){G.on=false;", "function closeGame(){" + E + "{t:\"close\"}}));G.on=false;")
sub1("function end(){const r=G.run;", "function end(){" + E + "{t:\"end\"}}));const r=G.run;")

css = r"""
<style>/*GAME-FX-CSS*/
#gfx{position:fixed;inset:0;width:100%;height:100%;z-index:8999;display:none;pointer-events:none}
#gfx.on{display:block}
#game.fx{background:transparent}
#game.fx::before,#game.fx::after{display:none}
#game.fx .gop,#game.fx .mi,#game.fx .gfb{background:rgba(10,16,28,.55)}
#game.fx .gqt,#game.fx .gfb,#game.fx .ghud{text-shadow:0 1px 12px rgba(0,0,0,.6)}
#gfxname{position:fixed;left:18px;bottom:14px;z-index:9002;color:rgba(220,230,240,.45);font:500 12px system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;pointer-events:none;display:none}
#gfx.on~#gfxname{display:block}
</style>
"""
sub1("</head>", css + "</head>")

js = r"""
/*GAME-FX*/
{
const cv=document.createElement("canvas");cv.id="gfx";document.body.appendChild(cv);const nm=document.createElement("div");nm.id="gfxname";document.body.appendChild(nm);
const c=cv.getContext("2d");let W=0,H=0,DPR=1,raf=0,last=0,on=false;
const rnd=(a,b)=>a+Math.random()*(b-a);
function size(){DPR=Math.min(2,window.devicePixelRatio||1);W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;c.setTransform(DPR,0,0,DPR,0,0);if(cur)cur.img=paint(cur.sc);if(prev)prev.img=paint(prev.sc)}
// ---- scene painters (static layers rendered once per scene) ----
function off(){const o=document.createElement("canvas");o.width=W*DPR;o.height=H*DPR;const x=o.getContext("2d");x.setTransform(DPR,0,0,DPR,0,0);return[o,x]}
function sky(x,top,bot){const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,top);g.addColorStop(1,bot);x.fillStyle=g;x.fillRect(0,0,W,H)}
function glow(x,cx,cy,r,col){const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,col);g.addColorStop(1,"rgba(0,0,0,0)");x.fillStyle=g;x.fillRect(cx-r,cy-r,r*2,r*2)}
function pines(x,base,hgt,col,dens,seed){let s=seed;const R=()=>{s=(s*9301+49297)%233280;return s/233280};x.fillStyle=col;x.beginPath();x.moveTo(0,H);
  for(let px=-20;px<W+40;px+=dens*(0.6+R()*0.8)){const h=hgt*(0.6+R()*0.6),w=h*0.28;x.lineTo(px-w,base);for(let k=0;k<5;k++){const yy=base-h*(k+1)/5,ww=w*(1-k/5);x.lineTo(px-ww*0.35,yy+h/9);x.lineTo(px-ww,yy+h/9)}x.lineTo(px,base-h);x.lineTo(px+w*.2,base-h*.8);x.lineTo(px+w,base)}
  x.lineTo(W,H);x.closePath();x.fill()}
function hills(x,base,amp,col,seed){x.fillStyle=col;x.beginPath();x.moveTo(0,H);for(let px=0;px<=W;px+=8){x.lineTo(px,base-amp*(.5+.5*Math.sin(px/170+seed)*Math.sin(px/63+seed*2)))}x.lineTo(W,H);x.fill()}
const SCENES=[
 {n:"Foggy woods",parts:"ash",fog:"rgba(150,170,180,",draw(x){sky(x,"#16222c","#3a4a52");glow(x,W*.7,H*.25,H*.5,"rgba(200,215,220,.18)");pines(x,H*.78,H*.42,"rgba(30,42,48,.55)",38,3);pines(x,H*.88,H*.55,"rgba(18,26,30,.8)",52,7);pines(x,H+10,H*.7,"#0a1014",70,11)}},
 {n:"Night lake",parts:"fire",fog:"rgba(120,140,190,",draw(x){sky(x,"#070b1a","#1a2240");for(let i=0;i<90;i++){x.fillStyle="rgba(255,255,255,"+rnd(.2,.8)+")";x.fillRect(rnd(0,W),rnd(0,H*.55),1.2,1.2)}
   glow(x,W*.72,H*.22,90,"rgba(230,235,255,.35)");x.fillStyle="#e9ecf7";x.beginPath();x.arc(W*.72,H*.22,26,0,7);x.fill();hills(x,H*.62,60,"#0d1226",1);
   const g=x.createLinearGradient(0,H*.62,0,H);g.addColorStop(0,"#121a35");g.addColorStop(1,"#05070f");x.fillStyle=g;x.fillRect(0,H*.62,W,H*.38);
   for(let i=0;i<26;i++){x.fillStyle="rgba(230,235,255,"+rnd(.05,.25)+")";const y=H*.64+i*H*.012;x.fillRect(W*.72-rnd(10,60),y,rnd(20,120),1.5)}pines(x,H*.64,H*.12,"#05070f",30,5)}},
 {n:"Empty street",parts:"rain",fog:"rgba(140,150,160,",draw(x){sky(x,"#121519","#2a3036");let s=4;const R=()=>{s=(s*9301+49297)%233280;return s/233280};
   for(let px=0;px<W;){const bw=rnd(60,140),bh=rnd(H*.25,H*.6);x.fillStyle="rgba(14,17,20,"+(.85)+")";x.fillRect(px,H*.8-bh,bw-4,bh);for(let wy=H*.8-bh+14;wy<H*.78;wy+=22)for(let wx=px+8;wx<px+bw-14;wx+=18)if(R()<.12){x.fillStyle="rgba(255,205,140,.55)";x.fillRect(wx,wy,8,11)}px+=bw}
   x.fillStyle="#0b0d10";x.fillRect(0,H*.8,W,H*.2);for(let i=0;i<4;i++){const lx=W*(.12+i*.26);x.fillStyle="#070809";x.fillRect(lx,H*.42,4,H*.4);x.fillRect(lx,H*.42,26,3);glow(x,lx+24,H*.44,120,"rgba(255,200,130,.22)");
     const g=x.createLinearGradient(0,H*.44,0,H*.82);g.addColorStop(0,"rgba(255,210,150,.16)");g.addColorStop(1,"rgba(255,210,150,0)");x.fillStyle=g;x.beginPath();x.moveTo(lx+20,H*.44);x.lineTo(lx-40,H*.82);x.lineTo(lx+90,H*.82);x.fill()}}},
 {n:"Lighthouse",parts:"snow",fog:"rgba(170,185,200,",beam:true,draw(x){sky(x,"#0c1420","#26364a");x.fillStyle="#0d1622";x.fillRect(0,H*.7,W,H*.3);for(let i=0;i<30;i++){x.fillStyle="rgba(200,215,230,"+rnd(.03,.1)+")";x.fillRect(rnd(0,W),H*.71+rnd(0,H*.28),rnd(30,160),1.4)}
   x.fillStyle="#070b10";x.beginPath();x.moveTo(W*.62,H);x.lineTo(W*.7,H*.66);x.lineTo(W*.92,H*.6);x.lineTo(W,H*.64);x.lineTo(W,H);x.fill();
   x.fillStyle="#0a0f15";x.beginPath();x.moveTo(W*.78,H*.62);x.lineTo(W*.795,H*.36);x.lineTo(W*.825,H*.36);x.lineTo(W*.84,H*.61);x.fill();x.fillStyle="rgba(255,236,190,.9)";x.fillRect(W*.796,H*.33,W*.028,H*.03);this.bx=W*.81;this.by=H*.345}},
 {n:"Power lines",parts:"ash",fog:"rgba(185,175,165,",draw(x){sky(x,"#2a2522","#5a504a");glow(x,W*.3,H*.3,H*.6,"rgba(240,220,200,.15)");hills(x,H*.78,30,"#2b2522",2);x.fillStyle="#171310";x.fillRect(0,H*.82,W,H*.18);
   const P=[];for(let i=0;i<5;i++){const px=W*(.06+i*.23),ph=H*(.42-i*.02);P.push([px,H*.82-ph]);x.fillStyle="#120f0d";x.fillRect(px-2,H*.82-ph,5,ph);x.fillRect(px-22,H*.82-ph+8,44,3)}
   x.strokeStyle="rgba(15,12,10,.8)";x.lineWidth=1.2;for(const dy of[8,14])for(const dx of[-18,18]){x.beginPath();for(let i=0;i<P.length-1;i++){const[a,b]=P[i],[c2,d]=P[i+1];x.moveTo(a+dx,b+dy);x.quadraticCurveTo((a+c2)/2+dx,(b+d)/2+dy+40,c2+dx,d+dy)}x.stroke()}}},
 {n:"Mountains at dusk",parts:"stars",fog:"rgba(190,170,220,",draw(x){sky(x,"#1b1630","#6d5a86");glow(x,W*.5,H*.62,H*.6,"rgba(255,190,170,.25)");hills(x,H*.55,110,"rgba(60,48,90,.8)",4);hills(x,H*.68,80,"rgba(36,28,58,.9)",9);hills(x,H*.82,50,"#160f24",13)}},
 {n:"Hospital hallway",parts:"dust",fog:"rgba(160,170,150,",draw(x){sky(x,"#141812","#262b22");const vx=W*.5,vy=H*.45,s=70;
   x.fillStyle="#1d2219";x.beginPath();x.moveTo(0,0);x.lineTo(vx-s,vy-s);x.lineTo(vx-s,vy+s);x.lineTo(0,H);x.fill();
   x.fillStyle="#181c15";x.beginPath();x.moveTo(W,0);x.lineTo(vx+s,vy-s);x.lineTo(vx+s,vy+s);x.lineTo(W,H);x.fill();
   x.fillStyle="#11140f";x.beginPath();x.moveTo(0,H);x.lineTo(vx-s,vy+s);x.lineTo(vx+s,vy+s);x.lineTo(W,H);x.fill();
   x.fillStyle="#0b0d0a";x.fillRect(vx-s,vy-s,s*2,s*2);glow(x,vx,vy,90,"rgba(220,235,200,.22)");
   for(let i=1;i<=5;i++){const k=1-i/6,yy=vy-s-(vy-s)*k,hw=s+(vx-s)*k*.35;x.fillStyle="rgba(225,240,205,"+(.10+.25*(1-k))+")";x.fillRect(vx-hw,yy,hw*2,3+4*k);glow(x,vx,yy+10,60+160*k,"rgba(220,235,200,"+(.05+.06*k)+")")}
   for(let i=1;i<=3;i++){const k=i/4,xL=(vx-s)*(1-k),top=(vy-s)*(1-k)+0,bot=H-(H-vy-s)*k;x.fillStyle="rgba(6,7,6,.9)";const dw=26*(1-k)+8;x.fillRect(xL+4,top+(bot-top)*.35,dw,(bot-top)*.55);x.fillRect(W-xL-4-dw,top+(bot-top)*.35,dw,(bot-top)*.55)}}},
];
let cur=null,prev=null,fade=1,order=[],oi=0;
function paint(sc){const[o,x]=off();sc.draw(x);return o}
function nextScene(i){if(!order.length||oi>=order.length){order=SCENES.map((_,k)=>k).sort(()=>Math.random()-.5);oi=0}const sc=SCENES[i!=null?i:order[oi++]];
  if(cur&&cur.sc===sc&&SCENES.length>1)return nextScene();prev=cur;cur={sc,img:paint(sc)};fade=0;nm.textContent="◐ "+sc.n;seedParts(sc.parts)}
// ---- particles ----
let P=[],FX=[];
function seedParts(kind){P=[];const n={ash:70,snow:90,rain:150,fire:26,stars:40,dust:50}[kind]||0;for(let i=0;i<n;i++)P.push(newP(kind,true))}
function newP(kind,any){const p={k:kind,x:rnd(0,W),y:any?rnd(0,H):-10,vx:0,vy:0,r:1,a:1,ph:rnd(0,7)};
  if(kind==="ash"){p.vy=rnd(8,22);p.vx=rnd(-6,6);p.r=rnd(1,2.6);p.a=rnd(.25,.6)}else if(kind==="snow"){p.vy=rnd(14,34);p.vx=rnd(-10,4);p.r=rnd(1,2.4);p.a=rnd(.4,.85)}
  else if(kind==="rain"){p.vy=rnd(420,620);p.vx=-60;p.r=rnd(8,16);p.a=rnd(.12,.3)}else if(kind==="fire"){p.y=any?rnd(H*.45,H*.9):rnd(H*.5,H*.9);p.vx=rnd(-8,8);p.vy=rnd(-6,6);p.r=rnd(1.5,2.6);p.a=0}
  else if(kind==="stars"){p.y=rnd(0,H*.5);p.r=rnd(.6,1.6);p.a=rnd(.2,.8)}else if(kind==="dust"){p.vy=rnd(-3,3);p.vx=rnd(-4,4);p.r=rnd(.8,1.8);p.a=rnd(.15,.4)}return p}
function burst(x,y,ok,big){const n=big?70:40;for(let i=0;i<n;i++){const a=rnd(0,Math.PI*2),sp=ok?rnd(40,big?260:180):rnd(30,120);
  FX.push({x,y,vx:Math.cos(a)*sp,vy:Math.sin(a)*sp-(ok?60:0),life:0,max:rnd(.9,1.8),r:rnd(1.5,ok?3.6:3),col:ok?(Math.random()<.5?"170,235,205":"190,225,250"):"245,150,170",ok})}
  if(ok)FX.push({ring:1,x,y,life:0,max:1.1,big});else FX.push({veil:1,life:0,max:.9})}
// ---- fog texture ----
let fogImg=null;function fogTex(){const o=document.createElement("canvas");o.width=1024;o.height=512;const x=o.getContext("2d");for(let i=0;i<60;i++){const cx=rnd(0,1024),cy=rnd(150,370),r=rnd(70,135),g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,"rgba(255,255,255,.10)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(cx-r,cy-r,r*2,r*2);
  for(const dx of[-1024,1024]){const g2=x.createRadialGradient(cx+dx,cy,0,cx+dx,cy,r);g2.addColorStop(0,"rgba(255,255,255,.10)");g2.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g2;x.fillRect(cx+dx-r,cy-r,r*2,r*2)}}return o}
let flash=0,shake=0;
function frame(ts){raf=requestAnimationFrame(frame);const dt=Math.min(.05,(ts-(last||ts))/1000);last=ts;if(!cur)return;
  c.save();if(shake>0){c.translate(rnd(-shake,shake),rnd(-shake,shake));shake=Math.max(0,shake-dt*30)}
  fade=Math.min(1,fade+dt/1.4);if(prev&&fade<1){c.globalAlpha=1;c.drawImage(prev.img,0,0,W,H);c.globalAlpha=fade}c.drawImage(cur.img,0,0,W,H);c.globalAlpha=1;
  const sc=cur.sc;if(sc.beam){const a=ts/1000*.6;c.save();c.translate(sc.bx,sc.by);c.rotate(Math.sin(a)*.9+Math.PI);const g=c.createLinearGradient(0,0,-W*.8,0);g.addColorStop(0,"rgba(255,240,200,.35)");g.addColorStop(1,"rgba(255,240,200,0)");c.fillStyle=g;c.beginPath();c.moveTo(0,0);c.lineTo(-W*.8,-60);c.lineTo(-W*.8,60);c.fill();c.restore()}
  // fog
  if(!fogImg)fogImg=fogTex();const fx=(ts/1000*12)%W;c.globalAlpha=.9;c.drawImage(fogImg,-fx,H*.35,W,H*.75);c.drawImage(fogImg,W-fx,H*.35,W,H*.75);c.globalAlpha=.5;const fx2=(ts/1000*6)%W;c.drawImage(fogImg,fx2,H*.15,W,H*.6);c.drawImage(fogImg,fx2-W,H*.15,W,H*.6);c.globalAlpha=1;
  // particles
  for(const p of P){p.ph+=dt;if(p.k==="rain"){p.x+=p.vx*dt;p.y+=p.vy*dt;c.strokeStyle="rgba(190,205,220,"+p.a+")";c.lineWidth=1;c.beginPath();c.moveTo(p.x,p.y);c.lineTo(p.x+p.vx*.03,p.y-p.r);c.stroke()}
    else if(p.k==="fire"){p.x+=(p.vx+Math.sin(p.ph*1.3)*6)*dt;p.y+=(p.vy+Math.cos(p.ph)*5)*dt;const al=.5+.5*Math.sin(p.ph*1.7);glowDot(p.x,p.y,p.r*4,"255,230,140",al*.6)}
    else if(p.k==="stars"){c.fillStyle="rgba(255,255,255,"+(p.a*(.6+.4*Math.sin(p.ph*2)))+")";c.fillRect(p.x,p.y,p.r,p.r)}
    else{p.x+=(p.vx+Math.sin(p.ph)*4)*dt;p.y+=p.vy*dt;c.fillStyle=(p.k==="ash"?"rgba(215,210,205,":p.k==="dust"?"rgba(225,235,210,":"rgba(240,245,255,")+p.a+")";c.beginPath();c.arc(p.x,p.y,p.r,0,7);c.fill()}
    if(p.y>H+20||p.x<-30||p.x>W+30||p.y<-30){Object.assign(p,newP(p.k,false));if(p.k==="rain")p.y=rnd(-50,0)}}
  // answer effects
  for(let i=FX.length-1;i>=0;i--){const f=FX[i];f.life+=dt;const k=f.life/f.max;if(k>=1){FX.splice(i,1);continue}
    if(f.ring){c.strokeStyle="rgba(170,235,205,"+(.6*(1-k))+")";c.lineWidth=3*(1-k)+1;c.beginPath();c.arc(f.x,f.y,(f.big?260:180)*Math.pow(k,.6),0,7);c.stroke();if(f.big){c.strokeStyle="rgba(190,180,255,"+(.4*(1-k))+")";c.beginPath();c.arc(f.x,f.y,340*Math.pow(k,.7),0,7);c.stroke()}}
    else if(f.veil){const g=c.createRadialGradient(W/2,H/2,Math.min(W,H)*.3,W/2,H/2,Math.max(W,H)*.75);g.addColorStop(0,"rgba(0,0,0,0)");g.addColorStop(1,"rgba(90,10,25,"+(.55*Math.sin(Math.PI*k))+")");c.fillStyle=g;c.fillRect(0,0,W,H)}
    else{f.x+=f.vx*dt;f.y+=f.vy*dt;f.vx*=.96;f.vy=f.vy*.96+(f.ok?-12:40)*dt;glowDot(f.x,f.y,f.r*3,f.col,1-k)}}
  if(flash>0){c.fillStyle="rgba(220,240,255,"+flash*.18+")";c.fillRect(0,0,W,H);flash=Math.max(0,flash-dt*1.6)}
  c.restore()}
function glowDot(x,y,r,col,a){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,"rgba("+col+","+a+")");g.addColorStop(1,"rgba("+col+",0)");c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)}
function start(){if(on)return;on=true;size();cv.classList.add("on");const g=document.getElementById("game");g&&g.classList.add("fx");if(!cur)nextScene();last=0;raf=requestAnimationFrame(frame)}
function stop(){on=false;cancelAnimationFrame(raf);cv.classList.remove("on");FX=[]}
window.addEventListener("resize",()=>{if(on)size()});
document.addEventListener("visibilitychange",()=>{if(!on)return;if(document.hidden)cancelAnimationFrame(raf);else{last=0;raf=requestAnimationFrame(frame)}});
window.addEventListener("gfx",e=>{const d=e.detail||{};
  if(d.t==="close"){stop();return}
  start();
  if(d.t==="q")nextScene();
  else if(d.t==="ok"){burst(d.x,d.y,true,d.combo);flash=d.combo?1:.5}
  else if(d.t==="bad"){burst(d.x,d.y,false);shake=6}
  else if(d.t==="end"){for(let i=0;i<5;i++)setTimeout(()=>burst(rnd(W*.2,W*.8),rnd(H*.2,H*.5),true,true),i*250)}});
}
"""
anchor = "showPicker();\ndbHandles();\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + js, 1)
open(p, "w", encoding="utf-8").write(s)
print("game fx added")
