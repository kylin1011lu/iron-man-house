"""Create the offline review page. All paths are relative to the project directory."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(file):
    return json.loads((root/file).read_text(encoding='utf8'))
plates={item['id']:item for item in read('references/index.json')['frames']}
now=read('reports/model_check.json')['views']
coast_views=read('reports/model_check_02.json')['views']
before=read('reports/model_check_before.json')['views']
routes=read('reports/routes.json')['routes']
plan=read('reports/route_plan.json')
shots=[]
for name,title,note in [
    ('EXT_NEAR','海侧近景','先看悬挑底部的支撑，再沿泳池看向西翼。屋檐的上翘幅度、主楼玻璃反射、岩壁和山景仍需细化。'),
    ('EXT_PULLBACK','拉远中段','从同一段拉远镜头另取一帧。用 6 个点估算相机，再对照其余 13 个点。卧室窗带与圆翼下缘的偏差较明显。'),
    ('F003','正面远景','用远景检查左右翼的比例和屋顶高度。山脊轮廓、植被层次和岸线还在搭形。'),
    ('F032','斜侧远景','从另一侧看支撑脚的落点和后翼进深。近海视角容易暴露支撑与岩体衔接的偏差。'),
    ('EXT_SITE','陆侧俯视','夜景原片已提亮为灰度图。圆翼和天窗能提供方位线索，车道接点在画外。当前相机角度及后场轮廓待修。'),
    ('F004','海景客厅','核对圆形天窗、沙发弧度和右墙之间的关系。右侧开口、顶面分缝、墙面陈设与逆光仍待处理。'),
    ('LIVING_REVERSE','客厅反打','核对琴台、壁炉、水幕和客厅之间的视线。现有家具以体量和摆位为主。'),
    ('ATRIUM','中庭梯口','楼梯围绕同一座中庭连通三层。当前水幕用透明面暂代，雕塑、栏杆与踏板仍需对照近景。'),
    ('BEDROOM','主卧','先核对海窗、床和窗边休息区。窗框间距、墙体、被褥与陈设仍待细化。'),
    ('GARAGE','工作室','对照显示器、车列、远端坡道口和顶部灯列。四辆车用于判断尺度，工作台纵深、远墙开口和设备密度待修。'),
    ('GARAGE_DOOR','车库梯脚','门框和楼梯在同一空间内。为保证从入口连续走进工作室，梯脚转折及隐蔽空间按可通行尺寸布置。')]:
    ref=plates['STAIRS' if name=='ATRIUM' else name]
    frame='references/'+('luma/EXT_SITE.jpg' if name=='EXT_SITE' else ref['full'])
    assert (root/frame).is_file() and (root/'previews'/(name+'.png')).is_file()
    shots.append(dict(id=name,title=title,note=note,time=ref['time'],ref=frame,measure=now.get(name),coastMeasure=coast_views.get(name),previous=before.get(name,{}).get('median_px')))
trips=[]
for row,title in zip(routes,['正门 → 车库','正门 → 主卧','坡道 → 工作室']):
    n=row['camera']
    assert len(plan['tracks'][n])==row['frames'][1]
    trips.append(dict(id=n,title=title,dist=round(row['distance_m'],1),end=row['frames'][1],rays=row['ray_count'],ok=row['passed'],eye=row['eye_m']))
tracking=read('reports/pullback_check.json')['observations']
initial=read('reports/pullback_check_before.json')['observations']
stats=[dict(frame=k,median=d['median'],prev=initial[k]['median'],maximum=d['maximum'],key=max(d['details'],key=lambda j:d['details'][j]['error'])) for k,d in tracking.items()]
data=json.dumps(dict(stats=stats,shots=shots,trips=trips,plan=plan,nref=len(plates)),ensure_ascii=False,separators=(',',':'))
page=r'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>马里布住宅复刻 · 外景试样和空间白模</title><link rel="icon" href="data:,">
<style>
:root{color-scheme:dark;--fg:#f7f0e5;--soft:#b2bdbb;--ink:#0f191c;--pop:#ffbe80;--line:#334246;--aqua:#87d8ca;--cut:49%}
*{box-sizing:border-box}body{background:var(--ink);margin:0;color:var(--fg);font:15px/1.6 system-ui,"PingFang SC",sans-serif}
main,header,footer{max-width:1510px;width:92%;margin:auto}a{color:var(--aqua);text-decoration:none}a:hover{text-decoration:underline}
header,footer,.row,.tabs,.controls{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}
header{padding:21px 0;border-bottom:1px solid var(--line)}header div,footer div,.tools{display:flex;align-items:center;gap:20px;flex-wrap:wrap}
header a,footer a{font-size:14px}.mon,small,.stamp,output{font:12px/1.4 ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}
.mon{letter-spacing:.15em;font-weight:600;color:var(--pop)}.stamp{color:var(--soft);letter-spacing:.04em}.brand{gap:14px}.brand svg{width:54px}
h1,h2,h3,p{margin:0}h1,h2{font-size:clamp(23px,2.25vw,35px);line-height:1.35;font-weight:560;letter-spacing:.035em}
h1 span,h2 span{font:italic 20px Georgia;color:var(--pop);margin-right:16px}.section{margin:28px 0 20px;align-items:baseline}
button,select{border:1px solid var(--line);background:transparent;border-radius:5px;color:inherit;font:inherit;cursor:pointer;padding:6px 14px;white-space:nowrap}
button:hover,select:hover{border-color:var(--aqua)}button[aria-pressed=true]{color:var(--ink);background:var(--fg);border-color:var(--fg)}
.tabs{justify-content:flex-start;gap:7px;margin-bottom:14px}.tabs button{font-size:14px}.tabs button:nth-child(6){margin-left:10px}
.stage{aspect-ratio:3840/1608;background:#080e0f;overflow:hidden;position:relative;user-select:none;touch-action:pan-y;cursor:ew-resize;border-radius:5px}
.stage img,.stage svg{width:100%;height:100%;position:absolute;inset:0;pointer-events:none}#film{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
.tag{position:absolute;top:14px;left:14px;background:#0b161add;color:#f6f3e9;padding:6px 11px;border-radius:3px;font-size:13px}
#right{left:auto;right:14px}#split{position:absolute;left:var(--cut);inset-block:0;width:2px;background:#fff8e9;transform:translateX(-50%);box-shadow:0 0 8px #0005;pointer-events:none}
#split:before{content:'‹   ›';position:absolute;left:1px;top:50%;transform:translate(-50%,-50%);width:43px;height:43px;line-height:40px;font-size:24px;color:#12252b;background:#fff8e9;border-radius:50%;white-space:pre;text-align:center}
.controls{margin:12px 0 17px}.tools{gap:7px}.tools button{padding:5px 14px;font-size:14px}.tools a{font-size:14px;margin-left:10px}
#range{flex:1;accent-color:var(--pop);cursor:pointer;min-width:100px;margin:0 15px}#markers{accent-color:var(--aqua)}label{color:var(--soft);font-size:14px;cursor:pointer}
.details{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:22px;background:#19272b;border:1px solid #26383d;border-radius:6px;padding:20px 24px;align-items:center}
h3{font-size:18px;font-weight:570}p{color:var(--soft);font-size:15px}.details p{max-width:850px;margin-top:5px}.numbers{display:flex;align-items:center;gap:30px}.numbers b{display:block;font:25px/1.35 Georgia;color:var(--pop)}
.numbers div{font-size:13px;color:var(--soft);white-space:nowrap}.sub{color:var(--soft);font-size:13px;margin-top:12px}.block{margin-top:42px;border-top:1px solid var(--line)}
.trip{display:grid;grid-template-columns:minmax(0,3fr) minmax(235px,1fr);gap:16px}
video{display:block;background:black;aspect-ratio:3840/1608;width:100%;border-radius:6px}
.map{background:#19272b;display:flex;flex-direction:column;align-items:stretch;justify-content:center;border-radius:6px;padding:12px 18px}
#plan{display:block;width:100%;margin:auto;max-height:min(25vw,340px)}output{color:var(--pop);font-size:14px}
.gallery{display:grid;grid-template-columns:1fr 1fr;gap:12px}.gallery a{display:block;position:relative;overflow:hidden}.gallery img{width:100%;display:block;border-radius:5px;aspect-ratio:3840/1608}
footer{border-top:1px solid var(--line);margin-top:38px;padding:22px 0 44px;color:var(--soft);font-size:13px} [hidden]{display:none!important}
@media(max-width:900px){.details,.trip{grid-template-columns:1fr}.numbers{gap:22px;flex-wrap:wrap}#plan{max-height:220px}.tabs button:nth-child(6){margin-left:0}.section{margin-top:22px}.map{padding:12px 20px}}
@media(max-width:600px){body{font-size:14px}header div{gap:13px}header{padding:16px 0}header a{font-size:13px}.tabs button,.tools button{font-size:13px;padding:5px 9px}.tabs{gap:5px}.tag{font-size:11px;top:6px;left:6px;padding:3px 6px}#right{right:6px}#split:before{width:27px;height:27px;font-size:14px;line-height:26px}.details{padding:15px;gap:12px}.details p,p{font-size:14px}.numbers b{font-size:19px}.numbers{gap:15px}.controls{gap:10px}#range{order:-1;flex-basis:100%;margin:2px 0}.tools a{margin-left:0}label{font-size:13px}.gallery{grid-template-columns:1fr}.block{margin-top:26px}.section{gap:6px;margin-bottom:14px}.mon{font-size:11px}.stamp{font-size:11px}footer div{gap:12px}}
#pull.dual{width:min(100%,975px);max-height:76vh;aspect-ratio:960/804;margin:auto;object-fit:contain}
#pull{max-height:76vh} #motionStats{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}#motionStats button{flex:auto;text-align:left;background:#19272b;color:var(--fg);white-space:normal}#motionStats b{color:var(--pop);font-weight:550}#motionStats span{font-size:13px;color:var(--soft)}
</style>
<header><div class="brand"><svg viewBox="0 0 62 30" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M1 12 Q10 8 22 9L29 8Q43 2 60 6 M2 18Q20 13 32 14T60 12 M19 19Q32 22 48 18 M23 20L25 26M30 20L31 29M38 20L38 28M45 19L43 26"/></svg><b class="mon">MALIBU &nbsp; / &nbsp; 2008</b></div>
<div><a href="全屋复核.html">04 全屋复核 ↗</a><a href="东翼对照.html">03 东翼对照 ↗</a><a href="#aerial">运镜 ↓</a><a href="#routes">漫游 ↓</a><a href="references/index.html" id="library">电影图库</a><a href="build/Malibu_01.blend" download>01 白模 ↗</a><a href="build/Malibu_02.blend" download>02 外景 ↗</a></div></header>
<main>
<div class="row section"><h1><span>01</span>原片与 Blender 对照</h1><div class="stamp" id="info"></div></div>
<div class="row" style="margin-bottom:12px"><div class="tools" id="versions"><button id="v2" aria-pressed="true">02 外景试样</button><button id="v1" aria-pressed="false">01 空间白模</button></div><span id="version" class="stamp"></span></div>
<nav class="tabs" id="shots" aria-label="选择参考镜头"></nav>
<div class="stage" id="stage"><img id="model" alt="Blender 白模"><img id="film" alt="原片参考"><svg id="pins" viewBox="0 0 3840 1608" hidden></svg>
<div class="tag" id="left">原片</div><div class="tag" id="right">白模</div><div id="split"></div></div>
<div class="controls"><div class="tools"><button data-pos="100">原片</button><button data-pos="50">分屏</button><button id="single" data-pos="0">试样</button></div>
<input type="range" id="range" min="0" max="100" value="49" aria-label="原片显示比例">
<div class="tools"><label id="option"><input id="markers" type="checkbox"> 定位点</label><a id="full" target="_blank">渲染原图 ↗</a><a id="original" target="_blank">参考帧 ↗</a></div></div>
<div class="details"><div><h3 id="name"></h3><p id="note"></p></div><div id="numbers" class="numbers"></div></div>
<div class="sub" id="method"></div>
<section class="block" id="aerial">
<div class="row section"><h2><span>02</span>从海面拉远</h2><a target="_blank" id="openPull" href="previews/coast/SEA_PULLBACK.mp4">独立播放 ↗</a></div>
<div class="row" style="margin-bottom:14px"><div class="tools"><button id="solo" aria-pressed="true">只看渲染</button><button id="dual" aria-pressed="false">原片同步对照</button></div><span class="stamp" id="position">第 1 帧</span></div>
<video id="pull" controls muted playsinline preload="metadata" poster="previews/coast/EXT_NEAR.png" src="previews/coast/SEA_PULLBACK.mp4" aria-label="海侧拉远的三维相机试拍"></video>
<p class="sub">SEA_PULLBACK　·　160 帧　·　960 × 402　·　23.976 fps　·　Cycles 低采样预览。由近、中、远三帧估算机位和焦距，再跟踪建筑特征修正取景。海水与植被保持静止。同步对照时，上方是原片，下方是 Blender。</p>
<div id="motionStats"></div>
<p class="sub">点击任一帧暂停检查。每帧取 7 个手工标注点，单位为 960 × 402 预览画幅下的像素。箭头两侧是取景修正前后的中位偏差，最大值包含标注误差。<a href="reports/pullback_check.json">查看明细 ↗</a></p>
</section>
<section class="block" id="routes">
<div class="row section"><h2><span>03</span>同一栋房子里的三条路线</h2><div class="stamp">1280 × 536 &nbsp; / &nbsp; 23.976 FPS &nbsp; / &nbsp; WORKBENCH</div></div>
<div class="row"><nav class="tabs" id="trips" aria-label="选择漫游路线"></nav><a target="_blank" id="openMovie">独立播放 ↗</a></div>
<div class="trip"><video id="movie" controls playsinline muted preload="metadata"></video>
<div class="map"><div class="row"><span class="stamp">陆侧 ↑</span><output id="elevation"></output></div>
<svg id="plan" role="img" aria-label="三层叠合俯视图，橙点为当前相机位置" viewBox="-52 -58 95 65"><g id="outline" fill="none" stroke="#637b7e" stroke-width=".3"></g>
<polyline id="line" fill="none" stroke="#8ce4d5" stroke-width=".9" stroke-linejoin="round"/><circle id="dot" r="1.4" fill="#ffbe80" stroke="#0f191c" stroke-width=".45"/></svg>
<div class="row"><span class="stamp">海侧 ↓</span><output id="counter"></output></div></div></div>
<p id="run" class="sub"></p>
<p class="sub">三条路线取自 01 空间白模。预览保留门框和扶手，隐藏薄玻璃以看清动线。平面图叠合各层，标高以客厅地面为零。对已保存的模型做了离散几何抽检，未模拟车辆悬挂和完整碰撞。</p>
</section>
<section class="block"><div class="row section"><h2><span>04</span>换个角度看</h2><div class="stamp">BLENDER &nbsp; / &nbsp; CYCLES</div></div>
<div class="gallery" id="gallery"></div></section>
</main><footer><span>马里布住宅　·　外景试样与空间白模　·　材质与布光仍在试验</span><div><a href="reports/model_check_02.json">机位数据</a><a href="reports/routes_02.json">通行检查</a><a href="README.md">工程说明</a></div></footer>
<script>
const {stats,shots,trips,plan,nref}=__DATA__;
const $=id=>document.getElementById(id);
$('library').textContent='电影图库 · '+nref+' 帧';
function tabs(id,items,choose){
    items.forEach((it,i)=>{const b=document.createElement('button');b.textContent=it.title;b.onclick=()=>choose(i);$(id).appendChild(b)});
}
function mark(id,index){[...$(id).children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)))}
function cut(n){
    n=Math.max(0,Math.min(100,Math.round(n)));$('range').value=n;
    $('stage').style.setProperty('--cut',n+'%');$('left').hidden=n<15;$('right').hidden=n>85;$('split').hidden=n==0||n==100;
    document.querySelectorAll('[data-pos]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.pos===n)))
}
function drag(e){const b=$('stage').getBoundingClientRect();cut(100*(e.clientX-b.left)/b.width)}
$('stage').onpointerdown=e=>{if(e.button!==0)return;$('stage').setPointerCapture(e.pointerId);drag(e)};
$('stage').onpointermove=e=>{if($('stage').hasPointerCapture(e.pointerId))drag(e)};
$('range').oninput=e=>cut(+e.target.value);
document.querySelectorAll('[data-pos]').forEach(b=>b.onclick=()=>cut(+b.dataset.pos));
let mode=true, current=0;
$('v1').onclick=()=>{mode=false;show(current)};
$('v2').onclick=()=>{mode=true;show(current)};
function show(i){
    current=i;
    const coast=mode && i<5;
    $('versions').hidden=i>=5;
    $('v1').setAttribute('aria-pressed',String(!mode));$('v2').setAttribute('aria-pressed',String(mode));
    $('right').textContent=$('single').textContent=coast?'试样':'白模';
    $('model').alt=coast?'外景材质试样':'Blender 白模';
    $('version').textContent=coast?'02　日光与地形研究　/　Cycles':'01　空间与动线研究　/　Cycles';
    mark('shots',i);const s=shots[i],m=coast?s.coastMeasure:s.measure;
    $('model').src=$('full').href='previews/'+(coast?'coast/':'')+s.id+'.png';$('film').src=$('original').href=s.ref;
    $('info').textContent=s.id+'  /  '+s.time+'  /  '+(m?'外景定位':'手动取景');
    $('name').textContent=s.title+(s.id==='EXT_NEAR'||coast&&s.id==='F032'?'　·　3840 × 1608':'');
    $('note').textContent=coast?[
        '用同一个外壳检查白色屋檐、退台玻璃与六道支撑。已加入棕榈、灌丛和岩层。窗带的反射、屋檐曲线和支撑根部仍需对照。',
        '白模与材质版沿用同一机位。用 6 个点求相机位置，对照另外 13 个点。重点看卧室开口和圆翼下缘。',
        '核对山脊缺口与两翼比例。中景的林带及远处住宅为临时构景。海岸起伏、岩体分布与原片仍有明显差距。',
        '对照岩壁的宽高和靠海边缘。崖下礁石、岸边泡沫与远处沙滩已入模。水面仍是静态材质，尚未进行逐帧波浪模拟。',
        '左图是原片的提亮灰度图，右图是白天的体量检查。现有圆翼和后场轮廓仍需修正，车道衔接按通行需求推定。'
    ][i]:s.note;$('option').hidden=!m;$('numbers').hidden=!m;
    $('left').textContent=s.id==='EXT_SITE'?'原片 · 提亮':'原片';
    $('pins').toggleAttribute('hidden',!m||!$('markers').checked);
    if(m){
        $('numbers').innerHTML=[['校正前中位数',s.previous],['当前中位数',m.median_px],['当前最大值',m.max_px]].map(([a,b])=>'<div>'+a+'<b>'+b.toFixed(2)+' <small>px</small></b></div>').join('');
        $('pins').innerHTML=Object.values(m.landmarks).filter(p=>p.role!=='pose').map(p=>'<line x1="'+p.film[0]+'" y1="'+p.film[1]+'" x2="'+p.model[0]+'" y2="'+p.model[1]+'" stroke="#111" stroke-width="5"/><circle cx="'+p.film[0]+'" cy="'+p.film[1]+'" r="20" fill="none" stroke="#fdad4c" stroke-width="7"/><circle cx="'+p.model[0]+'" cy="'+p.model[1]+'" r="10" stroke="#142324" stroke-width="3" fill="#57ffe0"/>').join('');
        $('method').textContent='拖动画面比较。橙圈为原片标注，青点为模型投影。按 3840 × 1608 画幅统计 '+m.count+' 个定位点的距离，未计入轮廓、遮挡、材质或光照差异。';
    }else $('method').textContent='拖动画面比较。这组机位按画面手动布置，用于检查相对位置和透视，暂未标定像素误差。';
}
$('markers').onchange=()=>{$('pins').toggleAttribute('hidden',!$('markers').checked)};
tabs('shots',shots,show);show(0);cut(50);
for(const v of document.querySelectorAll('video')) v.addEventListener('play',()=>{for(const other of document.querySelectorAll('video'))if(other!==v)other.pause()});
const pull=$('pull');
function selectPull(dual){
    let time=pull.currentTime,play=!pull.paused;
    pull.pause();pull.classList.toggle('dual',dual);
    $('solo').setAttribute('aria-pressed',String(!dual));$('dual').setAttribute('aria-pressed',String(dual));
    pull.removeAttribute('poster');
    pull.onloadedmetadata=()=>{pull.currentTime=time;if(play)pull.play()};
    pull.src=$('openPull').href='previews/coast/'+(dual?'SEA_COMPARE':'SEA_PULLBACK')+'.mp4';pull.load();
}
$('solo').onclick=()=>selectPull(false);$('dual').onclick=()=>selectPull(true);
function stamp(){$('position').textContent='第 '+Math.min(160,1+Math.floor(pull.currentTime*24000/1001+.0001))+' / 160 帧'}
pull.ontimeupdate=stamp;pull.onseeked=stamp;pull.onplay=()=>{function loop(){stamp();if(!pull.paused)requestAnimationFrame(loop)}loop()};
const names={lip:'露台前缘',crown:'弧顶',toeM:'中部支撑脚',wing:'悬挑圆翼',pool:'泳池',stair:'外梯',beak:'檐尖'};
for(const m of stats){const b=document.createElement('button');b.innerHTML='第 '+m.frame+' 帧　<b>'+m.prev.toFixed(2)+' → '+m.median.toFixed(2)+' px</b><br><span>最大 '+m.maximum.toFixed(2)+' px · '+names[m.key]+'</span>';b.onclick=()=>{pull.pause();pull.currentTime=(Number(m.frame)-.5)*1001/24000;pull.scrollIntoView({block:'nearest'})};$('motionStats').appendChild(b)}
const points=a=>a.map(p=>p[0]+','+(-p[1])).join(' ');
$('outline').innerHTML=plan.lines.map(a=>'<polyline points="'+points(a)+'"/>').join('');
let active=0;
const movie=$('movie');
function tick(){
    const t=trips[active],a=plan.tracks[t.id],k=Math.min(a.length-1,Math.floor(movie.currentTime*24000/1001+.0001)),p=a[k];
    $('dot').setAttribute('cx',p[0]);$('dot').setAttribute('cy',-p[1]);
    $('counter').textContent=(k+1)+' / '+a.length+' 帧';
    $('elevation').textContent='路径标高 '+(p[2]-t.eye).toFixed(2)+' m';
}
function route(i){
    movie.pause();active=i;const t=trips[i];mark('trips',i);
    movie.src=$('openMovie').href='previews/'+t.id+'.mp4';movie.load();
    $('line').setAttribute('points',points(plan.tracks[t.id]));tick();
    $('run').textContent=t.id+'　·　全程 '+t.dist.toFixed(1)+' 米　·　'+t.end+' 帧　·　'+t.rays.toLocaleString()+' 条射线抽检'+(t.ok?'通过':'发现问题');
}
movie.ontimeupdate=tick;movie.onseeked=tick;movie.onplay=()=>{function run(){tick();if(!movie.paused)requestAnimationFrame(run)}run()};
tabs('trips',trips,route);route(0);
$('gallery').innerHTML=[['AXON','整体俯视'],['DRIVE','入口庭院'],['POOL','泳池露台'],['WATERLINE','下层支撑']].map(([id,name])=>'<a target="_blank" href="previews/coast/'+id+'.png"><img loading="lazy" alt="'+name+'" src="previews/coast/'+id+'.png"><div class="tag">'+name+'</div></a>').join('');
</script></html>'''
(root/'复刻进度.html').write_text(page.replace('__DATA__',data),encoding='utf8')
