# Arcade feel for the normal study screens: 8-bit background music, sound effects, streak/combo pops,
# XP level pill, and game-controller navigation everywhere (not just Game mode). Settings row to turn
# music/effects on or off and to see whether a controller is detected. Idempotent.
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
if "/*ARCADE-JS*/" in s:
    print("arcade already present"); sys.exit(0)

def sub1(old, new):
    global s
    assert s.count(old) == 1, "anchor not found once: " + old[:70]
    s = s.replace(old, new, 1)

row_anchor = "<button class=\"btn\" data-xfer>Export / import</button></div>'+"
sub1(row_anchor, row_anchor + "\n   (window.arcRow?arcRow():'')+")

css = r"""
<style>/*ARCADE-CSS*/
#arcpop{position:fixed;left:50%;top:30%;transform:translate(-50%,-50%);z-index:8000;pointer-events:none;font:900 clamp(30px,5vw,60px)/1.1 system-ui,sans-serif;text-align:center;animation:arcpop 1s forwards;text-shadow:0 4px 24px rgba(0,0,0,.35)}
@keyframes arcpop{0%{opacity:0;transform:translate(-50%,-30%) scale(.6)}18%{opacity:1;transform:translate(-50%,-50%) scale(1.12)}100%{opacity:0;transform:translate(-50%,-95%) scale(1)}}
#archud{position:fixed;right:14px;bottom:14px;z-index:7000;display:none;gap:8px;align-items:center;background:rgba(15,23,42,.88);color:#fff;border-radius:999px;padding:8px 14px;font:700 14px system-ui,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.3)}
body.quizmode #archud.on{display:flex}
#archud button{all:unset;cursor:pointer;font-size:16px;padding:0 2px}
#archud .xp{width:60px;height:6px;border-radius:6px;background:rgba(255,255,255,.2);overflow:hidden}
#archud .xp i{display:block;height:100%;background:linear-gradient(90deg,#7dd3fc,#c084fc)}
html.pad :focus{outline:3px solid #38bdf8!important;outline-offset:3px;border-radius:10px}
.arc-flash-ok{animation:arcok .5s}.arc-flash-bad{animation:arcbad .4s}
@keyframes arcok{0%{box-shadow:inset 0 0 0 0 rgba(74,222,128,0)}40%{box-shadow:inset 0 0 0 9999px rgba(74,222,128,.10)}100%{box-shadow:inset 0 0 0 0 rgba(74,222,128,0)}}
@keyframes arcbad{0%,100%{transform:translateX(0)}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
</style>
"""
sub1("</head>", css + "</head>")

js = r"""
/*ARCADE-JS*/
{
const KS="sdle-arcade-v1";let A;try{A=JSON.parse(localStorage.getItem(KS)||"{}")}catch(e){A={}}
if(A.music===undefined)A.music=true;if(A.sfx===undefined)A.sfx=true;
const asave=()=>{try{localStorage.setItem(KS,JSON.stringify(A))}catch(e){}};
// ---------- audio ----------
let AC=null,MG=null,SG=null;
function ac(){if(!AC){try{if(navigator.audioSession)navigator.audioSession.type="playback"}catch(e){}
  AC=new (window.AudioContext||window.webkitAudioContext)();MG=AC.createGain();MG.gain.value=.07;MG.connect(AC.destination);SG=AC.createGain();SG.gain.value=.11;SG.connect(AC.destination)}
  if(AC.state==="suspended")AC.resume();return AC}
["pointerdown","keydown","touchend"].forEach(t=>document.addEventListener(t,()=>{if(A.music||A.sfx)ac()},{capture:true,passive:true}));
function note(dst,f,t,d,type,v){const o=AC.createOscillator(),g=AC.createGain();o.type=type;o.frequency.setValueAtTime(f,t);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0008,t+d*.95);o.connect(g);g.connect(dst);o.start(t);o.stop(t+d)}
let NB=null;function noise(t,d,v){if(!NB){NB=AC.createBuffer(1,AC.sampleRate*.2,AC.sampleRate);const c=NB.getChannelData(0);for(let i=0;i<c.length;i++)c[i]=Math.random()*2-1}
  const s=AC.createBufferSource(),g=AC.createGain(),f=AC.createBiquadFilter();f.type="highpass";f.frequency.value=6000;s.buffer=NB;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(f);f.connect(g);g.connect(MG);s.start(t);s.stop(t+d)}
function kick(t){const o=AC.createOscillator(),g=AC.createGain();o.frequency.setValueAtTime(140,t);o.frequency.exponentialRampToValueAtTime(40,t+.12);g.gain.setValueAtTime(.9,t);g.gain.exponentialRampToValueAtTime(.001,t+.14);o.connect(g);g.connect(MG);o.start(t);o.stop(t+.15)}
const NF=n=>{const m=n.match(/^([A-G])(#?)(\d)$/);const st={C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1]]+(m[2]?1:0)+12*(+m[3]+1);return 440*Math.pow(2,(st-69)/12)};
// Original melancholic trip-hop / ambient piece ("Fog" mood). D minor, 68 bpm. Returns loop length (s).
function buildTune(ctx,out,t0){
  const BPM=68,BEAT=60/BPM,BAR=BEAT*4,BARS=16;
  const N=n=>{const m=n.match(/^([A-G])([b#]?)(\d)$/);const st={C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1]]+(m[2]==="#"?1:m[2]==="b"?-1:0)+12*(+m[3]+1);return 440*Math.pow(2,(st-69)/12)};
  // reverb
  let ir=buildTune.ir;if(!ir||ir.sampleRate!==ctx.sampleRate){ir=buildTune.ir=ctx.createBuffer(2,ctx.sampleRate*3.2,ctx.sampleRate);
  for(let c=0;c<2;c++){const d=ir.getChannelData(c);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/d.length,2.6)}}
  const rev=ctx.createConvolver();rev.buffer=ir;const revG=ctx.createGain();revG.gain.value=.55;rev.connect(revG);revG.connect(out);
  const dry=ctx.createGain();dry.gain.value=.8;dry.connect(out);
  const send=(node,amt)=>{const g=ctx.createGain();g.gain.value=amt;node.connect(g);g.connect(rev)};
  // tape-ish echo for the guitar
  const dl=ctx.createDelay(2);dl.delayTime.value=BEAT*.75;const fb=ctx.createGain();fb.gain.value=.38;const dlf=ctx.createBiquadFilter();dlf.type="lowpass";dlf.frequency.value=2200;
  dl.connect(dlf);dlf.connect(fb);fb.connect(dl);const echoOut=ctx.createGain();echoOut.gain.value=.45;dlf.connect(echoOut);echoOut.connect(dry);send(echoOut,.5);
  const CH=[["D2",["D3","A3","E4","F4"]],["Bb1",["Bb2","F3","A3","D4"]],["G1",["G2","D3","F3","Bb3"]],["A1",["A2","E3","G3","C#4"]],
            ["D2",["D3","A3","C4","F4"]],["F1",["F2","C3","E3","A3"]],["G1",["G2","D3","Bb3","D4"]],["A1",["A2","E3","A3","C#4"]]];
  const MEL=[[8,0,"A4",2],[8,2,"F4",1],[8,3,"E4",3],[9,2,"D4",1],[9,3,"F4",2.5],[10,0,"G4",1.5],[10,1.5,"F4",.5],[10,2,"D4",2],
             [11,0,"E4",3],[11,3,"C#4",1],[12,0,"D4",2],[12,2,"A4",2],[13,0,"C5",1.5],[13,1.5,"A4",.5],[13,2,"G4",2],
             [14,0,"F4",1.5],[14,1.5,"G4",.5],[14,2,"Bb4",2],[15,0,"A4",4]];
  function pad(f,t,d,v){for(const det of[-7,6]){const o=ctx.createOscillator(),fl=ctx.createBiquadFilter(),g=ctx.createGain();o.type="sawtooth";o.frequency.value=f;o.detune.value=det;
    fl.type="lowpass";fl.frequency.setValueAtTime(500,t);fl.frequency.linearRampToValueAtTime(900,t+d*.5);fl.frequency.linearRampToValueAtTime(500,t+d);
    g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+d*.4);g.gain.linearRampToValueAtTime(.0001,t+d+.4);o.connect(fl);fl.connect(g);g.connect(dry);send(g,.8);o.start(t);o.stop(t+d+.5)}}
  function pluck(f,t,v){const o=ctx.createOscillator(),o2=ctx.createOscillator(),fl=ctx.createBiquadFilter(),g=ctx.createGain();o.type="triangle";o2.type="sawtooth";o.frequency.value=f;o2.frequency.value=f*1.002;
    fl.type="lowpass";fl.frequency.setValueAtTime(3200,t);fl.frequency.exponentialRampToValueAtTime(700,t+.6);const g2=ctx.createGain();g2.gain.value=.25;
    g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+.006);g.gain.exponentialRampToValueAtTime(.0005,t+1.6);
    o.connect(fl);o2.connect(g2);g2.connect(fl);fl.connect(g);g.connect(dry);g.connect(dl);send(g,.35);o.start(t);o2.start(t);o.stop(t+1.7);o2.stop(t+1.7)}
  function bass(f,t,d,v){const o=ctx.createOscillator(),g=ctx.createGain();o.type="sine";o.frequency.value=f;g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+.04);g.gain.setValueAtTime(v,t+d*.7);g.gain.linearRampToValueAtTime(.0001,t+d);o.connect(g);g.connect(dry);o.start(t);o.stop(t+d+.05)}
  function lead(f,t,d,v){const o=ctx.createOscillator(),lfo=ctx.createOscillator(),lg=ctx.createGain(),fl=ctx.createBiquadFilter(),g=ctx.createGain();o.type="square";o.frequency.value=f;
    lfo.frequency.value=5.2;lg.gain.setValueAtTime(0,t);lg.gain.linearRampToValueAtTime(f*.012,t+.35);lfo.connect(lg);lg.connect(o.frequency);
    fl.type="lowpass";fl.frequency.value=1500;g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+.08);g.gain.setValueAtTime(v,t+d*.75);g.gain.linearRampToValueAtTime(.0001,t+d+.25);
    o.connect(fl);fl.connect(g);g.connect(dry);g.connect(dl);send(g,.9);o.start(t);lfo.start(t);o.stop(t+d+.3);lfo.stop(t+d+.3)}
  let NB=buildTune.nb;if(!NB||NB.sampleRate!==ctx.sampleRate){NB=buildTune.nb=ctx.createBuffer(1,ctx.sampleRate*.5,ctx.sampleRate);const c=NB.getChannelData(0);for(let i=0;i<c.length;i++)c[i]=Math.random()*2-1}
  function kick(t,v){const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.setValueAtTime(110,t);o.frequency.exponentialRampToValueAtTime(42,t+.18);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.35);o.connect(g);g.connect(dry);o.start(t);o.stop(t+.4)}
  function snare(t,v){const s=ctx.createBufferSource(),f=ctx.createBiquadFilter(),g=ctx.createGain();s.buffer=NB;f.type="bandpass";f.frequency.value=1600;f.Q.value=.7;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.32);s.connect(f);f.connect(g);g.connect(dry);send(g,1.2);s.start(t);s.stop(t+.35)}
  function hat(t,v){const s=ctx.createBufferSource(),f=ctx.createBiquadFilter(),g=ctx.createGain();s.buffer=NB;f.type="highpass";f.frequency.value=7000;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.07);s.connect(f);f.connect(g);g.connect(dry);s.start(t);s.stop(t+.08)}
  const ARP=[0,1,2,3,2,1,2,1];
  for(let bar=0;bar<BARS;bar++){const tb=t0+bar*BAR,[root,ch]=CH[bar%8];
    pad(N(ch[0]),tb,BAR,.035);pad(N(ch[2]),tb,BAR,.03);pad(N(ch[3]),tb,BAR,.025);
    bass(N(root),tb,BEAT*2.6,.32);bass(N(root),tb+BEAT*3,BEAT*.9,.2);
    for(let e=0;e<8;e++){const sw=e%2?BEAT*.06:0;pluck(N(ch[ARP[e]])*2,tb+e*BEAT/2+sw,e%2?.05:.08)}
    if(bar>=2){kick(tb,.55);kick(tb+BEAT*1.75,.35);kick(tb+BEAT*2.5,.4);snare(tb+BEAT,.22);snare(tb+BEAT*3,.22);for(let h=0;h<8;h++)hat(tb+h*BEAT/2+(h%2?BEAT*.06:0),h%2?.03:.05)}}
  for(const[bar,beat,n,d]of MEL)lead(N(n),t0+bar*BAR+beat*BEAT,d*BEAT,.05);
  return BARS*BAR}
let mus=null;
// Extra original tracks for Game mode. Each build*(ctx,out,t0) schedules one loop and returns its length (s).
function tkKit(ctx,out){const K={};
  K.N=n=>{const m=n.match(/^([A-G])([b#]?)(\d)$/);const st={C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1]]+(m[2]==="#"?1:m[2]==="b"?-1:0)+12*(+m[3]+1);return 440*Math.pow(2,(st-69)/12)};
  let ir=tkKit.ir;if(!ir||ir.sampleRate!==ctx.sampleRate){ir=tkKit.ir=ctx.createBuffer(2,ctx.sampleRate*4,ctx.sampleRate);for(let c=0;c<2;c++){const d=ir.getChannelData(c);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/d.length,2.4)}}
  let nb=tkKit.nb;if(!nb||nb.sampleRate!==ctx.sampleRate){nb=tkKit.nb=ctx.createBuffer(1,ctx.sampleRate*2,ctx.sampleRate);const c=nb.getChannelData(0);for(let i=0;i<c.length;i++)c[i]=Math.random()*2-1}
  const rev=ctx.createConvolver();rev.buffer=ir;const rg=ctx.createGain();rg.gain.value=.6;rev.connect(rg);rg.connect(out);
  K.dry=ctx.createGain();K.dry.gain.value=.8;K.dry.connect(out);
  K.send=(n,a)=>{const g=ctx.createGain();g.gain.value=a;n.connect(g);g.connect(rev)};
  K.echo=(time,fbv)=>{const dl=ctx.createDelay(3);dl.delayTime.value=time;const fb=ctx.createGain();fb.gain.value=fbv;const lp=ctx.createBiquadFilter();lp.type="lowpass";lp.frequency.value=2000;dl.connect(lp);lp.connect(fb);fb.connect(dl);const o=ctx.createGain();o.gain.value=.45;lp.connect(o);o.connect(K.dry);K.send(o,.5);return dl};
  K.env=(g,t,a,v,hold,rel)=>{g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.setValueAtTime(v,t+a+hold);g.gain.linearRampToValueAtTime(.0001,t+a+hold+rel)};
  K.osc=(type,f,t,d,v,opt={})=>{const o=ctx.createOscillator(),g=ctx.createGain();o.type=type;o.frequency.value=f;if(opt.det)o.detune.value=opt.det;let n=o;
    if(opt.lp){const fl=ctx.createBiquadFilter();fl.type="lowpass";fl.frequency.value=opt.lp;if(opt.q)fl.Q.value=opt.q;o.connect(fl);n=fl}
    if(opt.vib){const l=ctx.createOscillator(),lg=ctx.createGain();l.frequency.value=opt.vib;lg.gain.value=f*.01;l.connect(lg);lg.connect(o.frequency);l.start(t);l.stop(t+d+.5)}
    n.connect(g);K.env(g,t,opt.a||.01,v,opt.hold!=null?opt.hold:0,opt.r!=null?opt.r:d);g.connect(K.dry);if(opt.rev)K.send(g,opt.rev);if(opt.to)g.connect(opt.to);o.start(t);o.stop(t+(opt.a||.01)+(opt.hold||0)+(opt.r!=null?opt.r:d)+.05);return g};
  K.noise=(t,d,v,type,f,rev,q)=>{const s=ctx.createBufferSource(),fl=ctx.createBiquadFilter(),g=ctx.createGain();s.buffer=nb;fl.type=type;fl.frequency.value=f;if(q)fl.Q.value=q;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(fl);fl.connect(g);g.connect(K.dry);if(rev)K.send(g,rev);s.start(t,Math.random());s.stop(t+d+.02)};
  K.kick=(t,v)=>{const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.setValueAtTime(100,t);o.frequency.exponentialRampToValueAtTime(40,t+.2);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.38);o.connect(g);g.connect(K.dry);o.start(t);o.stop(t+.4)};
  K.bell=(f,t,v)=>{[1,2.76,5.4].forEach((m,i)=>K.osc("sine",f*m,t,3.5/(i+1),v/(i+1.5),{rev:1.2}))};
  return K}

// 1) "Ash" — dark ambient: low drone, slow swells, distant bells, wind. No drums. ~64 s.
function buildAsh(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,L=64;
  [["D1",0],["A1",0],["D2",6]].forEach(([n,d])=>K.osc("sawtooth",N(n),t0,L-6,.05,{a:6,hold:L-14,r:6,lp:260,det:d,rev:.6}));
  const sw=[["F3",0],["E3",16],["G3",32],["C#3",48]];sw.forEach(([n,at])=>{K.osc("triangle",N(n),t0+at,14,.05,{a:6,hold:3,r:7,rev:1});K.osc("sine",N(n)*1.5,t0+at+2,12,.025,{a:5,hold:2,r:6,rev:1.2})});
  [[3,"A5"],[11,"F5"],[19,"D6"],[27,"C#6"],[35,"A5"],[43,"Bb5"],[51,"E5"],[58,"D5"]].forEach(([at,n])=>K.bell(N(n),t0+at,.06));
  for(let i=0;i<8;i++)K.noise(t0+i*8,7.5,.035,"bandpass",500+Math.random()*900,1.2,.6);
  return L}

// 2) "Letter" — slow melancholic electric-piano ballad, A minor, 60 bpm, soft brushes in the second half. ~64 s.
function buildLetter(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,B=1,BAR=4,ec=K.echo(.75,.3);
  const CH=[["A2",["A3","C4","E4","G4"]],["F2",["F3","A3","C4","E4"]],["C3",["G3","C4","E4","B4"]],["E2",["G#3","B3","D4","E4"]],
            ["D2",["F3","A3","C4","E4"]],["A2",["A3","C4","E4","G4"]],["Bb2",["F3","Bb3","D4","A4"]],["E2",["G#3","B3","D4","F4"]]];
  const ep=(f,t,v)=>{K.osc("sine",f,t,2.6,v,{rev:.5,to:ec});K.osc("sine",f*2,t,.8,v*.25,{rev:.3});K.osc("triangle",f*4,t,.15,v*.08)};
  const MEL=[[0,0,"E5",2],[0,2,"D5",1],[0,3,"C5",1],[1,0,"A4",3],[2,0,"G4",1],[2,1,"C5",1],[2,2,"E5",2],[3,0,"D5",3],[3,3,"B4",1],
             [4,0,"C5",2],[4,2,"A4",2],[5,0,"E5",2],[5,2,"G5",1],[5,3,"E5",1],[6,0,"F5",2],[6,2,"D5",2],[7,0,"E5",4]];
  for(let r=0;r<2;r++)for(let bar=0;bar<8;bar++){const tb=t0+(r*8+bar)*BAR*B,[root,ch]=CH[bar];
    K.osc("sine",N(root),tb,BAR*.95,.22,{a:.05,hold:BAR*.5,r:BAR*.45});
    [0,1.5,2,3].forEach((bt,i)=>ep(N(ch[i])*(i>2?1:1),tb+bt,.06));ep(N(ch[3]),tb+2.5,.035);
    if(r===1){K.kick(tb,.35);K.kick(tb+2.5,.25);K.noise(tb+1,.45,.08,"bandpass",2200,1,.8);K.noise(tb+3,.45,.08,"bandpass",2200,1,.8);for(let h=0;h<8;h++)K.noise(tb+h*.5,.09,h%2?.012:.02,"highpass",6500)}}
  for(let r=0;r<2;r++)for(const[bar,bt,n,d]of MEL)K.osc("triangle",N(n),t0+(r*8+bar)*BAR+bt,d,r?.045:.035,{a:.05,hold:d*.6,r:d*.6,vib:4.8,rev:.9,to:ec});
  return 16*BAR}

// 3) "Rust" — darker trip-hop, E minor, 80 bpm: gritty bass, tremolo-picked mandolin-like line, heavy reverbed snare. ~48 s.
function buildRust(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,BEAT=60/80,BAR=BEAT*4,ec=K.echo(BEAT*1.5,.35);
  const ws=ctx.createWaveShaper();{const c=new Float32Array(1024);for(let i=0;i<1024;i++){const x=i/512-1;c[i]=Math.tanh(3*x)}ws.curve=c}const bg=ctx.createGain();bg.gain.value=.5;ws.connect(bg);bg.connect(K.dry);
  const CH=[["E1",["E3","G3","B3"]],["C2",["C3","E3","G3"]],["A1",["A2","C3","E3"]],["B1",["B2","D#3","F#3"]]];
  const TREM=[[0,"B4",2],[0,2,"G4",2],[1,0,"E4",2],[1,2,"G4",2],[2,0,"A4",3],[2,3,"C5",1],[3,0,"B4",4],
              [4,0,"E5",2],[4,2,"D5",1],[4,3,"B4",1],[5,0,"C5",4],[6,0,"A4",2],[6,2,"B4",1],[6,3,"G4",1],[7,0,"F#4",4]];
  for(let bar=0;bar<16;bar++){const tb=t0+bar*BAR,[root,ch]=CH[bar%4];
    const o=ctx.createOscillator(),g=ctx.createGain();o.type="sawtooth";o.frequency.value=N(root)*2;const lp=ctx.createBiquadFilter();lp.type="lowpass";lp.frequency.value=380;o.connect(lp);lp.connect(g);g.connect(ws);K.env(g,tb,.02,.5,BAR*.55,BAR*.3);o.start(tb);o.stop(tb+BAR);
    ch.forEach((n,i)=>K.osc("sawtooth",N(n),tb,BAR,.018,{a:BAR*.4,hold:0,r:BAR*.6,lp:700,det:i*4-4,rev:.8}));
    if(bar>=4){K.kick(tb,.6);K.kick(tb+BEAT*2.5,.45);K.noise(tb+BEAT,.6,.2,"bandpass",1400,1.6,.6);K.noise(tb+BEAT*3,.6,.2,"bandpass",1400,1.6,.6);for(let h=0;h<8;h++)K.noise(tb+h*BEAT/2,.06,h%2?.015:.03,"highpass",7000)}}
  const trem=(f,t,d,v)=>{for(let x=0;x<d;x+=.09)K.osc("triangle",f,t+x,.12,v*(.75+.25*Math.random()),{lp:2600,rev:.6,to:ec})};
  for(const it of TREM){let bar,bt,n,d;if(it.length===3){bar=it[0];bt=0;n=it[1];d=it[2]}else[bar,bt,n,d]=it;
    for(const rep of[0,8])if(bar+rep>=4)trem(N(n),t0+(bar+rep)*BAR+bt*BEAT,d*BEAT*.95,.04)}
  return 16*BAR}
// More original Game-mode tracks (use tkKit from tracks.js).
// 5) "Static" — industrial dark ambient: low pulse, metallic hits, noise sweeps. ~48 s.
function buildStatic(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,L=48,ec=K.echo(.66,.45);
  K.osc("sawtooth",N("C1"),t0,L-4,.06,{a:4,hold:L-12,r:6,lp:180,rev:.5});K.osc("sine",N("C2")*1.01,t0,L-4,.05,{a:4,hold:L-12,r:6});
  for(let i=0;i<L/1.5;i++){const t=t0+i*1.5;K.osc("sine",N("C2"),t,.5,.12,{a:.02,r:.5})}
  const hit=(t,f,v)=>{[1,1.47,2.09,2.76,3.9].forEach((m,j)=>K.osc("triangle",f*m,t,1.4/(j+1),v/(j+1),{rev:1.3,to:ec}));K.noise(t,.15,v*2,"highpass",3000,1)};
  [[2,"G3"],[7.5,"C#4"],[13,"G3"],[17,"F#3"],[24,"G3"],[29.5,"D4"],[35,"G3"],[41,"C#4"]].forEach(([at,n])=>hit(t0+at,N(n),.05));
  for(let i=0;i<6;i++){const t=t0+i*8+1,s=ctx.createBufferSource(),fl=ctx.createBiquadFilter(),g=ctx.createGain();s.buffer=tkKit.nb;s.loop=true;fl.type="bandpass";fl.Q.value=4;
    fl.frequency.setValueAtTime(300,t);fl.frequency.exponentialRampToValueAtTime(2400,t+3.5);fl.frequency.exponentialRampToValueAtTime(300,t+7);K.env(g,t,3,.05,.5,3.5);s.connect(fl);fl.connect(g);g.connect(K.dry);K.send(g,1);s.start(t);s.stop(t+7.2)}
  return L}
// 6) "Lake" — gentle guitar waltz (3/4), E minor, 84 bpm, string pad and a soft whistle-like melody. ~51 s.
function buildLake(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,BEAT=60/84,BAR=BEAT*3,ec=K.echo(BEAT,.28);
  const CH=[["E2",["E3","B3","G4"]],["C3",["C3","G3","E4"]],["G2",["G3","D4","B4"]],["D3",["D3","A3","F#4"]],["A2",["A3","E4","C5"]],["E2",["E3","B3","G4"]],["C3",["C3","G3","E4"]],["B2",["B2","F#3","D#4"]]];
  const pl=(f,t,v)=>{K.osc("triangle",f,t,1.8,v,{a:.004,r:1.8,lp:2800,rev:.4,to:ec});K.osc("sawtooth",f,t,.5,v*.15,{a:.003,r:.5,lp:1800})};
  const MEL=[[2,0,"B4",3],[3,0,"A4",2],[3,2,"F#4",1],[4,0,"E4",3],[5,0,"G4",2],[5,2,"B4",1],[6,0,"C5",2],[6,2,"B4",1],[7,0,"A4",3]];
  for(let r=0;r<2;r++)for(let bar=0;bar<8;bar++){const tb=t0+(r*8+bar)*BAR,[root,ch]=CH[bar];
    K.osc("sine",N(root),tb,BAR,.22,{a:.02,hold:BAR*.4,r:BAR*.6});
    [[0,0],[1,1],[1.5,2],[2,1],[2.5,2]].forEach(([b,i])=>pl(N(ch[i]),tb+b*BEAT,.07));
    ch.forEach(n=>K.osc("sawtooth",N(n),tb,BAR,.012,{a:BAR*.5,r:BAR*.5,lp:900,det:5,rev:.9}))}
  for(const[bar,b,n,d]of MEL)K.osc("sine",N(n)*2,t0+(8+bar)*BAR+b*BEAT,d*BEAT,.035,{a:.12,hold:d*BEAT*.5,r:d*BEAT*.5,vib:5.5,rev:1,to:ec});
  return 16*BAR}
// 7) "Promise" — slow piano with a cello-like line, F# minor, 58 bpm. ~66 s.
function buildPromise(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,BEAT=60/58,BAR=BEAT*4;
  const pno=(f,t,v)=>{K.osc("sine",f,t,3.2,v,{a:.004,r:3.2,rev:.6});K.osc("sine",f*2,t,1.2,v*.3,{a:.004,r:1.2});K.osc("triangle",f*3,t,.25,v*.1,{a:.003,r:.25})};
  const CH=[["F#2",["F#3","A3","C#4","E4"]],["D2",["D3","F#3","A3","C#4"]],["A1",["A2","C#3","E3","G#3"]],["E2",["E3","G#3","B3","D4"]],["B1",["B2","D3","F#3","A3"]],["F#2",["F#3","A3","C#4","E4"]],["D2",["D3","F#3","A3","E4"]],["C#2",["C#3","E#3","G#3","B3"]]];
  const MEL=[[0,0,"C#5",2],[0,2,"B4",1],[0,3,"A4",1],[1,0,"F#4",3],[1,3,"A4",1],[2,0,"E5",2],[2,2,"C#5",2],[3,0,"B4",4],[4,0,"D5",2],[4,2,"C#5",1],[4,3,"B4",1],[5,0,"A4",3],[5,3,"C#5",1],[6,0,"B4",2],[6,2,"A4",2],[7,0,"G#4",4]];
  for(let bar=0;bar<16;bar++){const tb=t0+bar*BAR,[root,ch]=CH[bar%8];pno(N(root),tb,.12);
    [0,1,2,3,2,1,2,3].forEach((i,e)=>pno(N(ch[i]),tb+e*BEAT/2,.045));
    if(bar>=8)K.osc("sawtooth",N(root)*2,tb,BAR,.03,{a:1,hold:BAR*.4,r:BAR*.5,lp:700,vib:4.5,rev:.8})}
  for(const r of[0,8])for(const[bar,b,n,d]of MEL)pno(N(n),t0+(bar+r)*BAR+b*BEAT,r?.075:.06);
  return 16*BAR}
// 8) "Rain" — rainy trip-hop with Rhodes chords, vinyl crackle and rain, D minor 9, 74 bpm. ~52 s.
function buildRain(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,BEAT=60/74,BAR=BEAT*4,L=16*BAR,ec=K.echo(BEAT*.75,.3);
  {const s=ctx.createBufferSource(),fl=ctx.createBiquadFilter(),g=ctx.createGain();s.buffer=tkKit.nb;s.loop=true;fl.type="lowpass";fl.frequency.value=5000;K.env(g,t0,2,.045,L-4,2);s.connect(fl);fl.connect(g);g.connect(K.dry);s.start(t0);s.stop(t0+L)}
  for(let i=0;i<L*6;i++)K.noise(t0+Math.random()*L,.01,.03+Math.random()*.04,"highpass",2500);
  const rh=(f,t,d,v)=>{K.osc("sine",f,t,d,v,{a:.01,hold:d*.3,r:d*.7,rev:.5,to:ec});K.osc("sine",f*2.001,t,.6,v*.2,{a:.01,r:.6})};
  const CH=[["D2",["F3","A3","C4","E4"]],["Bb1",["D3","F3","A3","C4"]],["G1",["Bb2","D3","F3","A3"]],["A1",["G3","C#4","E4","Bb3"]]];
  for(let bar=0;bar<16;bar++){const tb=t0+bar*BAR,[root,ch]=CH[bar%4];
    K.osc("sine",N(root),tb,BEAT*1.8,.3,{a:.02,hold:BEAT,r:BEAT*.8});K.osc("sine",N(root),tb+BEAT*2.5,BEAT,.22,{a:.02,r:BEAT});
    ch.forEach(n=>rh(N(n),tb,BAR*.9,.03));ch.slice(1).forEach(n=>rh(N(n),tb+BEAT*2.75,BEAT*.8,.02));
    if(bar>=2){K.kick(tb,.5);K.kick(tb+BEAT*1.5,.3);K.kick(tb+BEAT*2.25,.35);K.noise(tb+BEAT,.3,.16,"bandpass",1800,1.3,.7);K.noise(tb+BEAT*3,.3,.16,"bandpass",1800,1.3,.7);
      for(let h=0;h<8;h++)K.noise(tb+h*BEAT/2+(h%2?BEAT*.08:0),.05,h%2?.015:.025,"highpass",7000)}}
  return L}
// 9) "Radio" — music box in C# minor over radio static, slow 6/8. ~46 s.
function buildRadio(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,E8=60/150,BAR=E8*6,ec=K.echo(E8*3,.4);
  {const s=ctx.createBufferSource(),fl=ctx.createBiquadFilter(),g=ctx.createGain();s.buffer=tkKit.nb;s.loop=true;fl.type="bandpass";fl.frequency.value=1800;fl.Q.value=.6;K.env(g,t0,3,.025,16*BAR-6,3);s.connect(fl);fl.connect(g);g.connect(K.dry);s.start(t0);s.stop(t0+16*BAR)}
  const mb=(f,t,v)=>{K.osc("sine",f,t,1.6,v,{a:.003,r:1.6,rev:.7,to:ec});K.osc("sine",f*4.01,t,.35,v*.25,{a:.002,r:.35});K.osc("triangle",f*2,t,.6,v*.2,{a:.003,r:.6})};
  const M=["C#5","E5","G#5","E5","C#5","B4","A4","C#5","E5","C#5","A4","G#4","F#4","A4","C#5","A4","F#4","E4","G#4","B4","D#5","B4","G#4","B4"];
  const BS=["C#3","A2","F#2","G#2"];
  for(let bar=0;bar<16;bar++){const tb=t0+bar*BAR;K.osc("sine",N(BS[(bar>>1)%4]),tb,BAR,.12,{a:.05,hold:BAR*.4,r:BAR*.5,rev:.4});
    for(let e=0;e<6;e++){const n=M[((bar%8)*3+e)%M.length];if(e%2===0||bar>=8)mb(N(n),tb+e*E8+(Math.random()*.02),.06*(e===0?1.2:1))}}
  for(let i=0;i<5;i++){const t=t0+rnd2(4,16*BAR-4);K.osc("sine",N("A5")*(1+Math.random()*.05),t,1.2,.02,{a:.4,r:.8,vib:9,rev:1})}
  return 16*BAR}
function rnd2(a,b){return a+Math.random()*(b-a)}
// 10) "Hallway" — slow dark trip-hop, heartbeat kick, muted guitar chords, B minor 66 bpm. ~58 s.
function buildHallway(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,BEAT=60/66,BAR=BEAT*4,ec=K.echo(BEAT*.75,.35);
  const CH=[["B1",["B2","F#3","D4"]],["G1",["G2","D3","B3"]],["E2",["E3","B3","G4"]],["F#1",["F#2","C#3","A#3"]]];
  const gt=(f,t,v)=>{K.osc("sawtooth",f,t,.45,v,{a:.003,r:.45,lp:1400,rev:.5,to:ec});K.osc("triangle",f*2,t,.3,v*.4,{a:.003,r:.3,lp:2200})};
  for(let bar=0;bar<16;bar++){const tb=t0+bar*BAR,[root,ch]=CH[bar%4];K.osc("sine",N(root),tb,BAR*.9,.3,{a:.05,hold:BAR*.5,r:BAR*.4});
    [0,1.5,2.5].forEach(b=>ch.forEach((n,i)=>gt(N(n),tb+b*BEAT+i*.015,.022)));
    if(bar>=2){K.kick(tb,.6);K.kick(tb+BEAT*.35,.35);K.kick(tb+BEAT*2,.55);K.kick(tb+BEAT*2.35,.3);K.noise(tb+BEAT,.5,.12,"bandpass",1500,1.4,.7);K.noise(tb+BEAT*3,.5,.12,"bandpass",1500,1.4,.7)}
    if(bar>=8&&bar%2===0)K.osc("triangle",N(ch[2])*2,tb+BEAT*.5,BAR*1.6,.03,{a:.4,hold:BAR*.6,r:BAR*.8,vib:5,rev:1,to:ec})}
  return 16*BAR}
// 11) "Snowfall" — calm ambient pads with sparkles, D major 7 / B minor 9, no drums. ~64 s.
function buildSnowfall(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,L=64,ec=K.echo(.9,.45);
  const P=[[0,["D3","F#3","A3","C#4"]],[16,["B2","D3","F#3","C#4"]],[32,["G2","B2","D3","F#3"]],[48,["A2","C#3","E3","G#3"]]];
  for(const[at,ch]of P)ch.forEach((n,i)=>K.osc("sine",N(n),t0+at,17,.06,{a:5,hold:6,r:6,rev:1.1,det:i*3}));
  for(const[at,ch]of P)K.osc("sine",N(ch[0])/2,t0+at,16,.12,{a:3,hold:8,r:5});
  for(let i=0;i<40;i++){const at=i*1.55+Math.random()*.6,ch=P[Math.min(3,Math.floor(at/16))][1],n=ch[Math.floor(Math.random()*4)];K.osc("sine",N(n)*4,t0+at,2.2,.018+Math.random()*.012,{a:.004,r:2.2,rev:1.2,to:ec})}
  return L}
// 12) "Otherworld" — industrial rhythm: metal clanks, sub drone, distorted pulse, 90 bpm. ~43 s.
function buildOtherworld(ctx,out,t0){const K=tkKit(ctx,out),N=K.N,BEAT=60/90,BAR=BEAT*4,L=16*BAR,ec=K.echo(BEAT*.5,.3);
  const ws=ctx.createWaveShaper();{const c=new Float32Array(1024);for(let i=0;i<1024;i++){const x=i/512-1;c[i]=Math.tanh(5*x)}ws.curve=c}const wg=ctx.createGain();wg.gain.value=.35;ws.connect(wg);wg.connect(K.dry);K.send(wg,.4);
  K.osc("sawtooth",N("C1"),t0,L-2,.07,{a:3,hold:L-8,r:3,lp:150});
  const clank=(t,f,v)=>{[1,1.83,2.71,3.9].forEach((m,j)=>K.osc("square",f*m,t,.5/(j+1),v/(j+1.5),{a:.002,r:.5/(j+1),lp:5000,rev:.9,to:ec}))};
  for(let bar=0;bar<16;bar++){const tb=t0+bar*BAR;
    for(let s=0;s<16;s++){const t=tb+s*BEAT/4;if([0,6,8,11].includes(s)){const o=ctx.createOscillator(),g=ctx.createGain();o.type="sawtooth";o.frequency.value=N(bar%8<4?"C2":"C#2");o.connect(g);g.connect(ws);K.env(g,t,.005,.5,.06,.12);o.start(t);o.stop(t+.25)}
      if(bar>=2&&(s===4||s===12))K.noise(t,.35,.22,"bandpass",900,1.4,2);if(bar>=4&&s%2===1)K.noise(t,.04,.03,"highpass",8000)}
    if(bar>=2){K.kick(tb,.7);K.kick(tb+BEAT*2,.6);if(bar%2)K.kick(tb+BEAT*2.75,.4)}
    if(bar%2===0)clank(tb+BEAT*1.5,N(bar%4?"G3":"F#3"),.05);if(bar>=8&&bar%4===3)clank(tb+BEAT*3.25,N("C#4"),.04)}
  return L}
const TRACKS=[{n:"Fog",f:buildTune,g:1.3},{n:"Letter",f:buildLetter,g:1.8},{n:"Lake",f:buildLake,g:2.05},{n:"Ash",f:buildAsh,g:4},{n:"Rain",f:buildRain,g:1.28},{n:"Promise",f:buildPromise,g:2.5},{n:"Rust",f:buildRust,g:1.05},{n:"Static",f:buildStatic,g:3.6},{n:"Snowfall",f:buildSnowfall,g:2.2},{n:"Hallway",f:buildHallway,g:1.08},{n:"Radio",f:buildRadio,g:2.4},{n:"Otherworld",f:buildOtherworld,g:.97}];
function musicOn(){ac();if(mus)return;const g=AC.createGain();g.gain.setValueAtTime(0,AC.currentTime);g.gain.linearRampToValueAtTime(1,AC.currentTime+2);g.connect(MG);
  const ti=((A.trk|0)%TRACKS.length+TRACKS.length)%TRACKS.length;A.trk=ti+1;asave();
  mus={g,next:AC.currentTime+.1,timer:0,ti,loops:0};
  const sch=()=>{if(!mus)return;while(mus.next<AC.currentTime+3){const T=TRACKS[mus.ti],tg=AC.createGain();tg.gain.value=T.g;tg.connect(mus.g);mus.next+=T.f(AC,tg,mus.next);
    if(++mus.loops>=2){mus.loops=0;mus.ti=(mus.ti+1)%TRACKS.length}}};sch();mus.timer=setInterval(sch,1000)}
function musicOff(){if(!mus)return;const m=mus;mus=null;clearInterval(m.timer);try{m.g.gain.cancelScheduledValues(AC.currentTime);m.g.gain.setTargetAtTime(0,AC.currentTime,.25)}catch(e){}setTimeout(()=>{try{m.g.disconnect()}catch(e){}},1500)}
function wantMusic(){if(!A.music||document.visibilityState!=="visible")return false;const g=document.getElementById("game");return !!(g&&g.classList.contains("on"))}
setInterval(()=>{if(wantMusic()){if(AC&&AC.state==="running")musicOn()}else musicOff()},400);
const fx={ok:()=>{note(SG,660,AC.currentTime,.1,"square",.5);note(SG,990,AC.currentTime+.08,.18,"square",.5)},
  bad:()=>{note(SG,180,AC.currentTime,.12,"sawtooth",.45);note(SG,120,AC.currentTime+.1,.25,"sawtooth",.45)},
  tick:()=>note(SG,880,AC.currentTime,.04,"square",.18),
  combo:()=>[660,880,1100,1320].forEach((f,i)=>note(SG,f,AC.currentTime+i*.06,.09,"square",.4)),
  win:()=>[523,659,784,1046,784,1046].forEach((f,i)=>note(SG,f,AC.currentTime+i*.11,.14,"triangle",.6))};
function sfx(k){if(!A.sfx)return;try{ac();fx[k]()}catch(e){}}
function rumble(ms,m){try{for(const gp of navigator.getGamepads?navigator.getGamepads():[]){const a=gp&&gp.vibrationActuator;if(a&&a.playEffect)a.playEffect("dual-rumble",{duration:ms,strongMagnitude:m,weakMagnitude:m})}}catch(e){}}
// ---------- streak, XP, pops ----------
let GS;const GK="sdle-game-v1";const gget=()=>{try{GS=JSON.parse(localStorage.getItem(GK)||"{}")}catch(e){GS={}}GS.xp=GS.xp||0};gget();
const lvl=xp=>Math.floor(Math.sqrt(xp/400))+1;let streak=0;
function hud(){let h=document.getElementById("archud");if(!h){h=document.createElement("div");h.id="archud";document.body.appendChild(h);
  h.addEventListener("click",e=>{if(e.target.closest("[data-mu]")){A.music=!A.music;asave();if(A.music)ac();hud()}})}
  gget();const L=lvl(GS.xp),lo=400*(L-1)*(L-1),hi=400*L*L;h.classList.toggle("on",A.sfx||A.music);
  h.innerHTML='<span>🔥 '+streak+'</span><span>⭐ Lv '+L+'</span><span class="xp"><i style="width:'+Math.round(100*(GS.xp-lo)/(hi-lo))+'%"></i></span><button data-mu title="Music">'+(A.music?'🎵':'🔇')+'</button>'}
function pop(t,c){if(!A.sfx)return;const o=document.getElementById("arcpop");if(o)o.remove();const d=document.createElement("div");d.id="arcpop";d.style.color=c;d.innerHTML=t;document.body.appendChild(d);setTimeout(()=>d.remove(),1000)}
const _choose=choose;choose=function(oi){const qi=S&&S.ids?S.ids[S.idx]:null,before=qi!=null?S.picks[qi]:undefined;_choose(oi);
  if(qi==null||S.mode!=="practice"||before!==undefined||S.picks[qi]===undefined){if(S&&S.mode==="exam")sfx("tick");return}
  const ok=okOf(qi,oi);gget();
  if(ok){streak++;GS.xp+=10+Math.min(streak,10)*2;
    if(streak>0&&streak%5===0){sfx("combo");rumble(200,.6);pop("🔥 "+streak+" in a row!","#f59e0b")}else{sfx("ok");rumble(60,.25);if(streak>=3)pop("+"+(10+Math.min(streak,10)*2)+" XP","#22c55e")}}
  else{if(streak>=5)pop("Streak lost 💔","#ef4444");streak=0;sfx("bad");rumble(240,.9);const m=document.querySelector("main");if(m){m.classList.remove("arc-flash-bad");void m.offsetWidth;m.classList.add("arc-flash-bad")}}
  const before_l=lvl(GS.xp-(ok?10+Math.min(streak,10)*2:0));try{localStorage.setItem(GK,JSON.stringify(Object.assign(JSON.parse(localStorage.getItem(GK)||"{}"),{xp:GS.xp})))}catch(e){}
  if(ok&&lvl(GS.xp)>before_l){setTimeout(()=>{pop("⭐ Level "+lvl(GS.xp)+"!","#a855f7");sfx("win")},500)}hud()};
const _move=move;move=function(d){_move(d);sfx("tick")};
const _finish=finish;finish=function(){_finish();sfx("win")};
setInterval(()=>{if(document.body.classList.contains("quizmode"))hud()},1500);
// ---------- controller ----------
let raf=0;const held={},rep={};const MAP={0:"A",1:"B",2:"X",3:"Y",4:"LB",5:"RB",8:"select",9:"start",12:"up",13:"down",14:"left",15:"right"};
const key=k=>document.dispatchEvent(new KeyboardEvent("keydown",{key:k,bubbles:true,cancelable:true}));
function focusables(){return [...document.querySelectorAll('#layer button,#layer [data-i],#layer input,#layer a[href]')].length?
  [...document.querySelectorAll('#layer button,#layer input,#layer a[href],#layer [tabindex]')]:
  [...document.querySelectorAll('#pick button,#app button,#app a[href],#app input,#app select,#app [tabindex]:not([tabindex="-1"])')]}
function visible(e){const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=="hidden"&&!e.closest("[hidden]")}
function spatial(dir){const els=focusables().filter(visible);if(!els.length)return;let cur=document.activeElement;
  if(!els.includes(cur)){const v=els.find(e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight})||els[0];v.focus({preventScroll:false});v.scrollIntoView({block:"nearest"});return}
  const c=cur.getBoundingClientRect(),cx=c.left+c.width/2,cy=c.top+c.height/2;let best=null,bd=1e9;
  for(const e of els){if(e===cur)continue;const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,dx=x-cx,dy=y-cy;
    const ok=dir==="down"?dy>4:dir==="up"?dy<-4:dir==="right"?dx>4:dx<-4;if(!ok)continue;
    const main=dir==="down"||dir==="up"?Math.abs(dy):Math.abs(dx),side=dir==="down"||dir==="up"?Math.abs(dx):Math.abs(dy);const d=main+side*2.2;if(d<bd){bd=d;best=e}}
  if(best){best.focus();best.scrollIntoView({block:"nearest",behavior:"smooth"});sfx("tick")}else if(dir==="down"||dir==="up")window.scrollBy({top:dir==="down"?240:-240,behavior:"smooth"})}
function inQuiz(){return typeof V!=="undefined"&&V.name==="quiz"&&!$("#app").hidden&&!$("#layer").innerHTML&&S&&S.ids}
function act(b){document.documentElement.classList.add("pad");
  if(b==="start"){if(window.openGame)openGame();return}
  if(inQuiz()){const qi=S.ids[S.idx],q=Q[qi],answered=S.picks[qi]!==undefined&&S.mode!=="exam";
    if(q.k==="card"){if(b==="A")key(" ");else if(b==="X")key("y");else if(b==="Y")key("n");else if(b==="right"||b==="RB")key("ArrowRight");else if(b==="left"||b==="LB")key("ArrowLeft");else if(b==="select"||b==="B")go("home");return}
    if(answered&&b==="A"){if(S.idx<S.ids.length-1)key("ArrowRight");else{const f=[...document.querySelectorAll("#app button")].find(x=>/Finish/.test(x.textContent));f&&f.click()}return}
    if(answered&&b==="Y"){key("s");return}
    const pos={A:0,B:1,X:2,Y:3}[b];if(pos!==undefined){key("abcd"[pos]);return}
    if(b==="right"||b==="RB")return key("ArrowRight");if(b==="left"||b==="LB")return key("ArrowLeft");
    if(b==="down"||b==="up")return window.scrollBy({top:b==="down"?260:-260,behavior:"smooth"});
    if(b==="select"){go("home");return}return}
  if(["up","down","left","right"].includes(b))return spatial(b);
  if(b==="A"){const e=document.activeElement;if(e&&e!==document.body&&focusables().includes(e)){e.click();sfx("tick")}else spatial("down");return}
  if(b==="B"||b==="select"){if($("#layer").innerHTML){key("Escape");const x=document.querySelector("#layer [id$=close],#layer .x");x&&x.click();return}
    if(!$("#app").hidden&&typeof V!=="undefined"&&V.name!=="home"){go("home");return}return}
  if(b==="LB"||b==="RB")window.scrollBy({top:b==="RB"?500:-500,behavior:"smooth"})}
function poll(){raf=requestAnimationFrame(poll);const g=document.getElementById("game");const gameOn=g&&g.classList.contains("on");
  const pads=navigator.getGamepads?navigator.getGamepads():[];const now=performance.now(),down={};
  for(const gp of pads){if(!gp)continue;gp.buttons.forEach((bt,i)=>{if(MAP[i]&&(bt.pressed||bt.value>.6))down[MAP[i]]=1});const ax=gp.axes||[];
    if(ax[1]<-.6)down.up=1;if(ax[1]>.6)down.down=1;if(ax[0]<-.6)down.left=1;if(ax[0]>.6)down.right=1;
    if(gp.mapping!=="standard"&&ax.length>9){const h=ax[9];if(h>-1.1&&h<1.1){if(h<-.8||h>.9)down.up=1;if(h>-.75&&h<-.1)down.right=1;if(h>-.2&&h<.45)down.down=1;if(h>.4&&h<1.05)down.left=1}}
    gp.buttons.forEach((bt,i)=>{if(bt.pressed&&!window.__arcLast)window.__arcLast={i,t:now}})}
  if(window.__arcLast){const L=window.__arcLast;window.__arcLast=null;const t=document.getElementById("arctest");if(t)t.textContent="Last button: #"+L.i+(MAP[L.i]?" ("+MAP[L.i]+")":" (not mapped)")}
  for(const k in down){if(!held[k]){held[k]=now;rep[k]=now+380;if(!gameOn)act(k)}else if(["up","down","left","right"].includes(k)&&now>rep[k]){rep[k]=now+150;if(!gameOn)act(k)}}
  for(const k in held)if(!down[k])delete held[k]}
function pads(){return [...(navigator.getGamepads?navigator.getGamepads():[])].filter(Boolean)}
window.addEventListener("gamepadconnected",e=>{if(!raf)poll();const t=document.createElement("div");t.id="gametoast";t.textContent="🎮 "+(e.gamepad.id||"Controller")+" connected";document.body.appendChild(t);setTimeout(()=>t.remove(),3000);const r=document.getElementById("arcrow");if(r)r.outerHTML=arcRow()});
window.addEventListener("gamepaddisconnected",()=>{const r=document.getElementById("arcrow");if(r)r.outerHTML=arcRow()});
if(pads().length)poll();
setInterval(()=>{try{if(!raf&&pads().length){poll();const r=document.getElementById("arcrow");if(r)r.outerHTML=arcRow()}}catch(e){}},700);
document.addEventListener("pointerdown",()=>document.documentElement.classList.remove("pad"),true);
// ---------- settings row ----------
window.arcRow=function(){const p=pads(),seg=(k,on)=>'<span class="seg" style="display:inline-flex;gap:0"><button class="btn sm'+(on?' pri':'')+'" data-arc="'+k+'1">On</button><button class="btn sm'+(!on?' pri':'')+'" data-arc="'+k+'0">Off</button></span>';
  return '<div class="set-row" id="arcrow"><div><b>Arcade mode</b><p>Atmospheric background music in Game mode, sound effects, streaks and XP. Controller: '+
  (p.length?'<span style="color:var(--ok,#3fb37f)">'+esc(p[0].id)+' detected</span> ('+(p[0].mapping==="standard"?"standard layout":"non-standard layout")+') · <b id="arctest">press a button to test</b> — A/B/X/Y answer, D-pad ◀ ▶ previous/next, A next after answering, Y bookmark, ☰ Game mode. Outside questions the D-pad moves and A selects.':'<span style="color:var(--bad)">not detected.</span> <i>('+(navigator.getGamepads?"browser controller support on":"this browser has controller support turned off")+')</i> Turn it on in Xbox (or iOS) mode and pair it with this device (Bluetooth, USB cable or its dongle), click once on this page, then press any button on the controller.')+
  '</p></div><div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end"><span>Music '+seg("m",A.music)+'</span><span>Effects '+seg("s",A.sfx)+'</span></div></div>'};
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-arc]");if(!b)return;const k=b.dataset.arc;
  if(k[0]==="m")A.music=k[1]==="1";else A.sfx=k[1]==="1";asave();if(A.music||A.sfx){ac();if(k==="s1")sfx("ok")}
  const r=document.getElementById("arcrow");if(r)r.outerHTML=arcRow();hud()});
}
"""
anchor = "showPicker();\ndbHandles();\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + js, 1)
open(p, "w", encoding="utf-8").write(s)
print("arcade added")
