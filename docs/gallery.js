'use strict';
const repo = 'https://github.com/sfliucug-tech/Skydive-GripDeck';
const $ = id => document.getElementById(id);
const movie = $('video');
let zh = new URLSearchParams(location.search).get('lang') === 'zh' || (!location.search && navigator.language.startsWith('zh'));
const words = {
  methods:['实验设计　 /　三种对照','DESIGN　 /　 THREE QUESTIONS'],
  pairQ:['差别来自界面吗？','Was it the interface?'],
  pairA:['重建同一种子对应的初始状态，核对物理状态摘要。机器人、相机和动作预算不变，只改变可用的操作方式。','Replay the same seed and verify that both simulations began in the same physical state. Keep the cameras and command limit fixed.'],
  pairWatch:['比较开门路径 ↗','Compare paths ↗'],
  forkQ:['失误前换个选择呢？','Could it recover?'],
  forkA:['从一次已核验的中间状态继续，允许操作者换用另一种界面。之前消耗的环境步数仍然保留。','Restore a verified state before a mistake and change the available controls. The simulator keeps the steps already spent.'],
  forkWatch:['看决策分支 ↗','See the decision fork ↗'],
  holdQ:['达标后能保持多久？','Did success last?'],
  holdA:['逐步记录环境的成功信号。另在离线副本中保持原有夹爪指令，观察物体能否留在目标区。','Track the success flag at each simulator step. In an offline copy, keep the grip unchanged and see whether the puck stays on target.'],
  holdWatch:['看滑块案例 ↗','Watch the puck ↗'],
  study:['研究结果','Study'],label:['屏幕智能体实验台　 /　09 部演示','SCREEN AGENT LAB　 /　09 FILMS'],
  headline:['同一个起点，<em>两种操作方式。</em>','One starting state. <em>Two ways to move.</em>'],
  intro:['Skydive 用方向按钮操控机器人。如果还能直接点击画面指定位置，结果会有什么不同？','Skydive operates simulated robots through a browser. Watch what changes when the same gripper can also move to a point in the image.'],
  download:['下载 MP4 ↓','Download MP4 ↓'], next:['下一部 →','Next film →'],library:['演示目录','Film index'],
  timing:['两侧按相同时间比例慢放，较短片段停在末帧。动作标注由轨迹日志重建，画面来自仿真器，不含模型思考时间。最后一部 G1 录像为独立的原始仿真回放。','Paired clips use the same slow playback scale on both sides. The shorter clip freezes on its last frame. Command overlays are reconstructed from logs. Playback excludes thinking time. The final G1 clip is a separate simulator recording.'],
  results:['研究结果　 /　84 对冻结验收','THE STUDY　 /　84 HELD-OUT PAIRS'],
  finding:['动作指令减少了，成功率差异仍不确定。','Fewer commands. An open question about success.'],
  design:['两种界面提供相同视图，每轮最多 18 条动作指令。Step 使用方向按钮，Point 还可以在俯视或平视图上点选。所有在线动作由 Skydive 自主决定。','Both conditions share the same views and 18-command budget. Step offers axis buttons. Point adds a click in the top or front view. The agent chooses every motion.'],
  wins:['持续达标','Sustained success'],moves:['平均动作指令','Mean commands'],
  stats:['点选平均少用 1.30 条动作指令。成功率差的 95% 自助区间跨过零（−3.57 至 +14.29 个百分点）。这里展示的是精选案例，不能代替完整的 280 轮统计。','The average reduction was 1.30 commands per episode. The 95% bootstrap interval for the change in success crossed zero (−3.57 to +14.29 percentage points). These selected films illustrate individual outcomes, not typical performance.'],
  read:['研究报告 ↗','Read the study ↗'],data:['280 条轨迹 ↗','280 traces ↗'],try:['本地运行 ↗','Run locally ↗'],credit:['G1 实验基于','The G1 track builds on']
};
const notes={
 transfer:['搬放途中','两边都抓起来了，为什么只有一边送到了？','同一初态，左侧在第 7 条指令时物体已经回落，第 8 条才松手。右侧用 6 条指令完成搬放。','Both lift. Only one delivers.','On the left, the object falls during command seven, before the gripper opens. On the right, the transfer finishes in six commands.'],
 hinge:['铰链门','沿着门把手的弧线移动','门把手绕铰链旋转。左侧耗尽 18 条指令，右侧在第 15 条达到目标。','Following a hinge','The handle moves in an arc. Step uses all 18 commands without finishing. Point opens the door in 15.'],
 push:['推方块','到达目标，为什么还没通过？','右侧到达目标时已经耗尽 50 个环境步，无法再确认持续性。左侧在预算内通过。','A goal at the horizon','Point reaches the target at the 50-step limit. The simulator has no time left to confirm persistence. Step finishes within budget.'],
 button:['按顶部按钮','触发和持续按下有区别','两侧都触发过环境的成功信号，右侧在一次动作结束时保持了足够长的时间。','Touch versus hold','Both runs trigger a success signal. Only Point sustains it long enough at the end of a command.'],
 lift:['抓取方块','同样成功，两种不同的接触记录','两侧都完成了搬放。左侧曾在指面距离略大于零时保持受力，所以只看几何距离会漏判。','Two lifts, different evidence','Both trials pass. On the left, a small positive contact distance masks an active simulated grip. The force audit explains the discrepancy.'],
 drawer:['拉开抽屉','同一个抽屉，不同的动作成本','左侧用 11 条动作指令，右侧用 6 条。这只反映动作指令数，未计算思考时间。','Opening the same drawer','Both finish. Step uses 11 commands and Point uses six. These are motion commands, not elapsed desktop time.'],
 slide:['滑动圆块','短暂成功之后','左侧通过了 0.10 秒判据。另一次离线延长测试中，再过 40 毫秒圆块就滑出了目标区。影片在原试验结束时停止。','A fleeting success','Step passes the 0.10 s test. In a separate offline continuation, the puck slips out of range 40 ms later. The film ends at the original endpoint.'],
 fork:['失败分支','从第 7 条指令后重新决策','两侧从同一个中间状态开始。左侧是新分支，第 43 个环境步通过。右侧是原轨迹。此先导案例不计入 280 轮。','A second chance','Both sides resume from the same state after command seven. The new branch on the left passes at native step 43. This pilot is separate from the main study.'],
 g1:['G1 自主纠错','第三次闭合，提起了罐子','右手前两次没有包住罐身，第三次五指接触，最后净升 50.4 毫米。此为早期多视角实验，采用独立的 0.50 秒判据。','A third attempt with G1','The right hand misses twice, then establishes five-finger contact and lifts the can by 50.4 mm. This earlier multi-view simulation used a separate 0.50 s hold test.']
};
let films=[],index=0;
const pick=a=>a[zh?0:1];
function show(i,play){
 index=i;const f=films[i],a=notes[f.name],source='films/'+f.name+'.mp4';
 if(movie.getAttribute('src')!==source){movie.pause();movie.poster='films/'+f.name+'.jpg';movie.src=source}
 $('file').href=source;
 $('num').textContent=String(i+1).padStart(2,'0')+' / 09';
 $('seed').textContent=f.name==='g1'?'UNITREE G1   /   #030':f.runs[0].task+'   /   SEED '+f.runs[0].seed;
 $('title').textContent=a[zh?1:3];$('note').textContent=a[zh?2:4];
 $('links').replaceChildren();
 for(const [j,r] of f.runs.entries()){
   const link=document.createElement('a');link.href=repo+'/blob/main/'+r.path;
   link.textContent=(r.id?'#'+r.id:j===0?'Branch':'Parent')+pick([' 轨迹 ↗',' trace ↗']);
   $('links').append(link);
 }
 Array.from($('queue').children).forEach((b,n)=>{b.classList.toggle('active',n===i);b.setAttribute('aria-current',n===i?'true':'false')});
 if(play){movie.currentTime=0;movie.play().catch(()=>{});if(matchMedia('(max-width:830px)').matches)movie.scrollIntoView({block:'start'})}
}
function navigate(i){
 const url=new URL(location.href);
 url.hash=films[i].name;
 history.replaceState({},'',url);
 show(i,true)
}
function paint(){
 document.documentElement.lang=zh?'zh-CN':'en';$('lang').textContent=zh?'EN':'中文';
 document.querySelectorAll('[data-i]').forEach(el=>el.innerHTML=pick(words[el.dataset.i]));
 $('report').href=repo+'/blob/main/'+(zh?'study/主报告.md':'docs/study.md');
 $('queue').replaceChildren();
 films.forEach((f,i)=>{
  const b=document.createElement('button');
  const img=document.createElement('img');img.src='films/'+f.name+'.jpg';img.alt='';
  const t=document.createElement('div'),h=document.createElement('b'),k=document.createElement('small');
  h.textContent=zh?notes[f.name][0]:f.title;
  k.textContent=(f.name==='g1'?'G1':f.name==='fork'?'Pilot':f.runs[0].task.startsWith('Fetch')?'Fetch':'Sawyer')+'  ·  '+f.seconds.toFixed(1)+'s';
  const icon=document.createElement('i');icon.textContent='▶';icon.setAttribute('aria-hidden','true')
  t.append(h,k);b.append(img,t,icon);b.onclick=()=>navigate(i);$('queue').append(b);
 });
 show(index,false)
}
$('lang').onclick=()=>{zh=!zh;const url=new URL(location.href);url.searchParams.set('lang',zh?'zh':'en');history.replaceState({},'',url);paint()};
$('next').onclick=()=>navigate((index+1)%films.length);
window.addEventListener('hashchange',()=>{let i=films.findIndex(f=>f.name===location.hash.slice(1));if(i>=0)show(i,false)});
fetch('films/manifest.json').then(r=>r.json()).then(data=>{
 films=data;films.push({name:'g1',title:'G1 recovery',seconds:8.4,runs:[{id:30,path:'g1/bench30/rounds/30.jsonl'}]});
 index=Math.max(0,films.findIndex(f=>f.name===location.hash.slice(1)));
 document.querySelectorAll('[data-film]').forEach(b=>b.onclick=()=>{
   navigate(films.findIndex(f=>f.name===b.dataset.film));
   movie.scrollIntoView({block:'center'})
 });
 paint()
}).catch(()=>{$('note').textContent='Serve the docs folder over HTTP to load the film index.'});
