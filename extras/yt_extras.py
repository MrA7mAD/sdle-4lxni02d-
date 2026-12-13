# Arcade: optional YouTube playlist as Game-mode music (streamed by YouTube's own embedded player; nothing is downloaded or stored).
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
if "/*YT-MUSIC*/" in s:
    print("yt already"); sys.exit()
js = r"""/*YT-MUSIC*/{
const YK="sdle-yt-v1";let Y;try{Y=JSON.parse(localStorage.getItem(YK)||"{}")}catch(e){Y={}}
const ysave=()=>{try{localStorage.setItem(YK,JSON.stringify(Y))}catch(e){}};
const PRESET={name:"Minecraft – Volume Alpha (C418, official)",url:"https://www.youtube.com/playlist?list=OLAK5uy_lNojWuj8PKhbqVFZBpSkUpCYcrJbYt8s4"};
function parse(u){u=(u||"").trim();if(!u)return null;let L=(u.match(/[?&]list=([\w-]+)/)||[])[1],V=(u.match(/(?:[?&]v=|youtu\.be\/|\/embed\/|\/shorts\/)([\w-]{11})/)||[])[1];
  if(!L&&!V&&/^[\w-]{11}$/.test(u))V=u;if(!L&&!V&&/^(PL|OLAK|RD|UU|FL)[\w-]+$/.test(u))L=u;return (L||V)?{L,V}:null}
let player=null,apiReq=false,state="idle",err="",failAt=0;
const arcA=()=>{try{return JSON.parse(localStorage.getItem("sdle-arcade-v1")||"{}")}catch(e){return {}}};
function want(){const g=document.getElementById("game");return !!(Y.on&&parse(Y.url)&&arcA().music&&g&&g.classList.contains("on")&&document.visibilityState==="visible")}
window.__ytActive=()=>!!(Y.on&&parse(Y.url))&&!(failAt&&Date.now()-failAt<60000);
function box(){let b=document.getElementById("ytbox");if(b)return b;b=document.createElement("div");b.id="ytbox";
  b.innerHTML='<div class="ythd"><span>♪ YouTube</span><span><button id="ytprev" title="Previous">⏮</button><button id="ytplay" title="Play/pause">⏯</button><button id="ytnext" title="Next">⏭</button><button id="ytmin" title="Hide video">▁</button></span></div><div id="ytframe"></div><div id="ytmsg"></div>';
  document.body.appendChild(b);
  b.addEventListener("click",e=>{const t=e.target.id;if(!player||!player.getPlayerState)return;
    if(t==="ytplay"){player.getPlayerState()===1?player.pauseVideo():player.playVideo()}
    else if(t==="ytnext")player.nextVideo();else if(t==="ytprev")player.previousVideo();
    else if(t==="ytmin"){Y.mini=!Y.mini;ysave();b.classList.toggle("mini",!!Y.mini)}});
  b.classList.toggle("mini",!!Y.mini);return b}
function msg(t){const m=document.getElementById("ytmsg");if(m)m.textContent=t||""}
function build(){const P=parse(Y.url);if(!P)return;box();
  if(!window.YT||!window.YT.Player){if(!apiReq&&!(failAt&&Date.now()-failAt<60000)){apiReq=true;const sc=document.createElement("script");sc.src="https://www.youtube.com/iframe_api";sc.onerror=()=>{apiReq=false;failAt=Date.now();sc.remove();msg("Can't reach YouTube (offline?). The built-in music will play instead.")};document.head.appendChild(sc);
      const prev=window.onYouTubeIframeAPIReady;window.onYouTubeIframeAPIReady=function(){try{prev&&prev()}catch(e){}build()}}return}
  if(player)return;document.getElementById("ytframe").innerHTML='<div id="ytp"></div>';
  const pv={autoplay:1,playsinline:1,loop:1,rel:0,modestbranding:1,controls:1,origin:location.origin};
  if(P.L){pv.listType="playlist";pv.list=P.L}else{pv.playlist=P.V}
  player=new YT.Player("ytp",{host:"https://www.youtube-nocookie.com",width:"100%",height:"100%",videoId:P.V||undefined,playerVars:pv,
    events:{onReady:e=>{state="ready";err="";msg("");try{if(Y.shuffle&&P.L)e.target.setShuffle(true);e.target.setLoop(true);e.target.setVolume(Y.vol||60)}catch(x){}if(want())e.target.playVideo()},
      onStateChange:e=>{if(e.data===1)msg("");if(e.data===0&&!P.L){try{e.target.seekTo(0);e.target.playVideo()}catch(x){}}},
      onError:e=>{err=String(e.data);msg(e.data===101||e.data===150?"YouTube doesn't allow this video to play outside youtube.com — skipping.":"YouTube error "+e.data+" — skipping.");try{e.target.nextVideo()}catch(x){}}}})}
function tick(){const b=document.getElementById("ytbox");
  if(want()){build();if(b)b.classList.add("on");
    if(player&&player.getPlayerState&&state==="ready"){const st=player.getPlayerState();if(st===2||st===5||st===-1){if(!tick.paused){try{player.playVideo()}catch(e){}}}}
    if(player&&player.getPlayerState&&player.getPlayerState()===-1&&state==="ready")msg("Tap ⏯ if the music doesn't start (your browser may block autoplay).")}
  else{tick.paused=false;if(b)b.classList.remove("on");if(player&&player.pauseVideo&&state==="ready"){try{if(player.getPlayerState()===1)player.pauseVideo()}catch(e){}}}}
setInterval(tick,500);
document.addEventListener("click",e=>{if(e.target.id==="ytplay"&&player&&player.getPlayerState)tick.paused=player.getPlayerState()===1},true);
const st=document.createElement("style");st.textContent=
 "#ytbox{position:fixed;left:12px;bottom:12px;width:240px;z-index:2147483000;background:rgba(10,12,16,.82);border:1px solid rgba(255,255,255,.12);border-radius:10px;overflow:hidden;display:none;color:#dfe6ee;font:12px system-ui;box-shadow:0 6px 24px rgba(0,0,0,.4)}"+
 "#ytbox.on{display:block}#ytbox .ythd{display:flex;justify-content:space-between;align-items:center;padding:4px 6px 4px 10px;opacity:.9}"+
 "#ytbox button{background:none;border:0;color:inherit;font-size:14px;padding:2px 5px;cursor:pointer}#ytframe{width:240px;height:135px}"+
 "#ytbox.mini #ytframe{height:1px;opacity:0;pointer-events:none}#ytmsg{padding:0 8px;font-size:11px;opacity:.8}#ytmsg:not(:empty){padding:4px 8px 6px}";
document.head.appendChild(st);
window.ytRow=function(){const P=parse(Y.url),seg=(k,on,a,b)=>'<span style="display:inline-flex"><button class="btn sm'+(on?' pri':'')+'" data-yt="'+k+'1">'+a+'</button><button class="btn sm'+(!on?' pri':'')+'" data-yt="'+k+'0">'+b+'</button></span>';
  return '<div class="set-row" id="ytrow"><div><b>Game mode music source</b><p>Built-in tracks work offline. YouTube streams a playlist you choose through YouTube\'s own player (needs internet; nothing is downloaded, and YouTube may show ads). The playlist loops. '+
  '<br><input id="ytin" type="url" placeholder="Paste a YouTube playlist or video link" value="'+esc(Y.url||"")+'" style="width:100%;max-width:440px;margin-top:6px;padding:6px 8px;border-radius:8px;border:1px solid var(--line,#ccc);background:transparent;color:inherit">'+
  '<br><span style="display:inline-flex;gap:6px;margin-top:6px;flex-wrap:wrap"><button class="btn sm" data-yt="save">Save link</button><button class="btn sm" data-yt="mc">Use '+esc(PRESET.name)+'</button>'+(Y.url?'<button class="btn sm" data-yt="clr">Remove</button>':'')+'</span>'+
  (Y.url?'<br><small>'+(P?(P.L?"Playlist":"Single video (repeats)")+" saved.":'<span style="color:var(--bad)">That doesn\'t look like a YouTube link.</span>')+'</small>':'')+
  '</p></div><div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end"><span>Source '+seg("src",!!Y.on,"YouTube","Built-in")+'</span><span>Shuffle '+seg("sh",!!Y.shuffle,"On","Off")+'</span></div></div>'};
function reset(){if(player){try{player.destroy()}catch(e){}player=null;state="idle"}}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-yt]");if(!b)return;const k=b.dataset.yt;
  if(k==="save"){const v=(document.getElementById("ytin")||{}).value||"";Y.url=v.trim();if(parse(Y.url))Y.on=true;reset()}
  else if(k==="mc"){Y.url=PRESET.url;Y.on=true;reset()}
  else if(k==="clr"){Y.url="";Y.on=false;reset()}
  else if(k.startsWith("src"))Y.on=k==="src1"&&!!parse(Y.url);
  else if(k.startsWith("sh")){Y.shuffle=k==="sh1";reset()}
  ysave();const r=document.getElementById("ytrow");if(r)r.outerHTML=ytRow()});
}
"""
anchor = "showPicker();\ndbHandles();\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + js, 1)
# built-in music yields to YouTube; settings row shows the YouTube row under the Arcade row
old = 'function wantMusic(){if(!A.music||document.visibilityState!=="visible")return false;'
assert old in s
s = s.replace(old, 'function wantMusic(){if(!A.music||document.visibilityState!=="visible")return false;if(window.__ytActive&&window.__ytActive()&&navigator.onLine)return false;', 1)
old2 = "'</p></div><div style=\"display:flex;flex-direction:column;gap:6px;align-items:flex-end\"><span>Music '+seg(\"m\",A.music)+'</span><span>Effects '+seg(\"s\",A.sfx)+'</span></div></div>'};"
assert old2 in s, "arcrow end"
s = s.replace(old2, old2[:-2] + "+(window.ytRow?((document.getElementById('ytrow')||{remove(){}}).remove(),ytRow()):'')};", 1)
open(p, "w", encoding="utf-8").write(s)
print("yt added")
