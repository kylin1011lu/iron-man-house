"""Generate a self-contained, file:// compatible comparison desk from verified local plates."""
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((root/name).read_text())
reports=read('reports/plates_12.json')
bay=read('previews/exterior11/12/bay/render.json')['plates']
feet={v:read(f'reports/feet_{v}.json') for v in ('10','11')}
data=dict(joins=read('reports/site_10.json')['arc_join'],bay=bay,feet=feet,changes=reports['pairs']['09_10_sun'],
          eaves=read('reports/profiles_12.json')['stations_film_xy_px'])
html=r"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,"><title>马里布住宅 · 海崖与弧窗</title>
<style>
:root{color-scheme:dark;--base:#121917;--line:#394540;--pale:#a9b8ae;--gold:#f0c488;--text:#f4f1e9}
*{box-sizing:border-box}body{margin:0;background:var(--base);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;font-size:15px;line-height:1.7}main,header{width:min(1380px,93%);margin:auto}
header,.row,nav,.links{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header{padding:20px 0;border-bottom:1px solid var(--line)}nav,.links{justify-content:flex-start;gap:8px 20px}
a{color:var(--gold);text-decoration:none}a:hover{text-decoration:underline}nav a{color:var(--pale)}b{font-weight:550}
small,.index{color:var(--gold);letter-spacing:.12em;font:12px/1.8 ui-monospace,monospace}.brand{letter-spacing:.12em;font-size:13px}h1,h2{line-height:1.25;font-weight:500;margin:0;letter-spacing:.02em}h1{font-size:clamp(25px,3.2vw,46px)}h2{font-size:clamp(22px,2.3vw,32px)}h3{font-size:19px;font-weight:500;margin:0 0 6px}p,figcaption{margin:8px 0;color:var(--pale)}
section{padding:35px 0;border-bottom:1px solid var(--line)}.desk{margin-top:17px}.switches{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:11px 0}.sub{color:var(--pale);font-size:13px}
button{appearance:none;border:1px solid var(--line);background:transparent;color:#ced8d0;font:inherit;font-size:14px;padding:6px 13px;border-radius:4px;cursor:pointer}button:hover{border-color:var(--gold)}button[aria-pressed=true]{color:#171f1d;background:#edcc98;border-color:#edcc98}button:focus-visible,input:focus-visible{outline:2px solid #e9d4a2;outline-offset:4px}
.stage{position:relative;overflow:hidden;isolation:isolate;aspect-ratio:1920/804;--cut:44%;background:#090e0d;cursor:ew-resize;touch-action:pan-y;user-select:none}
.stage img, .stage svg{display:block;position:absolute;inset:0;width:100%;height:100%;pointer-events:none;-webkit-user-drag:none}
.front{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}.handle{position:absolute;top:0;bottom:0;width:1px;background:white;left:var(--cut);box-shadow:0 0 5px #0006}
.handle:after{content:'‹  ›';white-space:pre;position:absolute;top:50%;left:0;background:#101915cc;border:1px solid #ffffffb0;color:white;font-size:19px;width:38px;height:38px;line-height:35px;border-radius:50%;text-align:center;transform:translate(-50%,-50%)}
.badge{position:absolute;top:12px;left:12px;padding:4px 11px;border-radius:3px;background:#101715dd;font-size:13px;color:#f7f2e8;pointer-events:none}
.end{left:auto;right:12px}.marked .handle:after{top:14%}.blend .front{clip-path:none;opacity:var(--opacity)}.blend .handle{display:none}
.slide{display:flex;align-items:center;gap:14px;padding:12px 0}input[type=range]{accent-color:var(--gold);flex:1;min-width:40px;max-width:450px;cursor:pointer}
.slide a,.slide button{font-size:13px;white-space:nowrap}.slide small{margin-left:auto;letter-spacing:0}
.note{font-size:15px;margin-top:0;color:#cad4cb}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}.grid img,video,figure img{width:100%;display:block}.grid .desk{margin:0}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:2px;padding:14px 0}
.metrics div{background:#1c2824;padding:14px 20px}.metrics strong{display:block;color:#f4d6a8;font-weight:450;font-size:clamp(20px,2vw,30px);font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;text-align:left;color:#c8d3ca;font-size:14px}td,th{padding:11px 6px;border-bottom:1px solid var(--line);vertical-align:top}th{font-weight:500;color:var(--gold)}td:first-child{width:21%;color:var(--text)}
figure{margin:0}footer{padding:25px 0 54px}.thumbs{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}.thumbs a{font-size:13px}.thumbs img{width:100%;display:block;margin-bottom:5px}
@media(max-width:780px){.grid{grid-template-columns:1fr;gap:18px}.metrics,.thumbs{grid-template-columns:repeat(2,1fr)}header{padding:12px 0;gap:6px}nav,.links{gap:5px 13px}section{padding:24px 0}.badge{font-size:11px;top:6px;left:6px;padding:3px 7px}.end{left:auto;right:6px}.handle:after{width:30px;height:30px;line-height:26px}button{font-size:13px;padding:5px 9px}.slide{gap:8px}.slide small{display:none}.metrics div{padding:10px}body{font-size:14px}td:first-child{width:24%}td{font-size:13px}}
</style>
<header><a class="brand" href="#full">MALIBU　/　11 + 12</a><nav><a href="#full">五机位</a><a href="#stone">支肋</a><a href="#roof">屋顶</a><a href="#bay">弧窗</a><a href="#stairs">楼梯</a><a href="#screen">拉远</a></nav></header>
<main>
<section id="full">
<div class="row"><h1>海崖支肋与客厅弧窗</h1><div class="links"><a href="build/Malibu_11.blend">11 整屋工程 ↗</a><a href="build/Malibu_12.blend">12 样板工程 ↗</a></div></div>
<p>10 版楼梯已接入整屋。11 版修正六根支肋与崖壁的衔接，12 版试做一跨弧窗。</p>
<div id="whole" class="desk"></div>
<div class="links sub"><a href="reports/plates_12.json">各版画面差异</a><a href="reports/east_fit_10.json">东翼投影试算</a><a href="reports/profiles_12.json">四版檐口测点</a><a href="全屋复核.html">03 / 04 历史对照</a></div>
</section>
<section id="stone"><small>01　/　EXT_NEAR · EXT_PULLBACK · EXT_BUTTRESS · F032</small>
<h2>支肋落在岩面的哪一层</h2>
<p>10 版左侧两根被埋得过深，最右支肋前缘有两角高出岩面。11 版重做了车库下方的三角侧面和岩床，同时抬高窄窗，保留车库地坪标高。</p>
<div class="metrics" id="metric"></div>
<div class="sub">各机位可见落点相对原片估读的平均纵向绝对偏差，单位为原幅像素。斜视只计五根，其他视角各六根。</div>
<div id="legs" class="desk"></div>
<div class="links sub"><a href="reports/feet_10.json">10 落点与窗带</a><a href="reports/feet_11.json">11 落点与窗带</a><a href="previews/exterior11/11/aux/WATERLINE.png">水线低角度</a><a href="previews/exterior11/10/aux/POOL.png">从泳池看连桥</a></div>
</section>
<section id="roof"><small>02　/　SITE_MATCH</small><h2>保留双筒，另测俯角</h2>
<div id="pitch" class="desk"></div>
<p>以原瞄准点为轴将俯角增加 5°，双筒投影纵距从 169.34 增至 190.81 像素，原片估读约 191 像素。五个屋面外缘位置仍有明显偏差。试验相机单独保存，原机位继续用于对照。</p>
<div class="links sub"><a href="reports/site_10.json">俯角试算</a><a href="references/luma/EXT_ROOF.jpg">另一帧屋顶</a><a href="references/luma/EXT_APPROACH.jpg">到达区</a><a href="previews/exterior11/10/aux/DETAIL.png">筒间接缝</a><a href="previews/exterior11/10/aux/ROOF_PLAN.png">屋顶俯视</a></div>
<div id="edges" class="desk"></div>
</section>
<section id="bay"><small>03　/　PANORAMA　·　12</small><h2>同一跨窗，从室外走到窗脚</h2>
<p>沿弧 2.729 米。玻璃厚 16 毫米，两侧各有三块石灰石贴面。11 版借用 12 版相机作同光参照。新窗透射更亮，接到旧窗带时仍有明显分界。</p>
<div id="glass" class="desk"></div>
<div class="links" id="crops"></div><p class="sub">原尺寸局部按 3840 × 1608 画幅裁切，Cycles CPU 24 采样。耗时包含写盘，当时有并行任务。外看沿用日景曝光，内看提高 1.5 档，斜看提高 2 档。两版使用相同的机位曝光。</p>
<div class="links sub"><a href="reports/bay_12.json">样板尺寸与接缝</a><a href="previews/exterior11/12/bay/render.json">局部用时与参数</a><a href="references/frames/F004.jpg">客厅原片</a><a href="references/frames/LIVING_REVERSE.jpg">室内反打</a></div>
</section>
<section id="stairs"><small>04　/　ATRIUM　·　S2</small><h2>楼梯接回整屋</h2>
<p>10 版重设计的梯段、平台、三块楼板和水幕保留到 11、12。门扇与拉手随轴转动，关门拍照后恢复开启 90°。下列为 10 版复核画面，后两版另做了几何和通行复测。</p>
<div class="grid"><figure><a href="中庭楼梯.html"><img loading="lazy" src="previews/revision10/ATRIUM.png" alt="中庭与水幕"></a><figcaption>面向水幕，右侧短阶接弧形平台，左侧下行。</figcaption></figure>
<figure><a href="previews/revision10/GARAGE_DOOR.png"><img loading="lazy" src="previews/revision10/GARAGE_DOOR.png" alt="车库门关闭"></a><figcaption>车库门关闭机位。墙面比原片更亮、更暖。</figcaption></figure></div>
<div id="walk" class="thumbs"></div>
<div class="links sub"><a href="中庭楼梯.html">楼梯原片对照</a><a href="reports/junction_11.json">11 接缝复测</a><a href="reports/junction_12.json">12 接缝复测</a><a href="reports/routes_11.json">11 三条路线</a><a href="reports/routes_12.json">12 三条路线</a></div>
</section>
<section id="screen"><small>05　/　SEA_PULLBACK　·　11</small><h2>沿海侧拉远</h2><p>11 版 Workbench 结构预览 · 160 帧 · 1280 × 536 · 6.67 秒。部分透明面已隐藏，用于观察悬挑、支肋和岸线的相对位置。</p>
<video controls playsinline muted loop preload="metadata" src="previews/exterior11/11/SEA_PULLBACK.mp4"></video>
</section>
<section><h2>按画面影响排序</h2>
<table><thead><tr><th>部位</th><th>结论和复核方向</th></tr></thead><tbody>
<tr><td>01　崖肩和支肋</td><td>四个视角的落点误差均有降低。F032 斜视的中间两根仍偏低约 18 像素，外侧车库侧墙露出较多。下一轮连同岩层、植被和阴影检查。</td></tr>
<tr><td>02　窗带与檐底</td><td>三道檐口的 46 处测点保持一致。12 版一跨可直接看到室内，邻窗仍用简化材质。优先统一玻璃反射与室内外亮度。</td></tr>
<tr><td>03　陆侧轮廓</td><td>俯角可以解释筒间距的差异，无法同时对齐两翼边缘。继续用夜景参考里的翼端、月牙和固定窗缝核对。</td></tr>
<tr><td>04　东翼透视</td><td>拉远中段五点平均偏右 11.11 像素。整翼向西移动约 0.52 米会使远景五点平均偏差由 1.59 增至 9.43 像素。保留原翼和机位。</td></tr>
<tr><td>05　泳池与石基</td><td>正面三列白墙上下缘和可见石基厚度的平均绝对偏差各为 2.33 像素。水面、庭院植物和连桥下的阴影仍待细化。</td></tr>
</tbody></table></section>
<footer class="links"><a href="复刻计划与跟进.md">计划与进度</a><a href="README.md">复现说明</a><a href="references/index.html">参考图库</a><a href="#full">回到五机位 ↑</a></footer></main>
<script>
const data=__DATA__,base='previews/exterior11/',el=id=>document.getElementById(id)
function deck(id,views,modes,source,note,marks=null){
 const host=el(id)
 let key=Object.keys(views)[0],mode=Object.keys(modes)[0],blend=false,visible=false
 host.innerHTML='<div class="row"><div class="switches views"></div><div class="switches modes"></div></div><div class="stage"><img class="back"><img class="front"><svg aria-hidden="true"></svg><span class="handle"></span><span class="badge"></span><span class="badge end"></span></div><div class="slide"><a target="_blank">左图 ↗</a><input type="range" min="0" max="100" value="42" aria-label="比较位置"><a target="_blank">右图 ↗</a><small></small><button class="tint">叠图</button>'+(marks?'<button class="show">标点</button>':'')+'</div><p class="note"></p>'
 const get=q=>host.querySelector(q),stage=get('.stage'),slider=get('input'),svg=get('svg')
 if(id==='edges')slider.value=24
 const buttons=(group,dict,change)=>Object.entries(dict).forEach(([k,v])=>{
  const b=document.createElement('button')
  b.textContent=v
  b.dataset.key=k
  b.onclick=()=>{change(k);update()}
  get(group).append(b)
 })
 buttons('.views',views,k=>key=k)
 buttons('.modes',modes,m=>mode=m)
 function split(){
  stage.style.setProperty('--cut',slider.value+'%')
  stage.style.setProperty('--opacity',slider.value/100)
  get('.slide small').textContent=(blend?'左图不透明度 ':'分界 ')+slider.value+'%'
 }
 function update(){
  host.querySelectorAll('.switches button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.key===(b.parentElement.classList.contains('views')?key:mode)))
  const [left,right,title1,title2,w,h]=source(key,mode)
  stage.style.aspectRatio=w+'/'+h
  get('.front').src=left
  get('.back').src=right
  get('.front').alt=views[key]+' · '+title1
  get('.back').alt=views[key]+' · '+title2
  get('.badge').textContent=title1
  get('.end').textContent=title2
  get('.slide a').href=left
  get('.slide a:nth-of-type(2)').href=right
  get('.note').textContent=note(key,mode)
  stage.classList.toggle('blend',blend)
  get('.tint').setAttribute('aria-pressed',blend)
  if(marks){
   get('.show').setAttribute('aria-pressed',visible)
   get('.show').hidden=!marks(key,mode).length
   svg.setAttribute('viewBox','0 0 '+w+' '+h)
   svg.innerHTML=visible?marks(key,mode):''
   svg.style.display=visible?'block':'none'
   stage.classList.toggle('marked',visible&&!get('.show').hidden)
  }
  split()
 }
 get('.tint').onclick=()=>{blend=!blend;update()}
 if(marks)get('.show').onclick=()=>{visible=!visible;update()}
 slider.oninput=split
 function drag(e){const rect=stage.getBoundingClientRect();slider.value=100*(e.clientX-rect.left)/rect.width;split()}
 stage.onpointerdown=e=>{stage.setPointerCapture(e.pointerId);drag(e)}
 stage.onpointermove=e=>{if(stage.hasPointerCapture(e.pointerId))drag(e)}
 update()
}
const wide={EXT_NEAR:'近景',EXT_PULLBACK:'拉远中段',F003:'远景',F032:'东侧斜视',SITE_MATCH:'陆侧俯视'}
const focus={EXT_NEAR:'三道檐口和车库窗带。左右拖动分界，或选叠图调节透明度。',EXT_PULLBACK:'观察东翼悬挑和露台。单独拟合东翼会牺牲远景。',F003:'看左右翼伸出比例、泳池下的留空和海岸线。',F032:'斜看肋板的进深以及右侧崖肩挡住支肋的位置。',SITE_MATCH:'原片使用提亮灰度图，模型为日景。这里只看轮廓和遮挡。'}
const film=k=>k==='SITE_MATCH'?'references/luma/EXT_SITE.jpg':'references/frames/'+k+'.jpg'
const pic=(v,k,t='sun')=>base+v+'/'+t+'/'+k+'.png'
const sets={a:['原片','11'],b:['原片','10'],c:['09','10'],d:['10','11'],e:['11','12'],f:['10','11'],g:['09','10']}
deck('whole',wide,{a:'原片 / 11',b:'原片 / 10',c:'09 / 10',d:'10 / 11',e:'11 / 12',f:'灰模 10 / 11',g:'灰模 09 / 10'},
 (k,m)=>{const [a,b]=sets[m],t=['f','g'].includes(m)?'clay':'sun';return [a==='原片'?film(k):pic(a,k,t),pic(b,k,t),a+(t==='clay'?' 灰模':''),b+(t==='clay'?' 灰模':' 日景'),1920,804]},
 (k,m)=>k+'　'+focus[k]+(m==='c'?' 同光对比中，最大通道变化超过 16 灰阶的像素共 '+data.changes[k].pixels_gt16+' 个，含反射、噪点和降噪差异。':''))
const ribs={RIB:'正面',RIB_SIDE:'放大近景',RIB_BACK:'拉远中段',RIB_ANGLE:'东侧斜视'}
const reg={RIB:['EXT_NEAR',1870,720,1210,670],RIB_SIDE:['EXT_BUTTRESS',2220,798,1400,810],RIB_BACK:['EXT_PULLBACK',1750,630,990,480],RIB_ANGLE:['F032',1900,293,690,405]}
for(const [k,label] of Object.entries(ribs)){
 const n=reg[k][0]
 el('metric').innerHTML+='<div>'+label+'<strong>'+data.feet['10'].mean_abs_y_px[n].toFixed(2)+' → '+data.feet['11'].mean_abs_y_px[n].toFixed(2)+'</strong></div>'
}
function circle(x,y,r,color){return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="none" stroke="'+color+'" stroke-width="2.3"/>'}
deck('legs',ribs,{d:'10 / 11',a:'原片 / 11',b:'原片 / 10'},
 (k,m)=>{const [l,r]=sets[m];return [l==='原片'?base+'film/'+k+'.png':pic(l,k,'detail'),pic(r,k,'detail'),l,r,...reg[k].slice(3)]},
 (k,m)=>reg[k][0]+'　原幅裁切。标点以右图支肋的横坐标为准，金色短线表示原片估读高度，青圈表示右图的可见落点。斜视左端遮挡处未计入。',
 (k,m)=>{const [c,x,y]=reg[k];return data.feet[sets[m][1]].views[c].map(p=>{if(!p.model||!p.film_y)return '';const [a,b]=p.model;return circle(a-x,b-y,7,'#70efd7')+'<path d="M'+(a-x-13)+' '+(p.film_y-y)+'h26" stroke="#ffce75" stroke-width="3"/>'}).join('')})
deck('pitch',{q:'双筒与屋面'},{a:'原角 / 俯角 +5°',b:'原片 / 俯角 +5°'},(k,m)=>[m==='a'?pic('11','SITE_MATCH'):film('SITE_MATCH'),pic('11','SITE_PITCH_05','aux'),m==='a'?'SITE_MATCH':'原片提亮','SITE_PITCH_05',1920,804],()=>'模型几何与焦距保持不变，试验机位只改变俯角。夜间参考与模型日景的颜色不可直接比较。')
const parts={JOIN:[1032,420,'近景双弧接点','EXT_NEAR',1440,485],JOIN_BACK:[731,297,'拉远双弧接点','EXT_PULLBACK',1550,503],LIP:[1700,1080,'金色圆点沿三道檐口下缘标出原片 46 个手选样本。'],WELLS:[1570,921,'筒间屋面与月牙所在的层次，原片经过提亮。'],EAST:[750,483,'拉远中段以檐尖、玻璃、楼板、支承和棕榈台端部为准。'],WEST:[1450,865,'泳池壁下的可见石基，留意右侧连桥下方。']}
deck('edges',{JOIN:'双弧近景',JOIN_BACK:'双弧拉远',LIP:'三道檐口',WELLS:'筒旁',EAST:'东翼',WEST:'泳池'},{j:'原片 / 10'},k=>[base+'film/'+k+'.png',pic('10',k,k.startsWith('JOIN')?'joins':'detail'),'原片局部','10 局部',...parts[k].slice(0,2)],
 k=>{
  const [,,title,cam]=parts[k]
  if(!cam)return title
  const q=data.joins[cam]
  return title+'。点「标点」看窄弧转入大前檐的位置。金圈为原片估读（'+q.film.join('，')+'），青十字为模型（'+q.model.join('，')+'）。坐标按全幅计算。'
 },
 k=>{
  if(k==='LIP')return Object.values(data.eaves).flat().map(([x,y])=>circle(x,y,5,'#ffc970')).join('')
  if(!k.startsWith('JOIN'))return ''
  const [,,,cam,x,y]=parts[k],q=data.joins[cam],i=q.model[0]-x,j=q.model[1]-y
  return circle(q.film[0]-x,q.film[1]-y,15,'#ffca77')+'<path d="M'+(i-8)+' '+j+'h16 M'+i+' '+(j-8)+'v16" stroke="#00d4af" stroke-width="3"/>'
 })
const glass={OUT:'室外看弧窗',IN:'室内看檐底',RAKE:'斜看窗脚'}
deck('glass',glass,{z:'11 / 12'},k=>[pic('11','BAY_'+k,'sample'),pic('12','BAY_'+k,'sample'),'11 原窗带','12 单跨样板',1920,804],k=>'BAY_'+k+'　下方链接可打开同机位的原尺寸局部。')
for(const [k,v] of Object.entries(glass)){const a=data.bay[k];el('crops').innerHTML+='<a target="_blank" href="'+pic('12',k,'bay')+'">'+v+'　'+a.crop.slice(2).join(' × ')+' · '+a.seconds.toFixed(1)+' 秒 ↗</a>'}
for(const [f,v] of [['0702','门扇与拉手'],['0722','侧余量 6.85 厘米'],['0823','回廊净高 2.57 米'],['0901','月牙净高 3.56 米']]){
 const url='previews/junction10/pilot_'+f+'.jpg'
 el('walk').innerHTML+='<a href="'+url+'"><img loading="lazy" src="'+url+'" alt="'+v+'">'+Number(f)+' 帧 · '+v+'</a>'
}
</script></html>"""
(root/'海崖与弧窗.html').write_text(html.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
