"""Build the self-contained local UI for comparing the two roof studies with the film."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = 'previews/revision06'
FILM = 'references/frames'
LUMA = 'references/luma'
STUDY = 'previews/roof-study'

# Each line follows a landmark on the film only. The CSS clips all three images in
# the same coordinates, so an enlarged view does not need resampled source files.
CORE = [
    ('drum', 'M743 159 L743 143 Q872 108 1018 93 Q1024 95 1021 104 L1020 218'),
    ('drum', 'M692 270 L692 222 M825 190 Q869 172 925 162 L928 263'),
    ('drum?', 'M692 222 Q741 204 825 190'),
    ('shelf', 'M131 330 Q220 330 305 323 L550 309 Q778 302 938 285'),
    ('arc', 'M5 482 L31 472 M60 464 L81 459 M107 454 L153 442'),
    ('arc?', 'M31 472 L60 464 M81 459 L107 454 M153 442 Q180 434 207 412'),
    ('arc', 'M207 412 Q202 439 224 441 C381 454 696 396 933 388 Q1103 382 1361 398'),
    ('arc', 'M925 254 Q1041 269 1082 288 Q1088 296 999 311 Q1046 338 878 345 Q540 351 278 401'),
    ('arc?', 'M923 251 Q884 242 855 221'),
]
SIDE = [
    ('drum', 'M578 151 L580 124 Q631 120 684 114 Q693 115 691 126 L691 171'),
    ('drum', 'M722 123 L723 107 Q764 95 858 81 L861 148'),
    ('shelf', 'M267 198 Q373 193 501 183 Q676 165 686 174'),
    ('arc', 'M250 242 Q319 215 488 208 Q565 207 651 205 C811 209 897 191 961 191'),
    ('arc', 'M690 155 Q737 158 760 168 Q694 183 684 193 Q655 199 588 201'),
    ('arc?', 'M691 154 Q714 147 750 149'),
]
TERRACE = [
    ('shelf', 'M6 454 Q260 460 432 469 M616 469 Q900 475 1451 437'),
    ('arc', 'M415 697 Q455 685 493 671 M536 661 Q555 656 574 651 M603 645 Q670 628 758 602'),
    ('arc?', 'M493 671 L536 661 M574 651 L603 645'),
    ('arc', 'M758 602 Q753 637 785 647 Q838 660 954 656 Q1114 650 1430 619')
]
SITE = [
    ('drum', 'M439 280 C441 267 491 270 492 289 C493 304 445 300 439 280 Z M439 280 L434 303'),
    ('drum', 'M429 342 C435 324 491 334 492 354 C490 375 428 365 429 342 Z M429 342 L426 397'),
    ('arc', 'M315 347 Q274 331 278 299 Q283 276 322 260 M324 249 C340 190 487 148 577 244'),
    ('arc?', 'M406 351 Q460 316 513 311 Q596 308 634 294')
]
OVERHEAD = [
    ('drum', 'M549 392 C561 333 680 375 659 425 C646 478 542 439 549 392 Z'),
    ('drum', 'M791 532 C815 467 967 519 940 595 C908 666 767 600 791 532 Z M789 536 Q756 597 784 628'),
    ('arc', 'M498 150 Q433 191 415 312 M789 133 Q712 240 687 381'),
    ('arc?', 'M689 381 Q677 472 737 520')
]
NIGHT = [
    ('drum', 'M419 346 L419 212 M450 193 L504 184 M684 163 Q799 142 818 149 L825 304'),
    ('drum?', 'M504 184 Q580 167 684 163'),
    ('arc', 'M25 490 Q250 409 408 346'),
]
TERRACE_NOTE = '窄弧从一层花池旁抬起，接到宽檐的圆头。沿宽檐往右看，先下兜再上扬。窄弧下方用深色墙封住，露台到这里为止，不能沿它走上屋顶。'
SITE_NOTE = '从陆侧看，两座圆筒前后错开，近处的筒身遮住入口上方一角。原片为提亮的夜景，模型为日景。'


def item(key, name, stamp, film, box, paths, text, *, focus=None, units=None, offset=None):
    return dict(id=key, name=name, stamp=stamp, film=film, box=box, paths=paths, text=text,
                focus=focus, units=units or box[-2:], offset=offset or [0, 0])


def collect():
    frames = json.loads((ROOT / 'references/index.json').read_text('utf8'))['frames']
    times = {f['id']: f['time'] for f in frames}
    full = [0, 0, 3840, 1608]
    terrace = item('EXT_BUTTRESS', '露台双弧', times['EXT_BUTTRESS'], f'{FILM}/EXT_BUTTRESS.jpg',
                   [1280, 120, 1460, 858], TERRACE, TERRACE_NOTE, focus=[186, 290, 1274, 530])
    site = item('EXT_SITE', '陆侧俯视', times['EXT_SITE'], f'{LUMA}/EXT_SITE.jpg', full,
                SITE, SITE_NOTE, units=[1280, 536], focus=[234, 350, 2892, 1236])
    views = [
        dict(terrace, text=TERRACE_NOTE+' 05 与 06 沿用同一台按原片地标估算的相机。'),
        item('core', '海侧屋面', times['EXT_NEAR'], 'previews/audit/film/core.png',
             [0, 0, 1700, 1080], CORE, '近筒遮住后方高筒的一部分。青绿线沿大顶内弧回转，粉色薄檐在近筒下方收住，两道檐口之间仍露出一条暗窗。',
             focus=[0, 24, 1700, 612]),
        item('F032', '斜侧双筒', times['F032'], f'{FILM}/F032.jpg', [1700, 110, 1100, 320],
             SIDE, '斜侧能分开看两座圆筒。沿两筒之间的亮面向右追，它绕过近筒、接入前方大顶。中间薄檐从左侧伸出，止于近筒脚边。'),
        item('EXT_NEAR', '海侧全景', times['EXT_NEAR'], f'{FILM}/EXT_NEAR.jpg', full,
             CORE + [('arc', 'M-146 505 Q-75 479 -6 464')],
             '从左侧花池追到客厅玻璃上方，注意窄弧与宽檐的交接。两座圆筒立在其后。', offset=[1670, 265]),
        site,
        dict(site, id='EXT_SITE_fixed', name='原俯视机位',
             text='保留早期工程的俯视相机，核对两座圆筒的相对位置及其露出量。与「陆侧俯视」相比，建筑的朝向在画面中会发生变化。')
    ]
    for v in views:
        key = v['id']
        v['prev'] = f'{STUDY}/05-{key}.png' if key in ('F032','EXT_BUTTRESS') else f'previews/revision05/{key}.png'
        v['latest'] = f'{REV}/{key}.png'
    refs = [
        terrace,
        item('OVERHEAD', '两筒之间', '01:04:31.326', f'{STUDY}/overhead-010431326.jpg',
             [2360, 438, 1430, 900], OVERHEAD,
             '换到接近俯视的角度，可见两圈窗框、伸向屋面深处的弧形边缘，以及另一侧的三条短窗。'),
        item('ROOF_NIGHT', '斜切筒口', times['ROOF_NIGHT'], f'{LUMA}/ROOF_NIGHT.jpg',
             full, NIGHT, '从屋面高度看，圆窗下方有一整段弧形立壁。左侧的横窗带逐渐收窄，与筒身相接。', units=[1280, 536]),
        site,
    ]
    edge = json.loads((ROOT/'reports/edge_06.json').read_text('utf8'))['both']
    return dict(views=views, refs=refs, edge=edge, model=[
        dict(name='双弧交接', path=f'{REV}/CURVES.png'),
        dict(name='屋面俯视', path=f'{REV}/PLAN.png')
    ], blend='build/Malibu_06.blend')


PAGE = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>06 · 屋面与双弧 — 马里布住宅</title>
<link rel="icon" href="data:,">
<style>
:root{color-scheme:dark;--bg:#10191c;--paper:#f4eee3;--text:#becac9;--mint:#96dbce;--amber:#f7c08e;--line:#304045;--drum:#ff9c43;--arc:#57f0ca;--shelf:#ff84be}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--paper);font:15px/1.55 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
header,main,footer{width:95%;max-width:1860px;margin:auto}
a{color:var(--mint);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:4px}
h1,h2,h3,p,figure{margin:0}h1,h2,h3{line-height:1.4;font-weight:580}
h1{font-size:clamp(22px,2vw,30px)}h1 span{color:var(--amber);font:italic 24px Georgia,serif;margin-right:12px}
h2{font-size:20px}p,small,.help{color:var(--text)}
button{font:inherit;color:inherit;background:transparent;border:1px solid var(--line);padding:5px 13px;border-radius:5px;cursor:pointer}
button:hover{border-color:var(--mint)}
button[aria-pressed=true]{color:var(--bg);border-color:var(--mint);background:var(--mint);font-weight:600}
button:focus-visible,a:focus-visible,#stage:focus-within{outline:2px solid var(--amber);outline-offset:3px}
.row,nav,.brand,.group,.legend{display:flex;flex-wrap:wrap;align-items:center;gap:9px}
.row{justify-content:space-between}
header,footer{padding:14px 0;border-bottom:1px solid var(--line);font-size:14px}
nav{gap:19px}.brand{gap:15px}.brand svg{width:54px}
.brand,.stamp{font:12px/1.6 ui-monospace,Menlo,monospace;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.brand{color:var(--amber);font-weight:650;letter-spacing:.16em}
.intro{margin:17px 0 12px}#shots,#pairs{gap:6px;font-size:14px}
#focus{padding:0 0 13px;border-bottom:1px solid var(--line);font-size:14px}#focus p{max-width:1100px}
.stamp{color:var(--text)}#controls{margin:12px 0;font-size:14px}
#controls button{padding:5px 12px}.help,.legend{font-size:13px}
#trace,#showLines{border-color:#6c5846;color:var(--amber)}
#trace[aria-pressed=true],#showLines[aria-pressed=true]{background:var(--amber);color:var(--bg);border-color:var(--amber)}
.legend{column-gap:19px;margin:10px 0 12px;color:var(--text)}
.legend span{display:inline-flex;align-items:center;gap:7px}
.legend i{width:23px;height:0;border-top:2px solid}.legend .dash{border-top-style:dashed}
.drum{color:var(--drum)}.arc{color:var(--arc)}.shelf{color:var(--shelf)}
#board,.duo{display:grid;gap:12px;grid-template-columns:repeat(3,minmax(0,1fr))}
#board{margin-top:15px}
.duo{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 15px}
figure a{display:block;color:var(--paper)}
.caption{display:flex;align-items:center;gap:8px;font-weight:560;margin-bottom:6px;font-size:15px}
.caption::after{content:'↗';color:var(--mint);margin-left:auto}
.tile,#stage{position:relative;overflow:hidden;border-radius:5px;background:#0a1214}
.tile img,.pane,.lines{display:block;position:absolute;inset:0;width:100%;height:100%}
.lines{pointer-events:none;fill:none;stroke-linecap:round;stroke-linejoin:round}
.lines path{stroke:currentColor;stroke-width:2;vector-effect:non-scaling-stroke}
.lines .edge{stroke:#102225a6;stroke-width:3.9}
.lines .dash{stroke-dasharray:5 6}
#stage{--cut:50%;isolation:isolate;user-select:none;margin:auto;max-width:100%;width:min(100%,calc(72vh * var(--ratio)));aspect-ratio:var(--ratio)}
#front{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#stage.read #front{clip-path:none}
#split{position:absolute;left:var(--cut);width:2px;inset-block:0;background:#fff;transform:translateX(-50%);box-shadow:0 0 4px #10191c66}
#split:after{content:'‹  ›';white-space:pre;background:var(--paper);color:var(--bg);position:absolute;top:50%;left:1px;transform:translate(-50%,-50%);width:38px;height:38px;line-height:35px;text-align:center;border-radius:50%;font-size:23px;box-shadow:0 1px 6px #0003}
#range{position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;cursor:ew-resize;touch-action:pan-y;appearance:none;-webkit-appearance:none}
#range::-webkit-slider-thumb{appearance:none;-webkit-appearance:none;width:1px;height:1px}
#range::-moz-range-thumb{border:0;width:1px;height:1px}
.tag{position:absolute;top:11px;left:11px;background:#0c171cef;color:white;font-size:13px;padding:4px 10px;border-radius:3px}
#right{right:11px;left:auto}
section{margin-top:24px;padding-top:18px;border-top:1px solid var(--line);scroll-margin:6px}
section p{font-size:14px;margin:6px 0 13px}
figure p{margin-bottom:0}#modelViews img{width:100%;display:block;border-radius:5px}
footer{border-top:1px solid var(--line);border-bottom:none;margin-top:24px;padding:18px 0 35px;color:var(--text);font-size:13px}
[hidden],#reading.off .lines{display:none!important}
@media(max-width:850px){
#board{gap:7px}.help{display:none}.duo{grid-template-columns:1fr}.caption{font-size:14px}
}
@media(max-width:680px){
body{font-size:14px}header{padding:12px 0}nav{gap:8px 13px;font-size:13px}
.brand svg{width:44px}.intro{margin:12px 0}.intro h1{width:100%}
#shots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));width:100%}
#shots button,#controls button{font-size:13px;padding:5px 7px}
#board{gap:4px}.caption{font-size:13px;margin-bottom:4px;gap:5px}
#board .caption::after{display:none}#focus{gap:5px}#focus p{font-size:13px}.stamp{font-size:11px}
#split:after{width:26px;height:26px;line-height:23px;font-size:16px}
.tag{font-size:11px;top:4px;left:5px;padding:2px 6px}#right{right:5px}
section{margin-top:18px;padding-top:14px}h2{font-size:18px}
.legend{font-size:12px;gap:6px 11px}.legend i{width:17px}
.lines path{stroke-width:1.4}.lines .edge{stroke-width:2.7}
}
</style>
</head>
<body>
<header class="row" id="top">
<div class="brand"><svg viewBox="0 0 66 32" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
<path d="M2 11 Q14 8 28 10 L43 4 43 8 64 8 M4 16 Q23 15 41 10 L62 15 M17 17 Q33 22 52 16 M20 18 L22 25 M26 19 L27 28 M32 19 L32 30 M38 19 L37 30 M44 18 L42 28 M50 17 L47 25"/></svg>
MALIBU　/　2008</div>
<nav aria-label="页面导航"><a href="#reading">原片判读</a><a href="#modelViews">模型补充视角</a><a id="blend" download>06 工程 ↓</a><a href="楼梯与屋面.html">05 版 ↗</a></nav>
</header>
<main>
<div class="row intro"><h1><span>06</span>屋面与双弧</h1><nav id="shots" aria-label="选择视角"></nav></div>
<div id="focus" class="row" aria-live="polite"><p id="note"></p><span class="stamp" id="stamp"></span></div>
<div class="row" id="controls">
<div class="group" id="pairs">
<button id="v06">原片 / 06</button><button id="v05">原片 / 05</button><button id="v56">05 / 06</button>
</div>
<div class="group"><span class="help" id="tip">拖动分隔线，双击居中</span><button id="zoom"></button><button id="trace" aria-pressed="false">原片判读线</button></div>
</div>
<div class="legend" id="legend" hidden>
<span><i class="arc"></i>双弧与连接带</span><span><i class="drum"></i>圆筒</span><span><i class="shelf"></i>中间薄檐</span>
<span><i></i>可见轮廓</span><span><i class="dash"></i>推定连接</span>
</div>
<div id="stage">
<div class="pane" id="back"></div><div class="pane" id="front"></div>
<div id="split"></div><span class="tag" id="left"></span><span class="tag" id="right"></span>
<input type="range" min="0" max="100" step="0.1" value="50" id="range" aria-label="调整分屏位置">
</div>
<div id="board" aria-label="原片及两版大图"></div>
<section id="reading">
<div class="row"><h2>四个角度看交接处</h2><button id="showLines" aria-pressed="true">隐藏判读线</button></div>
<p>从露台开始，顺着两道弧线看到海侧大顶，再回到两筒之间。中间另有一层薄檐，檐下能看到收窄的窗带。实线标出可辨认的轮廓，虚线表示被遮挡处的推测走向。</p>
<div id="references" class="duo"></div>
</section>
<section id="modelViews">
<div class="row"><h2>06 模型补充视角</h2><small>无对应电影机位</small></div>
<p>窄弧在一层露台收住，弧下以深色墙面封合。俯视可检查两筒之间的屋面怎样绕出，并向海侧大顶展开。</p>
<p>按原幅宽 3840 像素折算，斜侧两筒中心的水平间距在原片中估计约 156 像素，06 版约 152 像素。陆侧俯视仍有偏差，两圆心纵向间距约 164 像素，比原片估值小约 27 像素。<a href="reports/roof_06.json">查看模型测量 ↗</a></p>
<p><span id="edgeReport"></span> <a href="reports/edge_06.json">查看双弧采样 ↗</a></p>
<div class="duo" id="modelGrid"></div>
</section>
</main>
<footer class="row"><span>马里布住宅　·　屋面研究　·　点击单图查看完整大图</span><a href="#top">返回机位 ↑</a></footer>
<script>
const {views,refs,model,blend,edge}=__DATA__;
const $=id=>document.getElementById(id);
const svgNS='http://www.w3.org/2000/svg';
const labels={film:'电影原片',prev:'05 版',latest:'06 版'};
const modes={v06:['film','latest'],v05:['film','prev'],v56:['prev','latest']};
function el(name,parent,cls='',text=''){
  const node=document.createElement(name);
  if(cls)node.className=cls;
  if(text)node.textContent=text;
  parent.append(node);return node;
}
function link(parent,path,name,stamp){
  const fig=el('figure',parent);
  const a=el('a',fig);a.href=path;a.target='_blank';a.rel='noopener';
  const line=el('div',a,'caption',name);
  if(stamp)el('span',line,'stamp',stamp);
  return a;
}
function lines(parent,v,view){
  const svg=document.createElementNS(svgNS,'svg');
  svg.classList.add('lines');svg.setAttribute('aria-hidden','true');
  const [x,y,w,h]=view, [,,bw,bh]=v.box;
  const sx=v.units[0]/bw,sy=v.units[1]/bh;
  svg.setAttribute('viewBox',[x*sx-v.offset[0],y*sy-v.offset[1],w*sx,h*sy].join(' '));
  svg.setAttribute('preserveAspectRatio','none');
  for(const [key,d] of v.paths){
    const path=document.createElementNS(svgNS,'path');
    path.setAttribute('d',d);path.classList.add(key.replace('?',''));
    if(key.endsWith('?'))path.classList.add('dash');
    const edge=path.cloneNode();edge.classList.add('edge');
    svg.append(edge,path);
  }
  parent.append(svg);
}
// The film may be a full source frame while both renders already use a local crop.
function paint(parent,v,key,enlarge=false,mark=false){
  const [ox,oy,bw,bh]=v.box;
  const view=enlarge && v.focus ? v.focus:[0,0,bw,bh];
  const [x,y,w,h]=view;
  const original=key==='film' && v.id!=='core';
  parent.replaceChildren();
  const img=el('img',parent);
  img.src=v[key];img.alt=v.name+' · '+labels[key];
  img.style.cssText='position:absolute;width:'+100*(original?3840:bw)/w+'%;height:'+100*(original?1608:bh)/h+'%;left:'+(-100*(x+(original?ox:0))/w)+'%;top:'+(-100*(y+(original?oy:0))/h)+'%';
  if(mark)lines(parent,v,view);
  return w/h;
}
function tile(parent,v,key,reference=false){
  const a=link(parent,v[key],reference?v.name:labels[key],reference?v.stamp:'');
  const frame=el('div',a,'tile');
  frame.style.aspectRatio=paint(frame,v,key,false,reference);
  if(reference)el('p',a.parentNode,'',v.text);
}
let shot,mode='v06',trace=false,zoom=true;
function cut(){
  const n=Number($('range').value);
  $('stage').style.setProperty('--cut',n+'%');
  $('left').hidden=trace||n<16;$('right').hidden=trace||n>84;
}
function compare(){
  const [a,b]=modes[mode];
  $('stage').classList.toggle('read',trace);
  const ratio=paint($('front'),shot,trace?'film':a,zoom,trace);
  $('stage').style.setProperty('--ratio',ratio);
  paint($('back'),shot,b,zoom);
  $('back').hidden=$('split').hidden=$('range').hidden=$('tip').hidden=trace;
  $('left').textContent=labels[a];$('right').textContent=labels[b];
  $('legend').hidden=!trace;
  $('trace').textContent=trace?'返回对照':'原片判读线';
  $('trace').setAttribute('aria-pressed',String(trace));
  $('zoom').hidden=!shot.focus;
  $('zoom').textContent=zoom?'完整画面':'局部放大';
  for(const btn of $('pairs').children)btn.setAttribute('aria-pressed',String(!trace && btn.id===mode));
  cut();
}
function choose(v){
  shot=v;zoom=true;
  for(const btn of $('shots').children)btn.setAttribute('aria-pressed',String(btn.dataset.view===v.id));
  $('note').textContent=v.text;
  $('stamp').textContent=(v.id==='core'?'EXT_NEAR':v.id.replace('_fixed',''))+'  /  '+v.stamp;
  $('board').replaceChildren();
  for(const key of Object.keys(labels))tile($('board'),v,key);
  compare();
}
for(const v of views){
  const btn=el('button',$('shots'),'',v.name);btn.dataset.view=v.id;
  btn.onclick=()=>choose(v);
}
for(const btn of $('pairs').children)btn.onclick=()=>{trace=false;mode=btn.id;compare()};
$('range').oninput=cut;
$('range').ondblclick=()=>{$('range').value=50;cut()};
$('trace').onclick=()=>{trace=!trace;compare()};
$('zoom').onclick=()=>{zoom=!zoom;compare()};
$('blend').href=blend;
$('edgeReport').textContent='露台近景按原片分辨率核对。两段弧线下缘共取 '+edge.count+' 个可见点，纵向平均绝对偏差 '+edge.mean_abs_px+' 像素，最大 '+edge.max_abs_px+' 像素。只统计这个镜头中参与造型的轮廓点，树干挡住的部分未计入。';
const legend=$('legend').cloneNode(true);legend.removeAttribute('id');legend.hidden=false;
$('references').before(legend);
for(const v of refs)tile($('references'),v,'film',true);
$('showLines').onclick=()=>{
  const off=$('reading').classList.toggle('off');
  $('showLines').setAttribute('aria-pressed',String(!off));
  $('showLines').textContent=off?'显示判读线':'隐藏判读线';
  legend.hidden=off;
};
for(const m of model){
  const img=el('img',link($('modelGrid'),m.path,m.name));
  img.src=m.path;img.alt=m.name;
}
choose(views.find(v=>v.id===location.hash.slice(1))||views[0]);
</script>
</body>
</html>'''


if __name__ == '__main__':
    data=collect()
    files={v['film'] for v in data['views']+data['refs']}
    files.update(v[key] for v in data['views'] for key in ('prev','latest'))
    files.update(v['path'] for v in data['model'])
    files.add(data['blend'])
    pending=[p for p in sorted(files) if not (ROOT / p).is_file()]
    if pending:
        print('Pending:',pending)
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    (ROOT/'屋面与双弧.html').write_text(PAGE.replace('__DATA__',payload).replace('<nav aria-label="页面导航">','<nav aria-label="页面导航"><a href="双筒与月牙.html">07 双筒与月牙 ↗</a>'),encoding='utf8')
    print('Views:',len(data['views']),'References:',len(data['refs']),'Models:',len(data['model']))
