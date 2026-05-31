
var VIDS=['northfield','greenhollow','riverdale','oakvale','pinecrest','mapleton','willowcreek','stoneridge','meadowview','harborpoint'];
var VX=[15,35,60,80,90,10,50,75,30,85],VY=[10,8,15,10,25,50,45,60,70,80];
var nodePos={depot:{l:50,t:50},store:{l:50,t:72}};
for(var i=0;i<VIDS.length;i++) nodePos[VIDS[i]]={l:VX[i],t:VY[i]};
var CPMETA={tomato:{n:'Tomato',e:'🍅',c:'#e74c3c'},strawberry:{n:'Strawberry',e:'🍓',c:'#e91e63'},lettuce:{n:'Lettuce',e:'🥬',c:'#4caf50'},wheat:{n:'Wheat',e:'🌾',c:'#f39c12'},corn:{n:'Corn',e:'🌽',c:'#27ae60'},potato:{n:'Potato',e:'🥔',c:'#8d6e63'},apple:{n:'Apple',e:'🍎',c:'#c0392b'},carrot:{n:'Carrot',e:'🥕',c:'#e67e22'}};
var feed=document.getElementById('f'),rb=document.getElementById('rb'),rb10=document.getElementById('rb10');
var st=document.getElementById('st'),stt=document.getElementById('stt'),ad=document.getElementById('ad');
var autoTimer=null;

function wait(ms){return new Promise(function(r){setTimeout(r,ms)})}

function fee(t,l,msg,data){
  var el=document.createElement('div');el.className='fe '+t;
  var h='<div class="el">'+l+'</div><div class="em">'+msg+'</div>';
  if(data)h+='<div class="ed">'+data+'</div>';
  el.innerHTML=h;feed.appendChild(el);feed.scrollTop=feed.scrollHeight;return el;
}

function typing(){
  var el=document.createElement('div');el.className='fe tool';
  el.innerHTML='<div class="el">PROCESSING</div><div class="em"><div class="typing"><span></span><span></span><span></span></div></div>';
  feed.appendChild(el);feed.scrollTop=feed.scrollHeight;return el;
}

function setStatus(s){st.className='status'+(s?' '+s:'');stt.textContent=s?s.toUpperCase():'IDLE'}

function moveAgent(k){var p=nodePos[k];if(!p)return;ad.style.left=p.l+'%';ad.style.top=p.t+'%';document.getElementById('ms').textContent=k.substring(0,8).toUpperCase()}

function drawRoute(from,to,id,disrupt){
  var svg=document.getElementById('rs');var f=nodePos[from],t=nodePos[to];
  if(!f||!t)return;
  var ln=document.createElementNS('http://www.w3.org/2000/svg','line');
  ln.setAttribute('x1',f.l);ln.setAttribute('y1',f.t);ln.setAttribute('x2',t.l);ln.setAttribute('y2',t.t);
  ln.setAttribute('class','rl'+(disrupt?' drl':''));ln.setAttribute('id','rl_'+id);
  svg.appendChild(ln);requestAnimationFrame(function(){ln.classList.add('vis')});
}

function setProgress(p){document.getElementById('sb').style.width=p+'%';document.getElementById('sl').textContent=p+'%'}

function resetUI(){
  feed.innerHTML='';document.getElementById('rs').innerHTML='';ad.style.display='none';setProgress(0);
  ['n0','n1','n2','n3','n4','n5','n6','n7','n8','n9'].forEach(function(id){
    var n=document.getElementById(id);if(n)n.className='mn v'});
  document.getElementById('crops').innerHTML='';
  document.getElementById('trips').innerHTML='<div style="font-size:.6rem;color:var(--d);font-family:var(--fm)">Run to see plan</div>';
  document.getElementById('weather').innerHTML='';
  document.getElementById('learn').innerHTML='<div style="font-size:.55rem;color:var(--d)">Run to see learning</div>';
  document.getElementById('bias').innerHTML='';document.getElementById('hb').innerHTML='';
  document.getElementById('sR').textContent='\u2014';document.getElementById('sR').className='sv g';
  document.getElementById('sN').textContent='\u2014';document.getElementById('sM').textContent='\u2014';
  document.getElementById('sD').textContent='\u2014';document.getElementById('sD').className='sv';
}

async function runOne(){
  var t=typing();await wait(500);t.remove();
  var res=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
  if(!res.ok)throw new Error('HTTP '+res.status);return await res.json();
}

function play(f,d){
  try{var c=new(window.AudioContext||window.webkitAudioContext)(),o=c.createOscillator(),g=c.createGain();o.connect(g);g.connect(c.destination);o.frequency.value=f;o.type='sine';g.gain.setValueAtTime(.12,c.currentTime);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+d);o.start(c.currentTime);o.stop(c.currentTime+d)}catch(e){}
}

function buildCropCards(crops){
  var el=document.getElementById('crops');el.innerHTML='';
  Object.keys(crops).forEach(function(ck){
    var c=crops[ck],m=CPMETA[ck]||{n:ck,e:'?',c:'var(--d)'};
    el.innerHTML+='<div class="cr" id="cr_'+ck+'"><span class="ci">'+m.e+'</span><div class="cf"><div class="cn">'+m.n+'</div><div class="ch" id="ch_'+ck+'">checking...</div></div><div class="ub" id="ub_'+ck+'">&mdash;</div></div>';
  });
}

function updateCrop(ck,hours,urgency){
  var el=document.getElementById('cr_'+ck);if(!el)return;el.classList.add('on');
  var h=document.getElementById('ch_'+ck),u=document.getElementById('ub_'+ck);
  if(h)h.textContent=hours+'h left';
  if(u){u.textContent=urgency;u.className='ub '+urgency}
}

async function runSim(){
  if(autoTimer)return;rb.disabled=true;rb10.disabled=true;setStatus('running');resetUI();
  ad.style.display='block';moveAgent('depot');
  fee('reasoning','AGENT INIT','FarmRoute Agent v4.0 | Multi-constraint delivery optimizer with self-learning',null);
  await wait(400);
  try{
    var data=await runOne();
    await animateSteps(data);
    showLearning(data);play(880,.12);play(1100,.18);
  }catch(e){fee('result','ERROR',e.message,null);setStatus('')}
  rb.disabled=false;rb10.disabled=false;
}

async function runAuto(count){
  if(autoTimer)return;autoTimer=true;rb.disabled=true;rb10.disabled=true;setStatus('auto');resetUI();
  ad.style.display='block';moveAgent('depot');
  fee('reasoning','AUTO RUN','Running '+count+' cycles to demonstrate self-learning...',null);
  for(var i=0;i<count;i++){
    fee('reasoning','CYCLE #'+(i+1)+'/'+count,'Running...',null);
    try{
      var data=await runOne();await animateSteps(data);showLearning(data);
      if(i<count-1){await wait(400);resetUI();ad.style.display='block';moveAgent('depot')}
    }catch(e){fee('result','ERROR','Cycle '+(i+1)+' failed: '+e.message,null);break}
    play(600+i*30,.08);
  }
  play(880,.12);play(1320,.2);
  fee('final','AUTO COMPLETE','Ran '+count+' cycles. Check learning panel.',null);
  setProgress(100);setStatus('done');autoTimer=null;rb.disabled=false;rb10.disabled=false;
}

async function animateSteps(data){
  var steps=data.steps,total=steps.length,n=0;
  // Build crop cards from data
  buildCropCards(data.crops_data||{});

  for(var s=0;s<total;s++){
    n++;var step=data.steps[s];setProgress(Math.round(n/total*80));
    var t=typing();await wait(450);t.remove();

    if(step.type==='init'){
      fee('reasoning','AGENT READY',step.message,
        'crops: '+step.result.crops.length+' | villages: '+step.result.villages+' | past runs: '+step.result.total_runs+' | lessons: '+step.result.lessons);
    }
    else if(step.type==='memory'){
      var r=step.result;
      fee('reasoning','MEMORY RECALL',step.message,
        'sessions: '+r.past_runs+' | bias: '+JSON.stringify(r.bias)+' | village_risk: '+JSON.stringify(r.village_risk||{})+' | lessons: '+r.lessons);
    }
    else if(step.type==='tool' && step.tool==='check_spoilage'){
      var r=step.result;updateCrop(r.crop,r.hours,r.urgency);
      var badge=r.urgency==='CRITICAL'?'<span style="color:var(--r);font-weight:700"> CRITICAL</span>':r.urgency==='HIGH'?'<span style="color:var(--a)"> HIGH</span>':'';
      fee('tool','TOOL \u00b7 spoilage',step.message+badge,
        'crop: '+r.crop+' | hours: '+r.hours+'h | urgency: '+r.urgency);
    }
    else if(step.type==='tool' && step.tool==='check_weather'){
      var r=step.result;
      // Update weather display
      var wid=step.message.split(':')[0].replace('Weather at ','').trim().toLowerCase().replace(/\s/g,'');
      var wel=document.getElementById('w_'+wid);
      if(!wel){
        var wdiv=document.getElementById('weather');
        var vname=step.message.replace('Weather at ','').trim();
        var wc='ws';if(r.condition==='cloudy')wc='wc';else if(r.condition==='rainy')wc='wr';else if(r.condition==='stormy')wc='wt';else if(r.condition==='hot')wc='wh';else if(r.condition==='windy')wc='ww';else if(r.condition==='foggy')wc='wf';
        wdiv.innerHTML+='<div class="wr"><span class="wv">'+vname+'</span><span class="wb '+wc+'" id="w_'+wid+'">'+r.emoji+' '+r.condition+'</span></div>';
        wel=document.getElementById('w_'+wid);
      }
      if(wel)wel.textContent=r.emoji+' '+r.condition;
      // Highlight village on map
      var vidMatch=step.message.match(/([A-Z][a-z]+(?: [A-Z][a-z]+)?)/);
      if(vidMatch){
        var vi=VIDS.indexOf(vidMatch[1].toLowerCase().replace(/\s/g,''));
        if(vi>=0){var nn=document.getElementById('n'+vi);if(nn)nn.classList.add('active')}
      }
      moveAgent(vidMatch?vidMatch[1].toLowerCase().replace(/\s/g,''):'depot');
      await wait(200);
      fee('tool','TOOL \u00b7 weather','Weather at '+step.message.replace('Weather at ','').trim(),
        'condition: '+r.condition+' | temp: '+r.temp_c+'C | road_mult: '+r.road_mult+' | spoil_mult: '+r.spoil_mult);
    }
    else if(step.type==='disrupt'){
      fee('disrupt','DISRUPTION','\u26a0 '+step.message,
        'issue: '+step.result.issue+' | delay: +'+step.result.delay_min+'min | severity: '+step.result.severity);
      // Mark disrupted village
      if(step.result.village){
        var vi=VIDS.indexOf(step.result.village.toLowerCase().replace(/\s/g,''));
        if(vi>=0){var nn=document.getElementById('n'+vi);if(nn)nn.classList.add('disrupt')}
        moveAgent(step.result.village.toLowerCase().replace(/\s/g,''));
        await wait(300);
      }
    }
    else if(step.type==='reasoning'){
      var method=step.result.method||'unknown';
      var icon=method==='llm'?'🧠':'📊';
      var ex=method==='llm'?'llm':'';
      fee('reasoning',icon+' PLANNER ('+method.toUpperCase()+')',step.result.reasoning||step.message,
        'trips: '+(step.result.trips?step.result.trips.length:0)+' | crops/trip estimation');
      if(step.result.trips){
        var tel=document.getElementById('trips');tel.innerHTML='';
        step.result.trips.forEach(function(tr,i){
          tel.innerHTML+='<div class="tri">Trip '+(i+1)+': '+tr.join(' \u2192 ')+' ('+Math.round(tr.length*12+8)+'km)</div>';
        });
        // Draw routes
        var order=[];step.result.trips.forEach(function(tr){order=order.concat(tr)});
        // Draw from depot to first crop's village, between crops, back to depot
        var prev='depot';
        for(var i=0;i<order.length;i++){
          var vkey=VIDS[i%VIDS.length]; // approximate
          drawRoute(prev,vkey,'r'+i,false);await wait(150);prev=vkey;
        }
        if(order.length>0)drawRoute(prev,'depot','rb',false);
      }
    }
    else if(step.type==='delivery_leg'){
      fee('tool','TRIP '+step.result.trip_num,step.message,
        'route: DEPOT\u2192'+step.result.route.join('\u2192')+'\u2192DEPOT | dist: '+step.result.distance_km+'km | time: '+step.result.time_hrs+'h');
      // Animate agent along route
      for(var ri=0;ri<step.result.route.length;ri++){
        moveAgent(step.result.route[ri]);await wait(400);
      }
    }
    else if(step.type==='score'){
      var r=step.result;
      fee('final','DELIVERY REPORT','Reward: '+r.reward+'/'+r.rating+' | '+r.crops_delivered+' crops in '+r.trips_count+' trips',
        'distance: '+r.total_distance_km+'km | time: '+r.total_time_hrs+'h | disruptions: '+r.disruptions+' | method: '+r.method);
      document.getElementById('sR').textContent=r.reward+' pts';
      document.getElementById('sN').textContent=data.total_runs;
      document.getElementById('sM').textContent=r.method.toUpperCase();
      document.getElementById('sM').className='sv '+(r.method==='llm'?'p':'g');
      document.getElementById('sD').textContent=r.disruptions;
      document.getElementById('sD').className='sv '+(r.disruptions>0?'a':'g');
      animateScore(Math.min(100,Math.max(0,r.reward)));
    }
    await wait(300);
  }

  // Final agent animation: depot -> each village in order -> depot
  var allVillages=[];
  if(data.trips) data.trips.forEach(function(tr){tr.route.forEach(function(r){if(r!=='depot'&&r!=='store')allVillages.push(r)})});
  moveAgent('depot');
  for(var i=0;i<allVillages.length;i++){
    moveAgent(allVillages[i]);await wait(500);
    var vi=VIDS.indexOf(allVillages[i]);
    if(vi>=0){var nn=document.getElementById('n'+vi);if(nn){nn.classList.remove('active');nn.classList.add('done')}}
    // Mark corresponding crop as done
  }
  moveAgent('depot');setProgress(100);
  document.getElementById('ms').textContent='COMPLETE';
  fee('final','AGENT DONE','All deliveries complete. Agent returned to depot.',null);
}

function showLearning(data){
  // Lessons
  var ls=data.lessons||[];
  var el=document.getElementById('learn');
  if(ls.length===0)el.innerHTML='<div style="font-size:.55rem;color:var(--d)">No lessons yet</div>';
  else{var h='';for(var i=ls.length-1;i>=Math.max(0,ls.length-6);i--)h+='<div class="li">'+ls[i]+'</div>';el.innerHTML=h}
  var lc=document.getElementById('lc');lc.textContent=ls.length+' lesson'+(ls.length!==1?'s':'');lc.style.color=ls.length>5?'var(--r)':ls.length>2?'var(--a)':'var(--g');

  // Bias bars
  var bias=data.bias||{};var maxB=Math.max(1,Math.abs(bias.tomato||0),Math.abs(bias.wheat||0),Math.abs(bias.corn||0),Math.abs(bias.strawberry||0),Math.abs(bias.lettuce||0),Math.abs(bias.potato||0),Math.abs(bias.apple||0),Math.abs(bias.carrot||0));
  var bel=document.getElementById('bias');bel.innerHTML='';
  Object.keys(bias).forEach(function(c){
    var m=CPMETA[c]||{n:c,c:'var(--d)'};
    bel.innerHTML+='<div class="bb"><span class="bl">'+m.n+'</span><div class="bt"><div class="bf" style="width:'+(Math.abs(bias[c])/maxB*100)+'%;background:'+m.c+'"></div></div></div>';
  });
  // Village risk
  var vr=data.village_risk||{};
  if(Object.keys(vr).length>0){
    bel.innerHTML+='<div style="margin-top:4px;font-size:.5rem;color:var(--d)"><b>Village Risk:</b> ';
    Object.keys(vr).forEach(function(v){bel.innerHTML+=v+': '+vr[v].toFixed(1)+' '});
    bel.innerHTML+='</div>';
  }

  // History sparkline
  var hist=data.history||[];
  var hb=document.getElementById('hb');
  if(hist.length>0){
    var maxR=Math.max(10,Math.max.apply(null,hist.map(function(h){return h.reward||0})));
    var bh='';
    for(var i=0;i<hist.length;i++){
      var h=hist[i].reward||0;bh+='<div class="hbar" style="height:'+(h/maxR*100)+'%;opacity:'+(.3+(i/hist.length)*.7)+'" title="'+(hist[i].method||'?')+': '+h+'pts"></div>';
    }
    hb.innerHTML=bh;
  }else{hb.innerHTML=''}
}

function animateScore(target){
  var fill=document.getElementById('sb'),lbl=document.getElementById('sl');
  var cur=parseFloat(fill.style.width)||0,steps=25,s=0;
  requestAnimationFrame(function step(){
    s++;var t=s/steps,e=1-Math.pow(1-t,3);
    var v=cur+(target-cur)*e;fill.style.width=v+'%';lbl.textContent=Math.round(v)+'%';
    if(s<steps)requestAnimationFrame(step);
  });
}

async function clearMem(){
  if(!confirm('Reset all learning data?'))return;
  try{var r=await fetch('/api/memory');var m=await r.json();alert('Memory: '+m.total_runs+' runs, '+(m.lessons||[]).length+' lessons. Delete memory.json to fully reset.')}catch(e){alert('Server error')}
}
