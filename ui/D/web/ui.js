'use strict'
const $=id=>document.getElementById(id)
const put=(id,s)=>$(id).textContent=s
let state=null, busy=false, mm=40, zh=navigator.language.toLowerCase().startsWith('zh')
const l=(cn,en)=>zh?cn:en
const words={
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
function highlight(){for(const b of $('size').children)b.setAttribute('aria-pressed',Number(b.textContent)===mm)}
function project(plane){
 const d=state,j=plane==='xy'?1:2
 let svg=''
 if($('grid').checked){
  let path='',k=50/d.mm_px
  for(let i=-18;i<=18;i++)path+='M'+(320+i*k)+' 0v448M0 '+(224+i*k)+'h640'
  svg='<path d="'+path+'" stroke="#19243a" opacity=".22" stroke-width="1.7"/><path d="'+path+'" stroke="#fff" opacity=".58" stroke-width="1" stroke-dasharray="3 5"/>'
 }
 if(d.instrument){
   const prev=d.actual ? [d.cursor[0]-d.actual[0]/d.mm_px,d.cursor[j]+d.actual[j-1]/d.mm_px] : null
   if(prev&&Math.hypot(prev[0]-d.cursor[0],prev[1]-d.cursor[j])>8){
     svg+='<path d="M'+prev[0]+' '+prev[1]+'L'+d.cursor[0]+' '+d.cursor[j]+'" stroke="#142b47" stroke-width="4" stroke-dasharray="6 5"/><path d="M'+prev[0]+' '+prev[1]+'L'+d.cursor[0]+' '+d.cursor[j]+'" stroke="white" stroke-width="2" stroke-dasharray="6 5"/>'
   }
   for (const [i,c] of d.instrument.centres.entries()){
    const color=d.instrument.touch[i]?'#ff7752':'#86d9ff'
    svg+='<circle cx="'+c[0]+'" cy="'+c[j]+'" r="6" fill="'+color+'" stroke="#09253b" stroke-width="2"/>'
   }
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
 put('outcome',d.locked?l('持稳通过 ','Confirmed ')+d.wins+' / '+d.total+(d.previous?l('　上轮 ',' · Last ')+(d.previous.stable?'✓':d.previous.peak?'◐':'×'):''):spec.family)
 put('run',d.locked?l('第 ','Trial ')+d.number+' / '+d.total+l(' 轮',''):'SANDBOX')
 $('setup').hidden=d.locked
 if(!$('task').options.length){
   for(const k of Object.keys(d.catalog))$('task').add(new Option(k,k))
   $('task').value=d.task;$('seed').value=d.seed;$('mode').value=d.mode
 }
 document.body.classList.toggle('point',d.mode==='point'&&!d.done)
 $('marker').hidden=!d.goal
 put('tip',d.mode==='point'?l('可点击俯视或平视图移动夹爪 · 单次上限 120 mm','Click top or front to move · 120 mm limit'):l('仅按键控制','Buttons only'))
 for(const k of ['xy','xz','iso'])$(k).src=d.images[k]
 project('xy');project('xz');highlight()
 put('steps',d.count+' / '+d.budget)
 put('ticks',d.ticks+' / '+d.limit)
 put('status',d.stable?l('持续达标','Confirmed'):d.peak?l('曾达标 · 未保持','Transient'):l('未达标','Not yet'))
 put('actual',d.actual?d.actual.map(x=>x.toFixed(1)).join(' / '):'—')
 put('grip',d.claw==='fixed'?l('固定','Locked'):tr(d.claw==='closed'?'close':'open'))
 if(d.instrument){
   const sen=d.instrument
   const n=sen.touch.filter(Boolean).length
   put('contact',sen.lost?l('双侧受力中断 · 需复核','Bilateral contact interrupted'):l('指侧受力（含桌面） ','Loaded pads incl. table ')+n+'/2'+(sen.continuous_ms?' · '+sen.continuous_ms+' ms':''))
   $('contact').classList.toggle('lost',sen.lost)
   $('contact').title=sen.normal_n.join(' / ')+' N'
   if(sen.lost) put('status',l('闭合中 · 曾失去受力','Closed · support lost'))
   put('span',l('指垫中心距 ','Pad centres ')+sen.separation+' mm')
   put('remaining',l('环境剩余 ','Ticks left ')+(d.limit-d.ticks))
   $('remaining').classList.toggle('amber',d.limit-d.ticks<10)
   const reach=Math.hypot(...(d.request||[]))
   const ratio=reach>0 ? d.request.reduce((s,x,i)=>s+x*d.actual[i],0)/reach**2 : null
   const lag=ratio!==null && ratio<.5
   $('feedback').classList.toggle('amber',lag)
   put('feedback',ratio===null?l('蓝点＝指垫 · 橙点＝接触','Blue: pad · Orange: contact'):
      (lag?l('位移不足 · ','Low travel · '):'')+l('同向实测 / 请求 ','Travel / request ')+Math.round(ratio*100)+'%')
 }
 put('log',d.recent.map(a=>['xy','xz'].includes(a.op)?a.op.toUpperCase()+' ('+a.mm+')':tr(a.op)+(a.mm?' '+a.mm:'')).join('    /    ')||l('初始状态','Initial state'))
 put('state',d.done?l('已保存','Saved'):l('● 就绪','● Ready'))
 locked(busy)
}
async function act(action){
 if(busy)return
 busy=true;locked(true);put('state',l('执行中…','In progress…'));$('state').classList.add('busy')
 try{
  const response=action?await fetch('/control',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({revision:state.revision,action})}):await fetch('/state')
  const d=await response.json()
  if(!response.ok||d.backend!=='sim')throw Error(d.error||'Invalid response')
  if(state?.number!==d.number||action?.op==='new')mm=40
  state=d;paint()
 }catch(err){put('state',l('请刷新核对状态','Reload to check state'));console.error(err)}
 finally{busy=false;$('state').classList.remove('busy');locked(false)}
}
for(const plane of ['xy','xz'])$('svg'+plane).onclick=e=>{
 if(!state||busy||state.done||state.mode!=='point')return
 const box=e.currentTarget.getBoundingClientRect(),p=state.cursor
 const x=((e.clientX-box.left)*640/box.width-p[0])*state.mm_px
 const y=(p[plane==='xy'?1:2]-(e.clientY-box.top)*448/box.height)*state.mm_px
 const f=Math.max(1,Math.hypot(x,y)/120)
 act({op:plane,mm:[Math.round(x/f),Math.round(y/f)]})
}
$('end').onclick=()=>act({op:'end'})
$('new').onclick=()=>act({op:'new',task:$('task').value,mode:$('mode').value,seed:Number($('seed').value)})
$('lang').onclick=()=>{zh=!zh;paint()}
$('grid').onchange=paint
act()
