'use strict'
const $=id=>document.getElementById(id)
const put=(id,s)=>$(id).textContent=s
let state=null, busy=false, mm=40, zh=navigator.language.toLowerCase().startsWith('zh')
const l=(cn,en)=>zh?cn:en
const words={
 films:['演示 ↗','Films ↗'],taskLabel:['仿真任务','Task'],modeLabel:['操作模式','Interface'],seedLabel:['种子','Seed'],
 top:['俯视','Top'],front:['平视','Front'],scene:['场景','Scene'],
 tcp:['夹爪中心','Gripper'],target:['任务目标','Goal'],scale:['网格 50 mm','Grid 50 mm'],cta:['网页动作','Commands'],
 label:['任务反馈','Feedback'],mm:['实测位移 X / Y / Z · mm','Measured X / Y / Z · mm'],
 labelgrip:['夹爪指令','Gripper input'],tickLabel:['环境步数','Env. steps'],
 title1:['移动步长','Increment'],title2:['位移控制','Translation'],title3:['夹爪与等待','Gripper & time'],
 forward:['前进 ↑','Forward ↑'],back:['后退 ↓','Back ↓'],left:['左移 ←','Left ←'],right:['右移 →','Right →'],
 up:['升高 ↑','Up ↑'],down:['降低 ↓','Down ↓'],close:['闭合','Close'],open:['张开','Open'],hold:['等待','Hold'],new:['新场景','Reset'],end:['结束本轮','End episode']}
const tr=k=>l(...words[k])
function button(k,fn){const b=document.createElement('button');b.id=k;b.onclick=fn;return b}
for(const n of [5,10,20,40,80,120]){
 const b=button('n'+n,()=>{mm=n;highlight()});b.textContent=n;$('size').append(b)
}
for(const op of ['left','forward','up','right','back','down','open','close','hold']){
 const arm=!['open','close','hold'].includes(op)
 $(arm?'moves':'fingers').append(button(op,()=>act(arm?{op,mm}:{op})))
}
function highlight(){put('increment',mm+' MM');for(const b of $('size').children)b.setAttribute('aria-pressed',Number(b.textContent)===mm)}
function project(plane){
 const d=state,j=plane==='xy'?1:2
 let svg=''
 if($('grid').checked){
  let path='',k=50/d.mm_px
  for(let i=-18;i<=18;i++)path+='M'+(320+i*k)+' 0v448M0 '+(224+i*k)+'h640'
  svg='<path d="'+path+'" stroke="#19243a" opacity=".22" stroke-width="1.7"/><path d="'+path+'" stroke="#fff" opacity=".58" stroke-width="1" stroke-dasharray="3 5"/>'
 }
 const at=p=>'<g transform="translate('+p[0]+','+p[j]+')">'
 if(d.goal)svg+=at(d.goal)+'<circle r="19" stroke="#562b07" stroke-width="6" fill="none"/><circle r="19" stroke="#ffc149" stroke-width="4" fill="none"/><circle r="4" fill="#ffb425" stroke="#6c3811"/></g>'
 svg+=at(d.cursor)+'<path d="M-22 0H22 M0 -22V22" stroke="#063441" stroke-width="7"/><path d="M-22 0H22 M0 -22V22" stroke="#50ffe7" stroke-width="4"/><circle r="7" fill="#1b2944" stroke="#fff" stroke-width="2"/></g>'
 $('svg'+plane).innerHTML=svg
}
function locked(v){
 const d=state
 for(const b of document.querySelectorAll('button:not(#lang):not(#new)'))b.disabled=v||!d||d.done||(d.claw==='fixed'&&['close','open'].includes(b.id))
 $('new').disabled=v
}
function paint(){
 if(!state)return
 const d=state, spec=d.catalog[d.task]
 document.documentElement.lang=zh?'zh':'en'
 Object.keys(words).forEach(k=>put(k,tr(k)))
 put('lang',zh?'EN':'中文')
 put('suite',d.robot==='Fetch'?'Gymnasium Robotics':'Meta-World')
 put('bot',d.robot+'  /  MuJoCo')
 put('tag',d.task+'  ·  '+d.mode.toUpperCase()+'  /  SEED '+d.seed)
 put('goal',d.done?l('测试结束','Session complete'):l(spec.title_zh,spec.title))
 $('films').hidden=d.locked
 $('films').href='https://sfliucug-tech.github.io/Skydive-GripDeck/?lang='+(zh?'zh':'en')
 $('outcome').hidden=!d.locked
 put('outcome',d.locked?l('持稳通过 ','Confirmed ')+d.wins+' / '+d.total+(d.previous?l('　上轮 ',' · Last ')+(d.previous.stable?'✓':d.previous.peak?'◐':'×'):''):spec.family)
 put('run',d.locked?l('第 ','Trial ')+d.number+' / '+d.total+l(' 轮',''):'SANDBOX')
 $('setup').hidden=d.locked
 if(!$('task').options.length){
   for(const k of Object.keys(d.catalog))$('task').add(new Option(k,k))
   $('task').value=d.task;$('seed').value=d.seed;$('mode').value=d.mode
 }
 document.body.classList.toggle('point',d.mode==='point'&&!d.done)
 $('marker').hidden=!d.goal
 clearPreview()
 for(const k of ['xy','xz','iso'])$(k).src=d.images[k]
 project('xy');project('xz');highlight()
 put('steps',d.count+' / '+d.budget)
 put('ticks',d.ticks+' / '+d.limit)
 put('status',d.stable?l('持续达标','Confirmed'):d.peak?l('曾达标 · 未保持','Transient'):l('未达标','Not yet'))
 $('status').className=d.stable?'confirmed':d.peak?'transient':''
 for (const [id,used,max] of [['cmdProgress',d.count,d.budget],['simProgress',d.ticks,d.limit]]) {
  const meter=$(id); meter.max=max; meter.value=used
  meter.classList.toggle('low',used>=max*.8)
 }
 put('actual',d.actual?d.actual.map(x=>x.toFixed(1)).join(' / '):'—')
 put('grip',d.claw==='fixed'?l('固定','Locked'):tr(d.claw==='closed'?'close':'open'))
 put('log',d.recent.map(a=>['xy','xz'].includes(a.op)?a.op.toUpperCase()+' ('+a.mm+')':tr(a.op)+(a.mm?' '+a.mm:'')).join('    /    ')||l('初始状态','Initial state'))
 put('state',d.done?l('已保存','Saved'):l('● 就绪','● Ready'))
 locked(busy)
}
async function act(action){
 if(busy)return
 busy=true;clearPreview();locked(true);put('state',l('执行中…','In progress…'));$('state').classList.add('busy')
 try{
  const response=action?await fetch('/control',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({revision:state.revision,action})}):await fetch('/state')
  const d=await response.json()
  if(!response.ok||d.backend!=='sim')throw Error(d.error||'Invalid response')
  if(state?.number!==d.number||action?.op==='new')mm=40
  state=d;$('state').classList.remove('error');paint()
 }catch(err){$('state').classList.add('error');put('state',l('请刷新核对状态','Reload to check state'));console.error(err)}
 finally{busy=false;$('state').classList.remove('busy');locked(false)}
}
function clearPreview(){
 document.querySelectorAll('.ghost').forEach(n=>n.remove())
 $('tip').classList.remove('preview')
 if(!state)return
 put('tip',state.done?l('本轮已结束','Episode complete'):state.mode==='point'
  ? l('悬停预览，点击移动 · 上限 120 mm','Hover to preview · Click to move · 120 mm limit')
  : l('仅按键控制','Buttons only'))
}
function pointAt(plane,e){
 if(!state||busy||state.done||state.mode!=='point')return null
 const box=e.currentTarget.getBoundingClientRect(),p=state.cursor
 const x=((e.clientX-box.left)*640/box.width-p[0])*state.mm_px
 const y=(p[plane==='xy'?1:2]-(e.clientY-box.top)*448/box.height)*state.mm_px
 const f=Math.max(1,Math.hypot(x,y)/120)
 return {op:plane,mm:[Math.round(x/f),Math.round(y/f)]}
}
function preview(plane,e){
 const a=pointAt(plane,e)
 if(!a)return
 clearPreview()
 const col=plane==='xy'?1:2
 const x=state.cursor[0]+a.mm[0]/state.mm_px
 const y=state.cursor[col]-a.mm[1]/state.mm_px
 const line='M'+state.cursor[0]+' '+state.cursor[col]+' L'+x+' '+y
 const shapes='<path d="'+line+'" stroke-dasharray="8 6"/><circle cx="'+x+'" cy="'+y+'" r="12"/>'
 $('svg'+plane).insertAdjacentHTML('beforeend','<g class="ghost" pointer-events="none" fill="none"><g stroke="#101d35" stroke-width="5">'+shapes+'</g><g stroke="white" stroke-width="2">'+shapes+'</g></g>')
 $('tip').classList.add('preview')
 const sign=n=>n>0?'+'+n:String(n)
 put('tip',l('请求位移','Request')+'   X '+sign(a.mm[0])+' mm   /   '+plane[1].toUpperCase()+' '+sign(a.mm[1])+' mm')
}
for(const plane of ['xy','xz']){
 const svg=$('svg'+plane)
 svg.onpointermove=e=>preview(plane,e)
 svg.onpointerleave=clearPreview
 svg.onclick=e=>{const a=pointAt(plane,e);if(a)act(a)}
}
$('end').onclick=()=>act({op:'end'})
$('new').onclick=()=>$('seed').reportValidity()&&act({op:'new',task:$('task').value,mode:$('mode').value,seed:Number($('seed').value)})
$('lang').onclick=()=>{zh=!zh;paint()}
$('grid').onchange=paint
act()
