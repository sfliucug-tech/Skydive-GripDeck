const el=id=>document.getElementById(id), put=(id,t)=>el(id).textContent=t
const sides={left:'左',right:'右'}
const digits={thumb:'拇',index:'食',middle:'中',ring:'无',pinky:'小'}
const preset={open:'张开',half:'预弯',grasp:'闭合'}
const btn=(a,t)=>'<button data-a="'+a+'">'+t+'</button>'
const row=(s,n,entries)=>Object.entries(entries).map(([k,t])=>btn(s+'_'+k,n+t)).join('')
for(const [s,n] of Object.entries(sides)){
 el('arms').insertAdjacentHTML('beforeend','<article class="'+s+'"><div class="handTitle"><b>'+n+'臂 · '+s.toUpperCase()+'</b><span id="'+s+'Touch"></span></div><div class="wrist"><span id="'+s+'Wrist"></span><span id="'+s+'Contact"></span></div><div class="controls">'+row(s,n,{left:'移 ←',forward:'前伸 ↑',up:'抬高 ↑',roll_in:'腕内旋',right:'移 →',backward:'收回 ↓',down:'放低 ↓',roll_out:'腕外旋'})+'</div><div class="grip">'+row(s,n+'手',{open:'张开',half:'预弯',grasp:'包握'})+'</div></article>')
}
for(const [s,n] of Object.entries(sides)){
 let keys=el('arms').querySelectorAll('.'+s+' .controls button')
 for(const [i,word] of ['左移 ←','前伸 ↑','抬高 ↑','','右移 →','收回 ↓','放低 ↓',''].entries()){
  if(word)keys[i].textContent=n+'臂'+word
 }
}
el('bodyKeys').innerHTML=Object.entries({walk_forward:'前进 8cm',walk_backward:'后退 8cm',walk_left:'左移 8cm',walk_right:'右移 8cm',turn_left:'左转 12°',turn_right:'右转 12°',squat_down:'下蹲 5cm',squat_up:'起身 5cm',waist_forward:'前倾',waist_backward:'后仰',waist_left:'腰左转',waist_right:'腰右转',waist_roll_left:'左倾',waist_roll_right:'右倾',waist_reset:'腰部回正'}).map(x=>btn(...x)).join('')
let previous=null,data,busy=false,depth=false
function paint(){
 if(!data)return
 document.body.classList.toggle('zoom',el('zoom').checked)
 el('eye').src=data.images[depth?'depth':'head']
 el('dep').setAttribute('aria-pressed',depth);el('rgb').setAttribute('aria-pressed',!depth)
 for(const view of ['top','front']){
  el(view).src=data.images[view]
  let items=''
  if(el('grid').checked){
   let lines=''
   for(let x=0;x<640;x+=32)lines+='M'+x+' 0v400'
   for(let y=8;y<400;y+=32)lines+='M0 '+y+'h640'
   items='<path d="'+lines+'" stroke="#172d42" opacity=".25" stroke-width="1.8"/><path d="'+lines+'" stroke="white" opacity=".45" stroke-width="1" stroke-dasharray="3 3"/>'
  }
  if(el('grid').checked){
   let ticks=''
   for(let x=16;x<640;x+=32)for(let y=8;y<400;y+=32)ticks+='M'+x+' '+(y-3)+'v6M'+(x-19)+' '+(y+16)+'h6'
   items+='<path d="'+ticks+'" stroke="#153141" stroke-width="3" opacity=".35"/><path d="'+ticks+'" stroke="white" stroke-width="1.5" opacity=".8"/>'
  }
  if(el('markers').checked){
   for(const [s,n] of Object.entries(sides)){
    const p=data.hands[s].point,col=s=='left'?'#006e5d':'#194cba'
    const axis=view=='top'?1:2, old=previous?.[s]?.point
    if(old && Math.hypot(old[0]-p[0],old[axis]-p[axis])>6){
      items+='<circle cx="'+old[0]+'" cy="'+old[axis]+'" r="14" stroke="white" stroke-dasharray="4 4" stroke-width="3" fill="none"/><path d="M'+old[0]+' '+old[axis]+' L'+p[0]+' '+p[axis]+'" stroke="'+col+'" stroke-width="3" stroke-dasharray="4 3"/>'
    }
    items+='<g transform="translate('+p[0]+' '+p[view=='top'?1:2]+')"><circle r="14" stroke="white" fill="none" stroke-width="4"/><circle r="14" stroke="'+col+'" fill="none" stroke-width="2.5"/><path d="M-8 0H8M0 -8V8" stroke="white" stroke-width="5"/><path d="M-8 0H8M0 -8V8" stroke="'+col+'" stroke-width="3"/><circle cx="-18" cy="-22" r="13" fill="'+col+'"/><text x="-18" y="-16" text-anchor="middle" fill="white" font-size="17" font-weight="bold">'+s[0].toUpperCase()+'</text></g>'
   }
  }
  el(view+'Grid').innerHTML=items
 }
}
function render(d){
 if(d.version!='G1-SIM-V2'||d.backend!='sim')throw Error('未检测到 V2 仿真')
 if(data?.bench.index!==d.bench.index)previous=null
 else if(data.count!==d.count)previous=data.hands
 data=d
 const trial=d.bench
 put('trial',trial.done?'本批完成 · 请停止操作':('第 '+trial.index+' / '+trial.max+' 轮 · 录制中'))
 put('prev',(trial.prev||'自动计分')+'　 本批成功 '+trial.wins+' 次')
 if(trial.done)document.body.classList.add('finish')
 if(!el('length').childElementCount){
   el('length').innerHTML=d.mm_options.map(n=>btn('mm_'+n,n)).join('')
   el('rotation').innerHTML=d.deg_options.map(n=>btn('deg_'+n,n+'°')).join('')
 }
 document.querySelectorAll('[data-a]').forEach(b=>{
   if(/^(mm|deg|scene)_/.test(b.dataset.a))b.setAttribute('aria-pressed',['mm_'+d.mm,'deg_'+d.deg,'scene_'+d.scene].includes(b.dataset.a))
 })
 const rec=d.recording
 put('rec',rec.active?'● REC '+rec.seconds.toFixed(1)+'s':'已停止')
 put('record',rec.active?'停止并保存':'开始录制')
 el('record').dataset.a=rec.active?'video_stop':'video_start'
 el('save').hidden=!rec.latest
 if(rec.latest){el('save').href='/recordings/'+rec.latest;el('save').download=rec.latest}
 put('count','第 '+d.count+' 步 · '+d.time.toFixed(1)+' s')
 put('balance',d.stable?'站立稳定':'失稳')
 const wrapped=Object.values(d.hands).some(h=>h.wrap)
 const empty=Object.values(d.hands).some(h=>h.preset=='grasp'&&!h.wrap)
 const touch=Object.values(d.hands).some(h=>h.contacts.length)
 put('result',d.placed?'已放入目标区':d.dropped?'罐子掉落':d.tipped?'罐子倾倒':d.lifted?'已抓起可乐罐':wrapped?'已包住 · 未提起':empty?'抓空':touch?'接触罐身':'尚未接触')
 el('result').classList.toggle('warn',d.tipped||d.dropped||empty&&!wrapped)
 put('last',d.count?d.last:'初始站姿')
 put('travel',d.move?d.move.setpoint+' / '+d.move.measured+' mm':'—')
 const m=d.move
 const drift=m&&m.setpoint>0&&m.measured<0.5*m.setpoint
 const fraction=m&&m.setpoint>0?Math.round(100*m.measured/m.setpoint):0
 el('travel').classList.toggle('warn',!!drift)
 const warn=rec.error||(drift?'位移不足 · 实测为目标的 '+fraction+'%':'')||d.warning
 put('notice',warn||'就绪 · 可操作');el('notice').classList.toggle('warn',!!warn)
 for(const [s,n] of Object.entries(sides)){
   const h=d.hands[s],p=h.wrist_mm
   put(s+'Wrist','腕位（相对骨盆） 右 '+p[0]+'　前 '+p[1]+'　高 '+p[2]+' mm')
   put(s+'Touch',n+'手 · '+(h.wrap?'已包住':preset[h.preset])+'　'+h.contacts.length+'/5 指接触')
   put(s+'Contact',h.contacts.length?'接触 '+h.contacts.map(k=>digits[k]).join(' · '):'无接触')
 }
 put('history',d.recent.join('　/　')||'暂无动作')
 paint()
}
async function act(action){
 if(busy||data?.bench.done)return
 busy=true;put('notice',action?'执行中…':'加载仿真…')
 const disable=v=>document.querySelectorAll('[data-a]').forEach(b=>b.disabled=v||!!data?.bench.done)
 disable(true)
 try{
  const res=await fetch(action?'/api/action':'/api/state',action?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action})}:{})
  if(!res.ok)throw Error('HTTP '+res.status)
  render(await res.json())
 }catch(e){put('notice','连接异常，刷新核对状态');el('notice').classList.add('warn');console.error(e)}
 finally{busy=false;disable(false)}
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b&&!busy)act(b.dataset.a)})
for(const id of ['grid','markers','zoom'])el(id).onchange=paint
el('rgb').onclick=()=>{depth=false;paint()}
el('dep').onclick=()=>{depth=true;paint()}
act()
