#!/usr/bin/env python3
"""Generate the complete FarmRoute v4.0 index.html with clean JavaScript."""

import os

# JavaScript as a separate string - we carefully construct it
JS = r"""
var VIDS=["northfield","greenhollow","riverdale","oakvale","pinecrest","mapleton","willowcreek","stoneridge","meadowview","harborpoint"];
var VX=[15,35,60,80,90,10,50,75,30,85];
var VY=[10,8,15,10,25,50,45,60,70,80];
var nodePos={depot:{l:50,t:50},store:{l:50,t:72}};
for(var i=0;i<VIDS.length;i++){nodePos[VIDS[i]]={l:VX[i],t:VY[i]}}
var CPMETA={tomato:{n:"Tomato",e:"\ud83c\udf45",c:"#e74c3c"},strawberry:{n:"Strawberry",e:"\ud83c\udf53",c:"#e91e63"},lettuce:{n:"Lettuce",e:"\ud83c\udf9c\ufe0f",c:"#4caf50"},wheat:{n:"Wheat",e:"\ud83c\udf3e",c:"#f39c12"},corn:{n:"Corn",e:"\ud83c\udf3d",c:"#27ae60"},potato:{n:"Potato",e:"\ud83c\udf54",c:"#8d6e63"},apple:{n:"Apple",e:"\ud83c\udf4e",c:"#c0392b"},carrot:{n:"Carrot",e:"\ud83c\udf55",c:"#e67e22"}};
var WCLS={sunny:"ws",cloudy:"wc",rainy:"wr",stormy:"wt",hot:"wh",windy:"ww",foggy:"wf"};
var feed,st,stt,ad,rb,rb10,autoTimer=null;

window.addEventListener("DOMContentLoaded",function(){
  feed=document.getElementById("f");st=document.getElementById("st");stt=document.getElementById("stt");
  ad=document.getElementById("ad");rb=document.getElementById("rb");rb10=document.getElementById("rb10");
});

function wait(ms){return new Promise(function(r){setTimeout(r,ms)})}
function fee(t,l,msg,data){
  var el=document.createElement("div");el.className="fe "+t;
  var h='<div class="el">'+l+'</div><div class="em">'+msg+'</div>';
  if(data)h+='<div class="ed">'+JSON.stringify(data,null,2)+'</div>';
  el.innerHTML=h;feed.appendChild(el);feed.scrollTop=feed.scrollHeight;return el;
}
function typing(){
  var el=document.createElement("div");el.className="fe tool";
  el.innerHTML='<div class="el">PROCESSING</div><div class="em"><div class="typing"><span></span><span></span><span></span></div></div>';
  feed.appendChild(el);feed.scrollTop=feed.scrollHeight;return el;
}
function setStatus(s){st.className="status"+(s?" "+s:"");stt.textContent=s?s.toUpperCase():"IDLE"}
function moveAgent(k){var p=nodePos[k];if(!p)return;ad.style.left=p.l+"%";ad.style.top=p.t+"%";document.getElementById("ms").textContent=k.substring(0,8).toUpperCase()}
function drawRoute(from,to,id,disrupt){
  var svg=document.getElementById("rs");var f=nodePos[from],t=nodePos[to];
  if(!f||!t)return;
  var ln=document.createElementNS("http://www.w3.org/2000/svg","line");
  ln.setAttribute("x1",f.l);ln.setAttribute("y1",f.t);ln.setAttribute("x2",t.l);ln.setAttribute("y2",t.t);
  ln.setAttribute("class","rl"+(disrupt?" drl":""));if(id)ln.setAttribute("id","rl_"+id);
  svg.appendChild(ln);requestAnimationFrame(function(){ln.classList.add("vis")});
}
function setProgress(p){document.getElementById("sb").style.width=p+"%";document.getElementById("sl").textContent=p+"%"}
function updateCrop(ck,hours,urgency){
  var row=document.getElementById("cr_"+ck);if(!row)return;row.classList.add("on");
  var h=document.getElementById("ch_"+ck),u=document.getElementById("ub_"+ck);
  if(h)h.textContent=hours+"h left";
  if(u){u.textContent=urgency;u.className="ub "+urgency}
}
function updateWeather(vid,condition,emoji,temp){
  var row=document.getElementById("wr_"+vid);if(!row)return;
  var wc=WCLS[condition];if(!wc)wc="";var cls="wb "+wc;
  row.className="wr";var badge=row.querySelector(".wb");
  if(badge){badge.textContent=emoji+" "+temp+"C";badge.className=cls}
}
function showLearning(data){
  var ls=data.lessons||[];var el=document.getElementById("learn");
  if(ls.length===0){el.innerHTML='<div style="font-size:.55rem;color:var(--d)">No lessons yet</div>';return}
  var h="";for(var i=ls.length-1;i>=Math.max(0,ls.length-6);i--){h+='<div class="li">'+ls[i]+'</div>'}
  el.innerHTML=h;
  var lc=document.getElementById("lc");lc.textContent=ls.length+" lesson"+(ls.length!==1?"s":"");
  if(ls.length>5){lc.style.color="var(--r)"}else if(ls.length>2){lc.style.color="var(--a)"}else{lc.style.color="var(--g)"}
  var bias=data.bias||{};var maxB=1;
  for(var k in bias){if(Math.abs(bias[k])>maxB)maxB=Math.abs(bias[k])}
  var bel=document.getElementById("bias");bel.innerHTML="";
  for(var k in bias){var m=CPMETA[k]||{n:k,c:"var(--d)"};
    bel.innerHTML+='<div class="bb"><span class="bl">'+m.n+'</span><div class="bt"><div class="bf" style="width:'+(Math.abs(bias[k])/maxB*100)+'%;background:'+m.c+'"></div></div></div>'
  }
  var vr=data.village_risk||{};
  if(Object.keys(vr).length>0){
    bel.innerHTML+='<div style="margin-top:4px;font-size:.5rem;color:var(--d)"><b>Village Risk:</b> ';
    for(var v in vr){bel.innerHTML+=v+": "+vr[v].toFixed(1)+" "}bel.innerHTML+="</div>"
  }
  var hist=data.history||[];var bars=document.getElementById("hb");var maxR=10;
  for(var i=0;i<hist.length;i++){if((hist[i].reward||0)>maxR)maxR=hist[i].reward}
  var bh="";for(var i=0;i<hist.length;i++){var hv=hist[i].reward||0;bh+='<div class="hbar" style="height:'+(hv/maxR*100)+'%;opacity:'+(.3+(i/hist.length)*.7)+'" title="Run '+(i+1)+": "+hv+'pts"></div>'}
  bars.innerHTML=bh;
}
function animateScore(target){
  var fill=document.getElementById("sb"),lbl=document.getElementById("sl");
  var cur=parseFloat(fill.style.width)||0,steps=25,s=0;
  requestAnimationFrame(function step(){s++;var t=s/steps,e=1-Math.pow(1-t,3);
    var v=cur+(target-cur)*e;fill.style.width=v+"%";lbl.textContent=Math.round(v)+"%";if(s<steps)requestAnimationFrame(step)
  });
}
function resetUI(){
  feed.innerHTML="";document.getElementById("rs").innerHTML="";ad.style.display="none";setProgress(0);
  for(var i=0;i<10;i++){var n=document.getElementById("n"+i);if(n)n.className="mn v"}
  document.getElementById("crops").innerHTML="";
  document.getElementById("trips").innerHTML='<div style="font-size:.6rem;color:var(--d);font-family:var(--fm)">Run to see plan</div>';
  document.getElementById("weather").innerHTML="";
  document.getElementById("learn").innerHTML='<div style="font-size:.55rem;color:var(--d)">Run to see learning</div>';
  document.getElementById("bias").innerHTML="";document.getElementById("hb").innerHTML="";
  document.getElementById("sR").textContent="\u2014";document.getElementById("sR").className="sv g";
  document.getElementById("sN").textContent="\u2014";document.getElementById("sM").textContent="\u2014";
  document.getElementById("sD").textContent="\u2014";document.getElementById("sD").className="sv";
}
function runOne(){
  var t=typing();return fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},body:"{}"})
    .then(function(r){if(t)t.remove();if(!r.ok)throw new Error("HTTP "+r.status);return r.json()})
    .catch(function(e){if(t)t.remove();fee("result","ERROR",e.message,null);return null})
}
function playSound(f,d){
  try{var c=new(window.AudioContext||window.webkitAudioContext)(),o=c.createOscillator(),g=c.createGain();
    o.connect(g);g.connect(c.destination);o.frequency.value=f;o.type="sine";g.gain.setValueAtTime(.12,c.currentTime);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+d);o.start(c.currentTime);o.stop(c.currentTime+d)
  }catch(e){}
}

async function runSim(){
  if(autoTimer)return;autoTimer=true;rb.disabled=true;rb10.disabled=true;
  setStatus("running");resetUI();ad.style.display="block";moveAgent("depot");
  fee("reasoning","AGENT INIT","FarmRoute v4.0 | Multi-constraint delivery optimizer with self-learning",null);
  var data=await runOne();if(!data){setStatus("");autoTimer=false;rb.disabled=false;rb10.disabled=false;return}
  var steps=data.steps,total=steps.length,n=0;
  for(var s=0;s<total;s++){n++;setProgress(Math.round(n/total*80));
    var stp=steps[s],t=typing();await wait(500);t.remove();
    if(stp.type==="init"){fee("reasoning","AGENT READY",stp.message,"crops: "+stp.result.crops.length+" | villages: "+stp.result.villages+" | past runs: "+stp.result.total_runs+" | lessons: "+stp.result.lessons)}
    else if(stp.type==="memory"){var r=stp.result;fee("reasoning","MEMORY RECALL",stp.message,"sessions: "+r.past_runs+" | bias: "+JSON.stringify(r.bias).substring(0,200)+" | lessons: "+r.lessons_count)}
    else if(stp.type==="tool"&&stp.tool==="check_spoilage"){var r=stp.result;updateCrop(r.crop,r.hours,r.urgency);var badge=r.urgency==="CRITICAL"?" [CRITICAL]":r.urgency==="HIGH"?" [HIGH]":"";fee("tool","TOOL: spoilage",stp.message+badge,"crop: "+r.crop+" | hours: "+r.hours+"h | urgency: "+r.urgency)}
    else if(stp.type==="tool"&&stp.tool==="check_weather"){var r=stp.result;var vname=stp.message.replace("Checking weather at ","").trim();var vid=vname.toLowerCase();updateWeather(vid,r.condition,r.emoji,r.temp_c);var vi=VIDS.indexOf(vid);if(vi>=0){var nn=document.getElementById("n"+vi);if(nn)nn.classList.add("active")}moveAgent(vid);fee("tool","TOOL: weather","Weather at "+vname,"condition: "+r.condition+" | temp: "+r.temp_c+"C")}
    else if(stp.type==="disrupt"){fee("disrupt","DISRUPTION","Warning: "+stp.message,stp.result);var dv="v1";if(stp.message.indexOf("Village 2")>=0)dv="v2";else if(stp.message.indexOf("Village 3")>=0)dv="v3";var vn=document.getElementById(dv.toUpperCase());if(vn)vn.classList.add("disrupt");moveAgent(VIDS[parseInt(dv.substring(1))]);playSound(300,200)}
    else if(stp.type==="reasoning"){var method=(data.plan&&data.plan.method)||"heuristic";var icon=method==="llm"?"LLM":"HEURISTIC";var cls=method==="llm"?"llm":"";fee("reasoning",cls+" PLANNER ("+method.toUpperCase()+")",stp.message,"method: "+method);if(data.trips){document.getElementById("trips").innerHTML="";for(var ti=0;ti<data.trips.length;ti++){var tr=data.trips[ti];var cs=tr.crops.join(", ");document.getElementById("trips").innerHTML+='<div class="tri">Trip '+(ti+1)+": "+cs+" | "+tr.distance_km+"km</div>";if(ti===0)drawRoute("depot","v"+(ti+1),"rt"+ti,false)}if(data.trips.length>0)drawRoute("v"+data.trips.length,"depot","rtb",false)}}
    else if(stp.type==="delivery_leg"){fee("tool","TRIP "+stp.result.trip_num,stp.message,"distance: "+stp.result.distance_km+"km | time: "+stp.result.time_hrs+"h");var route=stp.result.route||[];for(var ri=0;ri<route.length;ri++){moveAgent(route[ri]);playSound(500+ri*50,80);await wait(350)}}
    else if(stp.type==="score"){var r=stp.result;fee("final","DELIVERY REPORT","Reward: "+r.reward+"/100 | "+r.rating+" | "+r.crops_delivered+" crops in "+r.trips_count+" trips","method: "+r.method);document.getElementById("sR").textContent=r.reward+" pts";document.getElementById("sN").textContent=data.total_runs;document.getElementById("sM").textContent=r.method.toUpperCase();if(r.method==="llm"){document.getElementById("sM").className="sv p"}else{document.getElementById("sM").className="sv g"}document.getElementById("sD").textContent=r.disruptions;if(r.disruptions>0){document.getElementById("sD").className="sv a"}else{document.getElementById("sD").className="sv g"}animateScore(Math.min(100,Math.max(0,r.reward)))}
    else{fee("tool",stp.tool||stp.type,stp.message,stp.result)}
    await wait(250)
  }
  showLearning(data);setProgress(100);setStatus("done");document.getElementById("ms").textContent="COMPLETE";
  playSound(880,150);playSound(1100,200);autoTimer=false;rb.disabled=false;rb10.disabled=false;
}

async function runAuto(count){
  if(autoTimer)return;count=count||10;autoTimer=true;rb.disabled=true;rb10.disabled=true;
  setStatus("auto");fee("reasoning","AUTO RUN","Running "+count+" delivery cycles...",null);
  for(var i=0;i<count;i++){
    fee("reasoning","CYCLE #"+(i+1)+"/"+count,"Running...",null);
    var d=await runOne();if(d){
      var steps=d.steps;
      for(var s=0;s<steps.length;s++){var stp=steps[s];
        if(stp.type==="reasoning"){var method=(d.plan&&d.plan.method)||"heuristic";fee("reasoning","PLANNER ("+method.toUpperCase()+")",stp.message.substring(0,150),null)}
        else if(stp.type==="score"){var r=stp.result;fee("final","RESULT","Reward: "+r.reward+"/100 | "+r.rating);document.getElementById("sR").textContent=r.reward+" pts";document.getElementById("sN").textContent=d.total_runs;animateScore(r.reward)}
      }
      showLearning(d);await wait(300)
    }
  }
  playSound(880,150);playSound(1320,250);
  fee("final","AUTO COMPLETE","Ran "+count+" cycles.",null);
  setProgress(100);setStatus("done");autoTimer=false;rb.disabled=false;rb10.disabled=false;
}

async function clearMem(){
  if(!confirm("Reset all learning data?"))return;
  try{var r=await fetch("/api/memory");var m=await r.json();alert("Memory: "+m.total_runs+" runs, "+m.lessons.length+" lessons.")}catch(e){alert("Server error")}
}
"""

# HTML template with placeholder for JS
HTML_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FarmRoute Agent v4.0</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#080c12;--s1:#0d1220;--s2:#151c2c;--bd:#1e2a3a;--g:#34d399;--gd:#059669;--gg:rgba(52,211,153,.12);--a:#fbbf24;--r:#f87171;--b:#60a5fa;--p:#a78bfa;--w:#e2e8f0;--d:#4a5568;--fm:"Space Mono",monospace;--fs:"DM Sans",sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--w);font-family:var(--fs);min-height:100vh;overflow-x:hidden}
body::before{content:"";position:fixed;inset:0;background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,0,0,.04) 2px,rgba(0,0,0,.04) 4px);pointer-events:none;z-index:999}
header{border-bottom:1px solid var(--bd);padding:.8rem 1.5rem;display:flex;align-items:center;justify-content:space-between;background:var(--s1)}
.logo{font-family:var(--fm);font-size:1rem;color:var(--g);letter-spacing:.05em}
.logo span{color:var(--d)}
.status{font-family:var(--fm);font-size:.65rem;padding:3px 10px;border-radius:99px;border:1px solid var(--bd);color:var(--d);display:flex;align-items:center;gap:5px}
.status .dot{width:5px;height:5px;border-radius:50%;background:var(--d)}
.status.run .dot{background:var(--g);animation:pulse .8s infinite}
.status.run{color:var(--g);border-color:var(--gd)}
.status.auto .dot{background:var(--a);animation:pulse .5s infinite}
.status.auto{color:var(--a);border-color:var(--a)}
.status.done .dot{background:var(--g)}.status.done{color:var(--g);border-color:var(--gd)}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.main{display:grid;grid-template-columns:1fr 360px;gap:0;height:calc(100vh - 52px)}
.feed-panel{border-right:1px solid var(--bd);display:flex;flex-direction:column;overflow:hidden}
.ph{padding:.6rem 1.2rem;border-bottom:1px solid var(--bd);font-family:var(--fm);font-size:.65rem;color:var(--d);text-transform:uppercase;letter-spacing:.1em;display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
.btnrow{display:flex;gap:5px}
.btn{font-family:var(--fm);font-size:.65rem;padding:4px 12px;border-radius:4px;cursor:pointer;font-weight:700;transition:all .12s;letter-spacing:.04em;border:none}
.btn-p{background:var(--gd);color:#000}.btn-p:hover{background:var(--g)}
.btn-a{background:#9a3412;color:#fff}.btn-a:hover{background:#c2410c}
.btn-g{background:transparent;color:var(--d);border:1px solid var(--bd)}.btn-g:hover{border-color:var(--g);color:var(--g)}
.btn:disabled{opacity:.3;cursor:not-allowed;transform:none}
.feed{flex:1;overflow-y:auto;padding:.8rem 1.2rem;display:flex;flex-direction:column;gap:.4rem}
.feed::-webkit-scrollbar{width:4px}.feed::-webkit-scrollbar-track{background:transparent}.feed::-webkit-scrollbar-thumb{background:var(--bd);border-radius:2px}
.fe{opacity:0;transform:translateY(6px);animation:fi .25s forwards;border-left:2px solid var(--bd);padding:.4rem .6rem;font-size:.82rem}
@keyframes fi{to{opacity:1;transform:none}}
.fe.reasoning{border-left-color:var(--b)}.fe.llm{border-left-color:var(--p)}
.fe.result{border-left-color:var(--a)}.fe.final{border-left-color:var(--g);background:var(--gg);border-radius:0 4px 4px 0}
.fe.disrupt{border-left-color:var(--r);background:rgba(248,81,73,.06)}
.el{font-family:var(--fm);font-size:.6rem;text-transform:uppercase;letter-spacing:.08em;margin-bottom:3px}
.fe.llm .el{color:var(--p)}.fe.reasoning .el{color:var(--b)}.fe.result .el{color:var(--a)}.fe.final .el{color:var(--g)}.fe.disrupt .el{color:var(--r)}
.em{color:var(--w);line-height:1.5}
.ed{margin-top:4px;font-family:var(--fm);font-size:.68rem;color:var(--d);background:rgba(0,0,0,.35);padding:5px 7px;border-radius:3px;white-space:pre;overflow-x:auto}
.rp{display:flex;flex-direction:column;overflow-y:auto}
.rp::-webkit-scrollbar{width:4px}.rp::-webkit-scrollbar-track{background:transparent}.rp::-webkit-scrollbar-thumb{background:var(--bd)}
.map-sec{border-bottom:1px solid var(--bd);padding:.8rem}
.gm{position:relative;width:100%;aspect-ratio:1;background:var(--s1);border:1px solid var(--bd);border-radius:6px;overflow:hidden}
.gl{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.02) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.02) 1px,transparent 1px);background-size:10% 10%}
.mn{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:2px;transition:all .4s ease}
.nd{width:9px;height:9px;border-radius:50%;border:2px solid;transition:all .4s ease}
.nl{font-family:var(--fm);font-size:.5rem;white-space:nowrap;color:var(--d)}
.mn.depot .nd{background:var(--gd);border-color:var(--g)}
.mn.store .nd{background:rgba(167,139,250,.2);border-color:#a78bfa}
.mn.v .nd{background:transparent;border-color:var(--d)}
.mn.active .nd{border-color:var(--a);background:var(--a);box-shadow:0 0 8px var(--a)}
.mn.done .nd{border-color:var(--g);background:var(--g)}
.mn.disrupt .nd{border-color:var(--r);background:var(--r);box-shadow:0 0 10px var(--r)}
.ad{position:absolute;width:11px;height:11px;background:var(--g);border-radius:50%;box-shadow:0 0 10px var(--g);transform:translate(-50%,-50%);transition:left .8s ease-in-out,top .8s ease-in-out;z-index:10}
.rs{position:absolute;inset:0;width:100%;height:100%}
.rl{stroke:var(--gd);stroke-width:1;stroke-dasharray:4 3;fill:none;opacity:0;transition:opacity .5s}
.rl.vis{opacity:1}.rl.drl{stroke:var(--r)}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:.8rem;border-bottom:1px solid var(--bd)}
.sc{background:var(--s1);border:1px solid var(--bd);border-radius:5px;padding:6px 8px}
.sl{font-family:var(--fm);font-size:.55rem;color:var(--d);text-transform:uppercase;letter-spacing:.05em;margin-bottom:3px}
.sv{font-family:var(--fm);font-size:1rem;font-weight:700;color:var(--w);transition:color .3s}
.sv.g{color:var(--g)}.sv.a{color:var(--a)}.sv.r{color:var(--r)}.sv.p{color:var(--p)}
.crops{padding:.8rem;border-bottom:1px solid var(--bd);display:flex;flex-direction:column;gap:5px}
.cr{display:flex;align-items:center;gap:7px;padding:5px 7px;background:var(--s1);border:1px solid var(--bd);border-radius:5px;transition:all .3s;opacity:.35}
.cr.on{opacity:1;border-color:var(--gd)}.cr.done{opacity:1}
.ci{font-size:1rem}.cf{flex:1}
.cn{font-size:.75rem;font-weight:600;text-transform:capitalize}
.ch{font-family:var(--fm);font-size:.6rem;color:var(--d)}
.ub{font-family:var(--fm);font-size:.55rem;padding:1px 5px;border-radius:3px;border:1px solid;font-weight:700}
.ub.CRITICAL{border-color:var(--r);color:var(--r);background:rgba(248,113,113,.1)}
.ub.HIGH{border-color:var(--a);color:var(--a);background:rgba(251,191,36,.1)}
.ub.MEDIUM{border-color:var(--b);color:var(--b);background:rgba(96,165,250,.1)}
.ub.LOW{border-color:var(--gd);color:var(--g);background:rgba(52,211,153,.1)}
.trips{padding:.8rem;border-bottom:1px solid var(--bd);display:flex;flex-direction:column;gap:4px}
.tri{font-size:.7rem;color:var(--d);font-family:var(--fm);padding:3px 0}
.weather{padding:.8rem;border-bottom:1px solid var(--bd);display:flex;flex-direction:column;gap:4px}
.wr{display:flex;align-items:center;justify-content:space-between;font-size:.75rem;padding:3px 0}
.wv{color:var(--d);font-size:.65rem}
.wb{font-family:var(--fm);font-size:.55rem;padding:1px 6px;border-radius:3px}
.wb.ws{background:rgba(52,211,153,.15);color:var(--g)}
.wb.wc{background:rgba(96,165,250,.1);color:var(--b)}
.wb.wr{background:rgba(96,165,250,.15);color:var(--b)}
.wb.wt{background:rgba(248,113,113,.15);color:var(--r)}
.wb.wh{background:rgba(251,191,36,.15);color:var(--a)}
.wb.ww{background:rgba(167,139,250,.15);color:var(--p)}
.wb.wf{background:rgba(100,116,139,.15);color:var(--d)}
.learn{padding:.8rem;border-bottom:1px solid var(--bd)}
.li{font-family:var(--fm);font-size:.58rem;color:var(--d);padding:2px 0;border-bottom:1px solid rgba(255,255,255,.02);line-height:1.3}
.li:last-child{border-bottom:none}
.bb{display:flex;align-items:center;gap:5px;margin:2px 0}
.bl{font-family:var(--fm);font-size:.5rem;color:var(--d);width:50px;text-transform:capitalize}
.bt{flex:1;height:3px;background:var(--bd);border-radius:1px;overflow:hidden}
.bf{height:100%;border-radius:1px;transition:width .4s ease}
.hist{padding:.8rem;border-bottom:1px solid var(--bd)}
.hb{display:flex;align-items:flex-end;gap:2px;height:35px;margin-top:4px}
.hbar{flex:1;background:var(--gd);border-radius:1px 1px 0 0;min-height:2px;transition:height .3s;opacity:.5}
.hbar:hover{opacity:1}
.score{padding:.8rem;border-top:1px solid var(--bd)}
.sbt{height:5px;background:var(--bd);border-radius:2px;overflow:hidden;margin-top:3px}
.sbf{height:100%;background:var(--g);border-radius:2px;width:0%;transition:width .5s ease}
.welcome{display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;gap:.8rem;color:var(--d);font-family:var(--fm);font-size:.75rem}
.wi{font-size:2.5rem;filter:grayscale(1);opacity:.25}
@media(max-width:750px){.main{grid-template-columns:1fr}.feed-panel{border-right:none;border-bottom:1px solid var(--bd);max-height:42vh}}
</style>
</head>
<body>
<header>
  <div class="logo">FARM<span>/</span>ROUTE<span>_</span>AGENT <span style="font-size:.5rem;color:var(--d);margin-left:4px">v4.0</span></div>
  <div id="st" class="status"><div class="dot"></div><span id="stt">IDLE</span></div>
</header>
<div class="main">
  <div class="feed-panel">
    <div class="ph">
      <span>Agent Reasoning Feed</span>
      <div class="btnrow">
        <button class="btn btn-p" id="rb" onclick="runSim()">&#9654; RUN</button>
        <button class="btn btn-a" id="rb10" onclick="runAuto(10)">&#9654; RUN &times;10</button>
        <button class="btn btn-g" onclick="clearMem()">RESET</button>
      </div>
    </div>
    <div class="feed" id="f"><div class="welcome"><div class="wi">&#127807;</div><div>Press RUN to start</div></div></div>
  </div>
  <div class="rp">
    <div class="map-sec">
      <div class="ph" style="border-bottom:none;padding:0 0 6px 0;font-size:.6rem"><span>Network Map</span><span id="ms" style="color:var(--d)">&mdash;</span></div>
      <div class="gm"><div class="gl"></div><svg class="rs" id="rs" viewBox="0 0 100 100" preserveAspectRatio="none"></svg>
        <div class="mn depot" style="left:50%;top:50%"><div class="nd"></div><div class="nl">DEPOT</div></div>
        <div class="mn store" style="left:50%;top:72%"><div class="nd"></div><div class="nl">STORE</div></div>
        <div class="mn v" id="n0" style="left:15%;top:10%"><div class="nd"></div><div class="nl">NField</div></div>
        <div class="mn v" id="n1" style="left:35%;top:8%"><div class="nd"></div><div class="nl">GHollow</div></div>
        <div class="mn v" id="n2" style="left:60%;top:15%"><div class="nd"></div><div class="nl">River</div></div>
        <div class="mn v" id="n3" style="left:80%;top:10%"><div class="nd"></div><div class="nl">Oak</div></div>
        <div class="mn v" id="n4" style="left:90%;top:25%"><div class="nd"></div><div class="nl">PCrest</div></div>
        <div class="mn v" id="n5" style="left:10%;top:50%"><div class="nd"></div><div class="nl">Maple</div></div>
        <div class="mn v" id="n6" style="left:50%;top:45%"><div class="nd"></div><div class="nl">WCreek</div></div>
        <div class="mn v" id="n7" style="left:75%;top:60%"><div class="nd"></div><div class="nl">SRidge</div></div>
        <div class="mn v" id="n8" style="left:30%;top:70%"><div class="nd"></div><div class="nl">MView</div></div>
        <div class="mn v" id="n9" style="left:85%;top:80%"><div class="nd"></div><div class="nl">HPoint</div></div>
        <div class="ad" id="ad" style="left:50%;top:50%;display:none"></div>
      </div>
    </div>
    <div class="stats">
      <div class="sc"><div class="sl">Reward</div><div class="sv g" id="sR">&mdash;</div></div>
      <div class="sc"><div class="sl">Runs</div><div class="sv" id="sN">&mdash;</div></div>
      <div class="sc"><div class="sl">Method</div><div class="sv" id="sM">&mdash;</div></div>
      <div class="sc"><div class="sl">Issues</div><div class="sv" id="sD">&mdash;</div></div>
    </div>
    <div class="crops" id="crops"></div>
    <div class="ph" style="padding:.4rem .8rem;font-size:.6rem">Route Plan</div>
    <div class="trips" id="trips"><div class="tri">Run to see plan</div></div>
    <div class="ph" style="padding:.4rem .8rem;font-size:.6rem">Weather</div>
    <div class="weather" id="weather"></div>
    <div class="ph" style="padding:.4rem .8rem;font-size:.6rem;display:flex;justify-content:space-between"><span>Self-Learning</span><span id="lc" style="font-family:var(--fm);font-size:.5rem;color:var(--g)">0 lessons</span></div>
    <div class="learn" id="learn"><div style="font-size:.55rem;color:var(--d)">Run to see learning</div></div>
    <div class="ph" style="padding:.4rem .8rem;font-size:.6rem">Priority Bias</div>
    <div class="learn" id="bias"></div>
    <div class="ph" style="padding:.4rem .8rem;font-size:.6rem">Score History</div>
    <div class="hist"><div class="hb" id="hb"></div></div>
    <div class="score">
      <div class="ph" style="padding:0 0 4px 0;font-size:.6rem;border-bottom:none"><span>Completion</span><span id="sl" style="color:var(--d)">0%</span></div>
      <div class="sbt"><div class="sbf" id="sb"></div></div>
    </div>
  </div>
</div>
<script>
"""

HTML_TAIL = """
</script>
</body>
</html>
"""

output = HTML_HEAD + JS + HTML_TAIL

path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
with open(path, "w", encoding="utf-8") as f:
    f.write(output)

print(f"Written {len(output)} chars to {path}")

# Verify JS parses
import subprocess, sys
result = subprocess.run([sys.executable, "-c", f"""
import re
with open(r'{path}','r',encoding='utf-8') as f:
    h=f.read()
m=re.search(r'<script>(.*?)</script>',h,re.DOTALL)
if m:
    import js2py
    try:
        js2py.parse_js(m.group(1))
        print('JS PARSES OK')
    except Exception as e:
        print('JS ERROR:',e)
"""], capture_output=True, text=True)
print(result.stdout)
