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
#game.fx .gop,#game.fx .mi,#game.fx .gfb{background:rgba(10,16,28,.72);-webkit-backdrop-filter:none;backdrop-filter:none}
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
function size(){DPR=1;W=innerWidth;H=innerHeight;cv.width=W*DPR;cv.height=H*DPR;c.setTransform(DPR,0,0,DPR,0,0);if(cur)cur.img=paint(cur.sc);if(prev)prev.img=paint(prev.sc)}
// ---- scene painters (static layers rendered once per scene) ----
function off(){const o=document.createElement("canvas");o.width=W*DPR;o.height=H*DPR;const x=o.getContext("2d");x.setTransform(DPR,0,0,DPR,0,0);return[o,x]}
function sky(x,top,bot){const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,top);g.addColorStop(1,bot);x.fillStyle=g;x.fillRect(0,0,W,H)}
function glow(x,cx,cy,r,col){const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,col);g.addColorStop(1,"rgba(0,0,0,0)");x.fillStyle=g;x.fillRect(cx-r,cy-r,r*2,r*2)}
function pines(x,base,hgt,col,dens,seed){let s=seed;const R=()=>{s=(s*9301+49297)%233280;return s/233280};x.fillStyle=col;x.beginPath();x.moveTo(0,H);
  for(let px=-20;px<W+40;px+=dens*(0.6+R()*0.8)){const h=hgt*(0.6+R()*0.6),w=h*0.28;x.lineTo(px-w,base);for(let k=0;k<5;k++){const yy=base-h*(k+1)/5,ww=w*(1-k/5);x.lineTo(px-ww*0.35,yy+h/9);x.lineTo(px-ww,yy+h/9)}x.lineTo(px,base-h);x.lineTo(px+w*.2,base-h*.8);x.lineTo(px+w,base)}
  x.lineTo(W,H);x.closePath();x.fill()}
function hills(x,base,amp,col,seed){x.fillStyle=col;x.beginPath();x.moveTo(0,H);for(let px=0;px<=W;px+=8){x.lineTo(px,base-amp*(.5+.5*Math.sin(px/170+seed)*Math.sin(px/63+seed*2)))}x.lineTo(W,H);x.fill()}
function rr2(x,a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}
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
 {n:"Abandoned fairground",parts:"ash",fog:"",draw(x){sky(x,"#1c1f22","#4a4d4c");glow(x,W*.35,H*.3,H*.6,"rgba(220,220,210,.14)");
   const cx=W*.3,cy=H*.42,R=Math.min(W,H)*.24;x.strokeStyle="rgba(20,22,24,.85)";x.lineWidth=3;x.beginPath();x.arc(cx,cy,R,0,7);x.stroke();x.beginPath();x.arc(cx,cy,R*.92,0,7);x.stroke();
   for(let i=0;i<16;i++){const a=i/16*Math.PI*2;x.lineWidth=1.5;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R);x.stroke();x.fillStyle="rgba(20,22,24,.9)";x.fillRect(cx+Math.cos(a)*R-7,cy+Math.sin(a)*R,14,12)}
   x.lineWidth=5;x.beginPath();x.moveTo(cx-R*.55,H*.82);x.lineTo(cx,cy);x.lineTo(cx+R*.55,H*.82);x.stroke();
   x.fillStyle="rgba(18,20,22,.9)";const kx=W*.72;x.beginPath();x.moveTo(kx-110,H*.6);x.lineTo(kx,H*.5);x.lineTo(kx+110,H*.6);x.fill();x.fillRect(kx-100,H*.6,200,H*.08);for(let i=0;i<7;i++)x.fillRect(kx-95+i*31,H*.68,4,H*.14);
   for(let i=0;i<9;i++){x.fillStyle="rgba(255,200,140,"+(i%3?.18:.5)+")";x.beginPath();x.arc(kx-96+i*24,H*.605,2.5,0,7);x.fill()}
   x.fillStyle="#121416";x.fillRect(0,H*.82,W,H*.18)}},
 {n:"Rusted corridor",parts:"ember",fog:"",flick:true,draw(x){sky(x,"#1a0c08","#3b1d12");const vx=W*.5,vy=H*.46,s=60;
   const wall=(pts,col)=>{x.fillStyle=col;x.beginPath();x.moveTo(...pts[0]);pts.slice(1).forEach(p=>x.lineTo(...p));x.fill()};
   wall([[0,0],[vx-s,vy-s],[vx-s,vy+s],[0,H]],"#2a140c");wall([[W,0],[vx+s,vy-s],[vx+s,vy+s],[W,H]],"#24110a");wall([[0,H],[vx-s,vy+s],[vx+s,vy+s],[W,H]],"#170a06");wall([[0,0],[vx-s,vy-s],[vx+s,vy-s],[W,0]],"#120806");
   x.strokeStyle="rgba(90,45,25,.5)";x.lineWidth=1;for(let i=0;i<=24;i++){const t=i/24;x.beginPath();x.moveTo(t*W,H);x.lineTo(vx-s+t*2*s,vy+s);x.stroke()}
   for(let k=1;k<10;k++){const t=Math.pow(k/10,1.6);const y=vy+s+(H-vy-s)*t;x.beginPath();x.moveTo((vx-s)*(1-t),y);x.lineTo(W-(vx-s)*(1-t),y);x.stroke()}
   for(let k=0;k<14;k++){const t=k/14;x.strokeStyle="rgba(70,35,20,.35)";x.beginPath();x.moveTo((vx-s)*t,(vy-s)*t);x.lineTo((vx-s)*t,H-(H-vy-s)*t);x.stroke();x.beginPath();x.moveTo(W-(vx-s)*t,(vy-s)*t);x.lineTo(W-(vx-s)*t,H-(H-vy-s)*t);x.stroke()}
   x.fillStyle="#050202";x.fillRect(vx-s,vy-s,s*2,s*2);glow(x,vx,vy,80,"rgba(255,90,40,.25)");
   for(let i=0;i<5;i++){const xx=rnd(W*.05,W*.95);x.strokeStyle="rgba(20,10,6,.9)";x.lineWidth=2;x.setLineDash([6,4]);x.beginPath();x.moveTo(xx,0);x.lineTo(xx+rnd(-20,20),rnd(H*.15,H*.4));x.stroke();x.setLineDash([])}}},
 {n:"Roadside motel",parts:"rain",fog:"",flick:true,draw(x){sky(x,"#0d1014","#1f262c");x.fillStyle="#0b0d10";x.fillRect(0,H*.78,W,H*.22);
   x.fillStyle="#14181c";x.fillRect(W*.08,H*.52,W*.6,H*.26);x.fillStyle="#0e1114";x.fillRect(W*.06,H*.5,W*.64,H*.03);
   for(let i=0;i<8;i++){const dx=W*.1+i*W*.072;x.fillStyle="#0a0c0e";x.fillRect(dx,H*.6,W*.03,H*.18);x.fillStyle=i===5?"rgba(255,215,150,.6)":"rgba(255,215,150,.07)";x.fillRect(dx+W*.035,H*.6,W*.025,H*.06)}
   const sx=W*.8;x.fillStyle="#0a0c0e";x.fillRect(sx,H*.3,6,H*.48);x.fillStyle="#11161a";x.fillRect(sx-70,H*.28,146,46);
   x.font="bold 30px system-ui,sans-serif";x.textAlign="center";x.fillStyle="rgba(255,90,90,.85)";x.shadowColor="rgba(255,80,80,.9)";x.shadowBlur=22;x.fillText("MOTEL",sx+3,H*.28+34);x.shadowBlur=0;
   glow(x,sx+3,H*.3,140,"rgba(255,80,80,.12)");{const g=x.createRadialGradient(sx+3,H*.86,5,sx+3,H*.86,150);g.addColorStop(0,"rgba(255,90,90,.16)");g.addColorStop(1,"rgba(255,90,90,0)");x.fillStyle=g;x.fillRect(sx-150,H*.78,306,H*.22)}
   x.fillStyle="#08090b";x.beginPath();x.ellipse(W*.35,H*.8,90,22,0,Math.PI,0);x.fill();x.fillRect(W*.35-110,H*.8,220,16)}},
 {n:"Pier in the fog",parts:"none",fog:"",draw(x){sky(x,"#1d2a30","#56676b");x.fillStyle="#2a383c";x.fillRect(0,H*.6,W,H*.4);for(let i=0;i<40;i++){x.fillStyle="rgba(200,215,215,"+rnd(.03,.09)+")";x.fillRect(rnd(0,W),H*.6+rnd(0,H*.4),rnd(40,200),1.5)}
   const px=W*.38;for(let k=0;k<18;k++){const t=k/18,y=H-(H*.4)*Math.pow(t,.7),w=(W*.36)*(1-t)+8,cx=px+(W*.12)*t;x.fillStyle="rgba(15,20,22,"+(.95-t*.55)+")";x.fillRect(cx-w/2,y-4*(1-t)-1,w,5*(1-t)+1);
     if(k%3===0){x.fillRect(cx-w/2,y,3*(1-t)+1,H*.06*(1-t)+2);x.fillRect(cx+w/2-3,y,3*(1-t)+1,H*.06*(1-t)+2)}}
   x.fillStyle="rgba(12,16,18,.7)";x.beginPath();x.ellipse(W*.72,H*.66,60,9,0,0,Math.PI);x.fill();x.fillRect(W*.72-2,H*.6,2,H*.05)}},
 {n:"Clock tower school",parts:"ash",fog:"",draw(x){sky(x,"#20252a","#4e5457");glow(x,W*.6,H*.25,H*.5,"rgba(215,220,220,.14)");
   x.fillStyle="#15181b";x.fillRect(W*.15,H*.5,W*.7,H*.32);const tx=W*.5;x.fillRect(tx-W*.05,H*.2,W*.1,H*.32);x.beginPath();x.moveTo(tx-W*.06,H*.2);x.lineTo(tx,H*.1);x.lineTo(tx+W*.06,H*.2);x.fill();
   x.fillStyle="rgba(220,215,195,.55)";x.beginPath();x.arc(tx,H*.27,W*.025,0,7);x.fill();x.strokeStyle="#15181b";x.lineWidth=2;x.beginPath();x.moveTo(tx,H*.27);x.lineTo(tx+W*.012,H*.255);x.moveTo(tx,H*.27);x.lineTo(tx,H*.29);x.stroke();
   for(let r=0;r<2;r++)for(let i=0;i<12;i++){const wx=W*.18+i*W*.054;x.fillStyle=(i*7+r*3)%11===0?"rgba(255,220,160,.35)":"rgba(10,12,14,.9)";x.fillRect(wx,H*(.56+r*.11),W*.03,H*.07)}
   x.fillStyle="#0e1012";x.fillRect(0,H*.82,W,H*.18);x.strokeStyle="rgba(10,12,14,.9)";x.lineWidth=2;for(let i=0;i<W;i+=14){x.beginPath();x.moveTo(i,H*.82);x.lineTo(i,H*.76);x.stroke()}x.fillRect(0,H*.765,W,3)}},
 {n:"Leaving town",parts:"ash",fog:"",draw(x){sky(x,"#262a2c","#5e6362");x.fillStyle="#1b1e1f";x.beginPath();x.moveTo(0,H);x.lineTo(W*.47,H*.55);x.lineTo(W*.53,H*.55);x.lineTo(W,H);x.fill();
   x.strokeStyle="rgba(210,200,160,.5)";x.lineWidth=3;x.setLineDash([24,30]);x.beginPath();x.moveTo(W*.5,H);x.lineTo(W*.5,H*.56);x.stroke();x.setLineDash([]);
   x.fillStyle="#141617";x.beginPath();x.moveTo(0,H*.62);x.lineTo(W*.47,H*.55);x.lineTo(0,H*.95);x.fill();x.beginPath();x.moveTo(W,H*.62);x.lineTo(W*.53,H*.55);x.lineTo(W,H*.95);x.fill();
   x.strokeStyle="rgba(150,150,145,.5)";x.lineWidth=2;x.beginPath();x.moveTo(W,H*.78);x.lineTo(W*.535,H*.56);x.stroke();
   const sx=W*.2;x.fillStyle="#0f1112";x.fillRect(sx-3,H*.45,6,H*.3);x.fillRect(sx+W*.08,H*.45,6,H*.3);x.fillStyle="#2c3a34";x.fillRect(sx-12,H*.36,W*.08+30,H*.11);x.strokeStyle="rgba(220,225,215,.6)";x.strokeRect(sx-8,H*.36+4,W*.08+22,H*.11-8);
   x.fillStyle="rgba(225,230,220,.75)";x.font="bold "+Math.round(H*.022)+"px system-ui,sans-serif";x.textAlign="center";x.fillText("YOU ARE NOW",sx+W*.04+3,H*.405);x.fillText("LEAVING TOWN",sx+W*.04+3,H*.405+H*.03);
   pines(x,H*.6,H*.14,"rgba(25,28,28,.6)",30,21)}},
 {n:"Old cemetery",parts:"none",fog:"",draw(x){sky(x,"#151a1f","#3c4448");glow(x,W*.8,H*.2,70,"rgba(230,230,220,.3)");x.fillStyle="#d8dad3";x.beginPath();x.arc(W*.8,H*.2,18,0,7);x.fill();
   hills(x,H*.7,25,"#10141a",5);let sd=9;const R=()=>{sd=(sd*9301+49297)%233280;return sd/233280};
   for(let i=0;i<22;i++){const gx=R()*W,gy=H*.72+R()*H*.22,s=.5+(gy-H*.72)/(H*.22)*.8,w=22*s,h=34*s;x.fillStyle="rgba(26,30,34,.95)";if(R()<.6){x.beginPath();x.moveTo(gx,gy);x.lineTo(gx,gy-h+w/2);x.arc(gx+w/2,gy-h+w/2,w/2,Math.PI,0);x.lineTo(gx+w,gy);x.fill()}else{x.fillRect(gx+w/2-3*s,gy-h*1.2,6*s,h*1.2);x.fillRect(gx+w/2-12*s,gy-h*.95,24*s,5*s)}}
   x.strokeStyle="#0b0d10";x.lineWidth=2;for(let i=0;i<W;i+=18){x.beginPath();x.moveTo(i,H);x.lineTo(i,H*.9);x.stroke();x.beginPath();x.moveTo(i-3,H*.9);x.lineTo(i,H*.885);x.lineTo(i+3,H*.9);x.stroke()}x.fillRect(0,H*.93,W,2);
   const tree=(bx,by,len,ang,d)=>{if(d<1)return;const ex=bx+Math.cos(ang)*len,ey=by+Math.sin(ang)*len;x.lineWidth=d*1.2;x.beginPath();x.moveTo(bx,by);x.lineTo(ex,ey);x.stroke();tree(ex,ey,len*.72,ang-.45+R()*.2,d-1);tree(ex,ey,len*.7,ang+.4+R()*.2,d-1)};x.strokeStyle="#0b0e11";tree(W*.12,H*.8,H*.14,-Math.PI/2,7)}},
 {n:"Flickering apartment",parts:"dust",fog:"",flick:true,draw(x){sky(x,"#1a1712","#2b261d");const vx=W*.5,vy=H*.45,s=45;
   x.fillStyle="#2a241b";x.beginPath();x.moveTo(0,0);x.lineTo(vx-s,vy-s);x.lineTo(vx-s,vy+s);x.lineTo(0,H);x.fill();x.fillStyle="#241f17";x.beginPath();x.moveTo(W,0);x.lineTo(vx+s,vy-s);x.lineTo(vx+s,vy+s);x.lineTo(W,H);x.fill();
   x.fillStyle="#17130e";x.beginPath();x.moveTo(0,H);x.lineTo(vx-s,vy+s);x.lineTo(vx+s,vy+s);x.lineTo(W,H);x.fill();x.fillStyle="#120f0b";x.beginPath();x.moveTo(0,0);x.lineTo(vx-s,vy-s);x.lineTo(vx+s,vy-s);x.lineTo(W,0);x.fill();
   x.fillStyle="#060504";x.fillRect(vx-s,vy-s,s*2,s*2);
   for(let i=0;i<4;i++){const t=.2+i*.2,yT=(vy-s)*t,yB=H-(H-vy-s)*t,xl=(vx-s)*t,dh=(yB-yT)*.62,dw=(1-t)*60+12;x.fillStyle="#120e0a";x.fillRect(xl+6,yB-dh,dw,dh);x.fillRect(W-xl-6-dw,yB-dh,dw,dh);x.fillStyle="rgba(200,170,110,.35)";x.fillRect(xl+6+dw*.75,yB-dh*.5,3,3);x.fillRect(W-xl-6-dw*.25,yB-dh*.5,3,3)}
   for(let i=1;i<4;i++){const t=1-i/4,y=(vy-s)*(1-t);glow(x,vx,y+16,120*t+40,"rgba(255,225,160,"+(.18*t+.05)+")");x.fillStyle="rgba(255,235,190,"+(.5*t+.2)+")";x.fillRect(vx-20*t-6,y+4,40*t+12,3)}}},
 {n:"Chapel",parts:"dust",fog:"",draw(x){sky(x,"#120f16","#231c2a");const cx=W*.5;
   x.fillStyle="#0b090e";x.beginPath();x.moveTo(cx-W*.18,H*.62);x.lineTo(cx-W*.18,H*.25);x.quadraticCurveTo(cx,H*.02,cx+W*.18,H*.25);x.lineTo(cx+W*.18,H*.62);x.fill();
   const cols=["rgba(170,40,50,.55)","rgba(60,90,170,.5)","rgba(200,160,60,.5)","rgba(60,130,90,.45)"];
   for(let i=0;i<3;i++){const wx=cx-W*.11+i*W*.11,wy=H*.18;x.save();x.beginPath();x.moveTo(wx-W*.035,wy+H*.3);x.lineTo(wx-W*.035,wy+H*.06);x.quadraticCurveTo(wx,wy-H*.02,wx+W*.035,wy+H*.06);x.lineTo(wx+W*.035,wy+H*.3);x.closePath();x.clip();
     for(let r=0;r<8;r++)for(let c2=0;c2<3;c2++){x.fillStyle=cols[(r+c2+i)%4];x.fillRect(wx-W*.035+c2*W*.0234,wy-H*.02+r*H*.04,W*.0234-2,H*.04-2)}x.restore();glow(x,wx,wy+H*.15,H*.25,"rgba(200,170,220,.08)")}
   for(let k=0;k<7;k++){const t=k/7,y=H*.66+(H*.34)*Math.pow(t,1.3),w=W*(.22+t*.42);x.fillStyle="rgba(14,10,16,"+(.7+t*.3)+")";x.fillRect(cx-w,y,w*.82,8+t*18);x.fillRect(cx+w*.18,y,w*.82,8+t*18)}
   const g=x.createLinearGradient(cx,H*.2,cx,H);g.addColorStop(0,"rgba(220,200,240,.10)");g.addColorStop(1,"rgba(220,200,240,0)");x.fillStyle=g;x.beginPath();x.moveTo(cx-W*.12,H*.25);x.lineTo(cx-W*.3,H);x.lineTo(cx+W*.3,H);x.lineTo(cx+W*.12,H*.25);x.fill()}},
 {n:"Gas station",parts:"rain",fog:"",flick:true,draw(x){sky(x,"#0e1114","#22282d");x.fillStyle="#0b0d0f";x.fillRect(0,H*.78,W,H*.22);
   x.fillStyle="#15191c";x.fillRect(W*.18,H*.4,W*.5,H*.05);x.fillStyle="rgba(235,240,230,.75)";x.fillRect(W*.2,H*.45,W*.46,4);glow(x,W*.43,H*.5,W*.3,"rgba(230,240,225,.13)");
   for(const px of[.25,.62])x.fillStyle="#111416",x.fillRect(W*px,H*.45,10,H*.33);
   for(const px of[.36,.48]){x.fillStyle="#1b2024";x.fillRect(W*px,H*.6,34,H*.18);x.fillStyle="rgba(150,230,180,.5)";x.fillRect(W*px+7,H*.63,20,10)}
   x.fillStyle="#15191c";x.fillRect(W*.72,H*.52,W*.2,H*.26);x.fillStyle="rgba(255,225,170,.35)";x.fillRect(W*.74,H*.58,W*.07,H*.1);
   x.fillStyle="#0c0e10";x.fillRect(W*.86,H*.22,6,H*.56);x.fillStyle="#141a1e";x.fillRect(W*.86-48,H*.2,102,40);x.font="bold 26px system-ui,sans-serif";x.textAlign="center";x.shadowColor="rgba(255,190,80,.9)";x.shadowBlur=18;x.fillStyle="rgba(255,200,90,.85)";x.fillText("GAS",W*.86+3,H*.2+30);x.shadowBlur=0;
   const g=x.createLinearGradient(0,H*.78,0,H);g.addColorStop(0,"rgba(230,240,225,.08)");g.addColorStop(1,"rgba(230,240,225,0)");x.fillStyle=g;x.fillRect(W*.18,H*.78,W*.5,H*.22)}},
 {n:"Diner at night",parts:"ash",fog:"",draw(x){sky(x,"#14161b","#30343b");x.fillStyle="#0d0f12";x.fillRect(0,H*.8,W,H*.2);
   x.fillStyle="#1a1d22";rr2(x,W*.2,H*.5,W*.6,H*.3,30);x.fill();x.fillStyle="#22262c";x.fillRect(W*.2,H*.5,W*.6,H*.035);
   for(let i=0;i<7;i++){const wx=W*.24+i*W*.075;x.fillStyle=i===2||i===5?"rgba(255,230,180,.45)":"rgba(255,230,180,.12)";x.fillRect(wx,H*.56,W*.06,H*.1)}
   glow(x,W*.5,H*.62,W*.35,"rgba(255,220,170,.08)");x.font="italic bold 34px Georgia,serif";x.textAlign="center";x.shadowColor="rgba(120,220,255,.95)";x.shadowBlur=20;x.fillStyle="rgba(150,230,255,.9)";x.fillText("DINER",W*.5,H*.46);x.shadowBlur=0;
   x.fillStyle="#08090b";x.beginPath();x.ellipse(W*.12,H*.81,70,18,0,Math.PI,0);x.fill();x.fillRect(W*.12-86,H*.81,172,12)}},
 {n:"Cell block",parts:"ember",fog:"",flick:true,draw(x){sky(x,"#170b08","#2c1610");x.fillStyle="#100705";x.fillRect(0,H*.82,W,H*.18);
   for(let c=0;c<4;c++){const cx=W*(.06+c*.24),cw=W*.2;x.fillStyle="#1d0e09";x.fillRect(cx,H*.3,cw,H*.52);x.fillStyle="#0a0403";x.fillRect(cx+8,H*.36,cw-16,H*.46);
     if(c===2)glow(x,cx+cw/2,H*.5,cw*.6,"rgba(255,80,40,.18)");x.fillStyle="#2b1a12";for(let b=0;b<9;b++)x.fillRect(cx+8+b*(cw-16)/8-2,H*.36,4,H*.46);x.fillRect(cx+6,H*.36,cw-12,5);x.fillRect(cx+6,H*.6,cw-12,4)}
   x.fillStyle="rgba(40,20,14,.9)";x.fillRect(0,H*.26,W,H*.04);for(let i=0;i<W;i+=26){x.fillStyle="#120806";x.fillRect(i,H*.3,3,10)}}},
 {n:"Empty playground",parts:"ash",fog:"",draw(x){sky(x,"#22272b","#55595a");glow(x,W*.6,H*.25,H*.5,"rgba(220,225,225,.13)");x.fillStyle="#191c1d";x.fillRect(0,H*.82,W,H*.18);
   x.strokeStyle="#121516";x.lineWidth=6;const sx=W*.25;x.beginPath();x.moveTo(sx-90,H*.82);x.lineTo(sx-60,H*.45);x.lineTo(sx+60,H*.45);x.lineTo(sx+90,H*.82);x.stroke();
   x.lineWidth=2;for(const o of[-30,30]){x.beginPath();x.moveTo(sx+o-12,H*.45);x.lineTo(sx+o-12,H*.7);x.moveTo(sx+o+12,H*.45);x.lineTo(sx+o+12,H*.7);x.stroke();x.fillStyle="#121516";x.fillRect(sx+o-16,H*.7,32,5)}
   x.lineWidth=5;x.beginPath();x.moveTo(W*.6,H*.82);x.lineTo(W*.6,H*.55);x.lineTo(W*.66,H*.55);x.lineTo(W*.66,H*.82);x.stroke();x.beginPath();x.moveTo(W*.66,H*.56);x.quadraticCurveTo(W*.74,H*.62,W*.8,H*.8);x.stroke();
   x.fillStyle="#121516";x.fillRect(W*.85,H*.73,W*.09,6);x.fillRect(W*.86,H*.73,5,H*.09);x.fillRect(W*.925,H*.73,5,H*.09);x.fillRect(W*.85,H*.66,W*.09,5);
   x.fillStyle="#0f1112";x.fillRect(W*.5,H*.42,4,H*.4);glow(x,W*.5,H*.42,90,"rgba(255,215,160,.2)")}},
 {n:"Cabin by the lake",parts:"snow",fog:"",draw(x){sky(x,"#0d1422","#2c3a52");hills(x,H*.55,50,"#121a2a",3);pines(x,H*.6,H*.16,"#0b111d",26,17);
   const g=x.createLinearGradient(0,H*.6,0,H);g.addColorStop(0,"#1a2538");g.addColorStop(1,"#070b13");x.fillStyle=g;x.fillRect(0,H*.6,W,H*.4);
   const cx=W*.62,cy=H*.6;x.fillStyle="#0a0e16";x.fillRect(cx-70,cy-50,140,50);x.beginPath();x.moveTo(cx-85,cy-48);x.lineTo(cx,cy-100);x.lineTo(cx+85,cy-48);x.fill();x.fillRect(cx+30,cy-110,14,40);
   x.fillStyle="rgba(255,205,130,.8)";x.fillRect(cx-40,cy-38,22,18);glow(x,cx-29,cy-29,60,"rgba(255,200,120,.25)");
   for(let i=0;i<14;i++){x.fillStyle="rgba(255,200,120,"+(.12-i*.007)+")";x.fillRect(cx-40+Math.sin(i)*6,cy+6+i*7,24,2)}
   for(let i=0;i<20;i++){x.fillStyle="rgba(200,215,240,"+rnd(.03,.08)+")";x.fillRect(rnd(0,W),H*.62+rnd(0,H*.36),rnd(30,140),1.4)}}},
 {n:"Subway platform",parts:"dust",fog:"",flick:true,draw(x){sky(x,"#121512","#1c201b");const vy=H*.42;
   x.fillStyle="#2a2f28";x.fillRect(0,0,W,vy+40);for(let r=0;r<12;r++)for(let c=0;c<W/30;c++){x.fillStyle=(r+c)%2?"rgba(200,210,190,.05)":"rgba(200,210,190,.09)";x.fillRect(c*30,r*((vy+40)/12),29,(vy+40)/12-1)}
   x.fillStyle="#3b4a3a";x.fillRect(0,vy*.55,W,10);x.fillStyle="#141713";x.fillRect(0,vy+40,W,H*.18);x.fillStyle="rgba(230,210,80,.5)";x.fillRect(0,vy+40,W,5);
   x.fillStyle="#070807";x.fillRect(0,vy+40+H*.18,W,H);x.fillStyle="#2a2a26";for(let i=0;i<2;i++)x.fillRect(0,H*.78+i*H*.08,W,4);for(let i=0;i<W;i+=40)x.fillRect(i,H*.76,14,H*.24);
   for(let i=0;i<5;i++){const cx=W*(.1+i*.2);x.fillStyle="#1a1d19";x.fillRect(cx-12,0,24,vy+40);x.fillStyle="rgba(235,245,220,.8)";x.fillRect(cx-40,8,80,4);glow(x,cx,14,100,"rgba(235,245,220,.12)")}
   x.fillStyle="#0b0c0b";x.fillRect(W*.62,vy-26,150,30);x.font="bold 14px system-ui,sans-serif";x.textAlign="center";x.fillStyle="rgba(230,235,225,.6)";x.fillText("NO SERVICE",W*.62+75,vy-6)}},
 {n:"Rooftop",parts:"rain",fog:"",draw(x){sky(x,"#0b0e15","#202838");for(let i=0;i<60;i++){x.fillStyle="rgba(255,215,160,"+rnd(.15,.5)+")";x.fillRect(rnd(0,W),H*.55+rnd(0,H*.12),2,2)}
   x.fillStyle="#141924";for(let px=0;px<W;){const bw=rnd(40,90),bh=rnd(H*.08,H*.25);x.fillRect(px,H*.68-bh,bw-3,bh);px+=bw}
   x.fillStyle="#0a0c11";x.fillRect(0,H*.72,W,H*.28);x.fillRect(0,H*.7,W,8);
   const tx=W*.72;x.fillStyle="#07090d";x.beginPath();x.moveTo(tx-50,H*.4);x.lineTo(tx+50,H*.4);x.lineTo(tx+46,H*.56);x.lineTo(tx-46,H*.56);x.fill();x.beginPath();x.moveTo(tx-56,H*.4);x.lineTo(tx,H*.34);x.lineTo(tx+56,H*.4);x.fill();
   x.strokeStyle="#07090d";x.lineWidth=5;x.beginPath();x.moveTo(tx-40,H*.56);x.lineTo(tx-48,H*.72);x.moveTo(tx+40,H*.56);x.lineTo(tx+48,H*.72);x.moveTo(tx-44,H*.64);x.lineTo(tx+44,H*.64);x.stroke();
   x.lineWidth=2;x.beginPath();x.moveTo(W*.2,H*.72);x.lineTo(W*.2,H*.38);x.moveTo(W*.18,H*.44);x.lineTo(W*.22,H*.44);x.moveTo(W*.185,H*.5);x.lineTo(W*.215,H*.5);x.stroke();
   x.fillStyle="rgba(255,60,60,.9)";x.beginPath();x.arc(W*.2,H*.375,3,0,7);x.fill();glow(x,W*.2,H*.375,30,"rgba(255,60,60,.35)")}},
 {n:"Boiler room",parts:"ember",fog:"",flick:true,draw(x){sky(x,"#140a07","#28130c");x.fillStyle="#0e0605";x.fillRect(0,H*.84,W,H*.16);
   for(let i=0;i<6;i++){const y=H*(.12+i*.1),th=10+i%3*6;x.fillStyle=i%2?"#2a160e":"#33190f";x.fillRect(0,y,W,th);for(let j=0;j<W;j+=W/7){x.fillStyle="#1a0c07";x.fillRect(j+(i*37)%90,y-3,10,th+6)}}
   for(const bx of[.25,.7]){const cx=W*bx;x.fillStyle="#1f0f09";rr2(x,cx-70,H*.45,140,H*.39,26);x.fill();x.fillStyle="#120806";x.beginPath();x.arc(cx,H*.62,26,0,7);x.fill();
     glow(x,cx,H*.62,70,"rgba(255,110,40,.35)");x.fillStyle="rgba(255,140,60,.55)";x.beginPath();x.arc(cx,H*.62,16,0,7);x.fill();
     x.strokeStyle="#2c160d";x.lineWidth=12;x.beginPath();x.moveTo(cx,H*.45);x.lineTo(cx,H*.3);x.lineTo(cx+(bx<.5?120:-120),H*.3);x.stroke()}
   x.fillStyle="rgba(255,60,30,.06)";x.fillRect(0,0,W,H)}},
];
let cur=null,prev=null,fade=1,order=[],oi=0;
function paint(sc){const[o,x]=off();sc.draw(x);return o}
function nextScene(i){if(!order.length||oi>=order.length){order=SCENES.map((_,k)=>k).sort(()=>Math.random()-.5);oi=0}const sc=SCENES[i!=null?i:order[oi++]];
  if(cur&&cur.sc===sc&&SCENES.length>1)return nextScene();prev=cur;cur={sc,img:paint(sc)};fade=0;nm.textContent="◐ "+sc.n;seedParts(sc.parts)}
// ---- particles ----
let P=[],FX=[];
function seedParts(kind){P=[];const n={ash:70,snow:90,rain:150,fire:26,stars:40,dust:50,ember:45}[kind]||0;for(let i=0;i<n;i++)P.push(newP(kind,true))}
function newP(kind,any){const p={k:kind,x:rnd(0,W),y:any?rnd(0,H):-10,vx:0,vy:0,r:1,a:1,ph:rnd(0,7)};
  if(kind==="ash"){p.vy=rnd(8,22);p.vx=rnd(-6,6);p.r=rnd(1,2.6);p.a=rnd(.25,.6)}else if(kind==="snow"){p.vy=rnd(14,34);p.vx=rnd(-10,4);p.r=rnd(1,2.4);p.a=rnd(.4,.85)}
  else if(kind==="rain"){p.vy=rnd(420,620);p.vx=-60;p.r=rnd(8,16);p.a=rnd(.12,.3)}else if(kind==="fire"){p.y=any?rnd(H*.45,H*.9):rnd(H*.5,H*.9);p.vx=rnd(-8,8);p.vy=rnd(-6,6);p.r=rnd(1.5,2.6);p.a=0}
  else if(kind==="stars"){p.y=rnd(0,H*.5);p.r=rnd(.6,1.6);p.a=rnd(.2,.8)}else if(kind==="ember"){p.y=any?rnd(0,H):H+10;p.vy=rnd(-30,-12);p.vx=rnd(-8,8);p.r=rnd(1,2.2);p.a=rnd(.4,.9)}else if(kind==="dust"){p.vy=rnd(-3,3);p.vx=rnd(-4,4);p.r=rnd(.8,1.8);p.a=rnd(.15,.4)}return p}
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
  let rainP=0;c.lineWidth=1;
  for(const p of P){p.ph+=dt;if(p.k==="rain"){p.x+=p.vx*dt;p.y+=p.vy*dt;if(!rainP){rainP=1;c.beginPath()}c.moveTo(p.x,p.y);c.lineTo(p.x+p.vx*.03,p.y-p.r)}
    else if(p.k==="fire"){p.x+=(p.vx+Math.sin(p.ph*1.3)*6)*dt;p.y+=(p.vy+Math.cos(p.ph)*5)*dt;const al=.5+.5*Math.sin(p.ph*1.7);glowDot(p.x,p.y,p.r*4,"255,230,140",al*.6)}
    else if(p.k==="ember"){p.x+=(p.vx+Math.sin(p.ph*2)*10)*dt;p.y+=p.vy*dt;glowDot(p.x,p.y,p.r*4,"255,120,50",p.a*(.6+.4*Math.sin(p.ph*5)));if(p.y<-20){p.y=H+10;p.x=rnd(0,W)}}
    else if(p.k==="stars"){c.fillStyle="rgba(255,255,255,"+(p.a*(.6+.4*Math.sin(p.ph*2)))+")";c.fillRect(p.x,p.y,p.r,p.r)}
    else{p.x+=(p.vx+Math.sin(p.ph)*4)*dt;p.y+=p.vy*dt;c.fillStyle=(p.k==="ash"?"rgba(215,210,205,":p.k==="dust"?"rgba(225,235,210,":"rgba(240,245,255,")+p.a+")";c.beginPath();c.arc(p.x,p.y,p.r,0,7);c.fill()}
    if(p.y>H+20||p.x<-30||p.x>W+30||p.y<-30){Object.assign(p,newP(p.k,false));if(p.k==="rain")p.y=rnd(-50,0)}}
  if(rainP){c.strokeStyle="rgba(190,205,220,.22)";c.stroke()}
  // answer effects
  for(let i=FX.length-1;i>=0;i--){const f=FX[i];f.life+=dt;const k=f.life/f.max;if(k>=1){FX.splice(i,1);continue}
    if(f.ring){c.strokeStyle="rgba(170,235,205,"+(.6*(1-k))+")";c.lineWidth=3*(1-k)+1;c.beginPath();c.arc(f.x,f.y,(f.big?260:180)*Math.pow(k,.6),0,7);c.stroke();if(f.big){c.strokeStyle="rgba(190,180,255,"+(.4*(1-k))+")";c.beginPath();c.arc(f.x,f.y,340*Math.pow(k,.7),0,7);c.stroke()}}
    else if(f.veil){const g=c.createRadialGradient(W/2,H/2,Math.min(W,H)*.3,W/2,H/2,Math.max(W,H)*.75);g.addColorStop(0,"rgba(0,0,0,0)");g.addColorStop(1,"rgba(90,10,25,"+(.55*Math.sin(Math.PI*k))+")");c.fillStyle=g;c.fillRect(0,0,W,H)}
    else{f.x+=f.vx*dt;f.y+=f.vy*dt;f.vx*=.96;f.vy=f.vy*.96+(f.ok?-12:40)*dt;glowDot(f.x,f.y,f.r*3,f.col,1-k)}}
  if(cur.sc.flick){const fl=Math.sin(ts/90)*Math.sin(ts/37)>.75||Math.random()<.008;if(fl){c.fillStyle="rgba(0,0,0,.35)";c.fillRect(0,0,W,H)}}
  if(flash>0){c.fillStyle="rgba(220,240,255,"+flash*.18+")";c.fillRect(0,0,W,H);flash=Math.max(0,flash-dt*1.6)}
  c.restore()}
const SPR={};function sprite(col){let o=SPR[col];if(o)return o;o=document.createElement("canvas");o.width=o.height=64;const x=o.getContext("2d"),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,"rgba("+col+",1)");g.addColorStop(.4,"rgba("+col+",.45)");g.addColorStop(1,"rgba("+col+",0)");x.fillStyle=g;x.fillRect(0,0,64,64);return SPR[col]=o}
function glowDot(x,y,r,col,a){if(a<=.01)return;c.globalAlpha=Math.min(1,a);c.drawImage(sprite(col),x-r,y-r,r*2,r*2);c.globalAlpha=1}
window.__gfxScene=i=>{nextScene(i);return SCENES.length};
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
