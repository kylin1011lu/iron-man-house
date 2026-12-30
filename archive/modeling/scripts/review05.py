"""Build the local 05 inspection page. Run again when new renders are ready."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = 'previews/revision05'
REPORT = 'reports/flight_05.json'


def measurements():
    flight = json.loads((ROOT / REPORT).read_text('utf8'))
    roof = json.loads((ROOT / 'reports/roof_05.json').read_text('utf8'))
    routes = [json.loads((ROOT / f'reports/routes_{v}.json').read_text('utf8')) for v in ('04', '05')]
    sites = [roof[v]['cameras']['EXT_SITE'] for v in ('04', '05')]
    hits = [cam['skylights']['Lounge oculus']['line_of_sight'] for cam in sites]
    shifted = roof['05']['cameras']['SITE_MATCH']['lounge_minus_atrium_px'][0]
    rays = sum(r['ray_count'] for r in routes[1]['routes'])
    return [
        ('中庭楼梯', '两段绕行', f"{flight['HIGH']['count']} 对踏板上下对齐",
         f"两跑同向上升。对应踏板中心在平面上的最大偏差为 {flight['max_plan_difference_m']*1000:g} mm。"),
        ('前方天窗可见性', *[f"{h['first_hit_skylight']} / {h['samples']}" for h in hits],
         '固定 04 俯视机位，统计首先碰到天窗玻璃、窗框或内沿的视线。'),
        ('两天窗中心水平间距', *[f"{abs(s['lounge_minus_atrium_px'][0]):.2f} px" for s in sites],
         f'两栏沿用 04 机位，均按 3840 像素宽计算。换到 05 新机位后，间距为 {abs(shifted):.2f} px。'),
        ('通行路线', *[f"{len(r['routes'])} 条通过" if r['passed'] else '需复查' for r in routes],
         f'05 在车库门打开时，沿两条步行路线和一条车道采样了 {rays:,} 条射线。'),
    ]

# Key in revision05, title, camera cue, item to inspect.
VIEWS = [
    ('STAIRS', '中庭楼梯', '水幕后方的上行梯',
     '上楼的独立踏板从右向左升起，左下角的扶手通向车库。新机位压低了室内亮度，顶端踏板的入画位置和水幕透光仍有差异。'),
    ('GARAGE_DOOR', '车库梯脚', '门框、梯脚与白石带',
     '05 对照画面关闭玻璃门，实际通行时打开。先对齐门框竖梃，再看踏步外缘和靠墙扶手。'),
    ('LIVING_REVERSE', '客厅反打', '从客厅看楼梯',
     '水幕背后的踏板方向已调整。中间隔墙仍遮住部分楼梯，琴台和短阶还处于白模阶段。'),
    ('EXT_SITE', '陆侧俯视', '天窗与入口内弧',
     '原片夜景已提亮。两孔在原机位都可见，换到新机位才近乎竖排。05 为日景，入口内弧的深度和右端收口仍有差异。'),
    ('core', '主楼屋面', '屋脊、弧面与挑檐',
     '左端挑檐改为圆角回收，抬起前后两道弧脊。请沿中间暗槽看两层的交叠，右侧檐肩还偏平。'),
    ('EXT_NEAR', '海侧近景', '整栋的屋面轮廓',
     '从主楼前檐向两翼检查高差与留空。结合陆侧俯视，区分前后屋面重叠和真实的屋脊起伏。'),
]
FIXED = {'STAIRS': 'ATRIUM_fixed', 'GARAGE_DOOR': 'GARAGE_DOOR_fixed', 'EXT_SITE': 'EXT_SITE_fixed'}


def available(path):
    """Unfinished renders get placeholders instead of broken local image links."""
    if not path:
        return None
    file = ROOT / path
    if not file.is_file() or not file.stat().st_size:
        return None
    if file.suffix == '.png':
        with file.open('rb') as stream:
            if file.stat().st_size < 24:
                return None
            stream.seek(-8, 2)
            if stream.read(4) != b'IEND':
                return None
    return path


def collect():
    source = ROOT / 'references/index.json'
    times = {f['id']: f['time'] for f in json.loads(source.read_text('utf8'))['frames']} if source.is_file() else {}
    views = []
    for key, name, cue, note in VIEWS:
        frame = 'EXT_NEAR' if key == 'core' else key
        film = {'core': 'previews/audit/film/core.png', 'EXT_SITE': 'references/luma/EXT_SITE.jpg'}.get(
            key, f'references/frames/{frame}.jpg')
        old = 'ATRIUM' if key == 'STAIRS' else key
        views.append(dict(
            id=key, name=name, cue=cue, note=note, stamp=frame+'  /  '+times.get(frame, ''),
            film=available(film), prev=available(f'previews/audit/04/{old}.png'),
            latest=available(f'{REV}/{key}.png'), moved=key in FIXED,
            fixed=available(f'{REV}/{FIXED[key]}.png') if key in FIXED else None,
            aspect='1700/1080' if key == 'core' else '3840/1608'))
    return dict(views=views, blend=available('build/Malibu_05.blend'),
                drawings={k: available(f'{REV}/{k}.png') for k in ('SECTION','PLAN','CUTAWAY','FLOATING_DETAIL','ATRIUM_fixed')},
                measurements=measurements(), report=available(REPORT))


PAGE = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>05 · 楼梯与屋面 — 马里布住宅</title>
<link rel="icon" href="data:,">
<style>
:root{color-scheme:dark;--bg:#10191c;--paper:#f4eee3;--text:#becac9;--mint:#96dbce;--amber:#f7c08e;--line:#304045;--well:#19272b;--aspect:3840/1608}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--paper);font:15px/1.6 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
header,main,footer{width:95%;max-width:1860px;margin:auto}
a{color:var(--mint);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:4px}
h1,h2,h3,p{margin:0}h1,h2,h3{line-height:1.4;font-weight:580}
h1{font-size:clamp(22px,2vw,30px)}h1 span{color:var(--amber);font:italic 24px Georgia,serif;margin-right:12px}
h2{font-size:20px}h3{font-size:16px}p,small{color:var(--text)}
button{font:inherit;color:inherit;background:transparent;border:1px solid var(--line);padding:5px 13px;border-radius:5px;cursor:pointer}
button:hover:not(:disabled){border-color:var(--mint)}button:disabled{color:#829295;cursor:default}
button[aria-pressed=true]{color:var(--bg);border-color:var(--mint);background:var(--mint);font-weight:600}
button:focus-visible,a:focus-visible,#stage:focus-within{outline:2px solid var(--amber);outline-offset:3px}
.row,nav,.brand,.group{display:flex;flex-wrap:wrap;align-items:center;gap:9px}
.row{justify-content:space-between}
header,footer{padding:14px 0;border-bottom:1px solid var(--line);font-size:14px}
nav{gap:19px}.brand{gap:15px}.brand svg{width:54px}
.brand,#stamp{font:12px/1.6 ui-monospace,Menlo,monospace;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.brand{color:var(--amber);font-weight:650;letter-spacing:.16em}
.intro{margin:18px 0 13px}#shots,#pairs{gap:6px;font-size:14px}
#board{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
figure{margin:0}figure a{display:block;color:var(--paper)}
figure a[href]:hover .tile{outline:2px solid var(--mint)}
.caption{display:flex;align-items:center;gap:8px;font-weight:560;margin-bottom:7px}
.caption small{color:var(--text);font-size:13px;font-weight:450}
a[href] .caption:after{content:'↗';color:var(--mint);margin-left:auto}
.tile,#stage{aspect-ratio:var(--aspect);position:relative;overflow:hidden;border-radius:5px;background:#091114}
.tile{display:grid;place-items:center;color:var(--text)}
.tile img,#stage img{display:block;position:absolute;width:100%;height:100%;inset:0;object-fit:contain}
#focus{padding:12px 0;border-bottom:1px solid var(--line);font-size:14px}
#focus p b{font-weight:570;color:var(--amber);margin-right:12px}#stamp{color:var(--text);white-space:pre-wrap}
#controls{margin:12px 0 10px;font-size:14px}
#controls button{padding:4px 12px}
.help{font-size:13px;color:var(--text)}
#fixed{color:var(--mint);border-color:#446564;background:none;font-weight:500}
#fixed:disabled{color:var(--text);border-color:var(--line)}
#stage{--cut:50%;isolation:isolate;user-select:none;width:min(100%,calc(84vh * var(--aspect)));margin:auto}
#film{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#split{position:absolute;left:var(--cut);width:2px;inset-block:0;background:#fff;transform:translateX(-50%);box-shadow:0 0 4px #10191c66}
#split:after{content:'‹  ›';white-space:pre;background:var(--paper);color:var(--bg);position:absolute;top:50%;left:1px;transform:translate(-50%,-50%);width:40px;height:40px;line-height:37px;text-align:center;border-radius:50%;font-size:23px;box-shadow:0 1px 6px #0003}
#range{position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;cursor:ew-resize;touch-action:pan-y;appearance:none;-webkit-appearance:none}
#range::-webkit-slider-thumb{appearance:none;-webkit-appearance:none;width:1px;height:1px}
#range::-moz-range-thumb{border:0;width:1px;height:1px}
.tag{position:absolute;top:11px;left:11px;background:#0c171cef;color:#fff;font-size:13px;padding:4px 10px;border-radius:3px}
#right{right:11px;left:auto}
section{margin-top:25px;padding-top:18px;border-top:1px solid var(--line);scroll-margin:6px}
section p{font-size:14px;margin:8px 0 12px}
#plans,#isolate{display:grid;grid-template-columns:1fr 1fr;align-items:start;gap:12px}
#angles{display:grid;gap:12px}
#drawings .tile{aspect-ratio:auto}#drawings .tile.pending{aspect-ratio:2/1}
#drawings img{position:static;height:auto}
#geometry{font-size:14px}
table{border-collapse:collapse;text-align:left;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:10px 14px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
th{font-weight:550;background:var(--well)}td{color:var(--text)}td:nth-child(3){color:var(--mint)}
footer{border-top:1px solid var(--line);border-bottom:none;margin-top:24px;padding:18px 0 35px;color:var(--text);font-size:13px}
[hidden]{display:none!important}
@media(max-width:820px){
#board{gap:6px}.help{display:none}#plans,#isolate{grid-template-columns:1fr}.caption small{font-size:12px}
}
@media(max-width:680px){
body{font-size:14px}header{padding:12px 0}nav{gap:8px 13px;font-size:13px}
.brand svg{width:44px}.intro{margin:12px 0}.intro h1{width:100%}
#shots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));width:100%}
#shots button,#controls button{font-size:13px;padding:6px}
#board{gap:4px}.tile{font-size:12px}.caption{font-size:13px;margin-bottom:4px;gap:3px}
#board .caption small{font-size:11px}#board .caption:after{display:none}
#focus{gap:5px}#focus p{font-size:13px}#stamp{font-size:11px}
#split:after{width:28px;height:28px;line-height:26px;font-size:16px}
.tag{font-size:11px;top:6px;left:6px;padding:3px 6px}#right{right:6px}
section{margin-top:18px;padding-top:14px}th,td{padding:7px 5px;font-size:12px}
h2{font-size:18px}
}
</style>
</head>
<body>
<header class="row" id="top">
<div class="brand"><svg viewBox="0 0 66 32" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
<path d="M2 11 Q14 8 28 10 L43 4 43 8 64 8 M4 16 Q23 15 41 10 L62 15 M17 17 Q33 22 52 16 M20 18 L22 25 M26 19 L27 28 M32 19 L32 30 M38 19 L37 30 M44 18 L42 28 M50 17 L47 25"/></svg>
MALIBU　/　2008</div>
<nav aria-label="页面导航"><a href="屋面与双弧.html">06 屋面与双弧 ↗</a><a href="#drawings">楼梯剖面</a><a href="#geometry">几何数据</a><a id="blend" download hidden>05 工程 ↓</a><a href="全屋复核.html">全屋复核 ↗</a></nav>
</header>
<main>
<div class="row intro">
<h1><span>05</span>楼梯与屋面</h1>
<nav id="shots" aria-label="选择对照机位"></nav>
</div>
<div id="board" aria-label="电影原片与两版渲染"></div>
<div id="focus" class="row" aria-live="polite"><p><b id="cue"></b><span id="note"></span></p><span id="stamp"></span></div>
<div id="controls" class="row">
<div class="group" id="pairs">
<button id="v05">原片 / 05</button>
<button id="v04">原片 / 04</button>
<button id="v45">04 / 05 同机位</button>
</div>
<div class="group"><span class="help">拖动分隔线，双击居中</span><button id="fixed"></button></div>
</div>
<div id="stage">
<img id="model" alt=""><img id="film" alt="">
<div id="split"></div><span class="tag" id="left"></span><span class="tag" id="right"></span>
<input type="range" min="0" max="100" step="0.1" value="50" id="range" aria-label="调节左右分屏的比例">
</div>
<section id="drawings">
<div class="row"><h2>中庭直梯 · 三层关系</h2><small>05 模型剖面与平面，无对应电影画面</small></div>
<p>两跑直梯在同一条轴线上，上下重叠，向同一方向上升。在一层，从一端上楼，从另一端下到车库。上层踏板之间留空，另一侧是水幕和雕塑。</p>
<div id="isolate"></div>
<p>两段楼梯的级数、尺寸和墙内连接按现有层高推定。剖面与平面图取自 05 工程内的踏板坐标。</p>
<div id="plans"></div>
</section>
<section id="geometry">
<div class="row"><h2>几何数据</h2><nav><a id="report" target="_blank" rel="noopener" hidden>踏板 ↗</a><a href="reports/roof_05.json" target="_blank" rel="noopener">屋面 ↗</a><a href="reports/routes_05.json" target="_blank" rel="noopener">路线 ↗</a></nav></div>
<p id="method">中庭、车库梯脚和陆侧俯视在 05 重新取景。「04 / 05 同机位」沿用原相机，05 恢复日光和开门状态。以下测量只检查模型几何和路线。</p>
<table id="table">
<thead><tr><th>检查项</th><th>04 版</th><th>05 版</th><th>读数说明</th></tr></thead>
<tbody id="rows"></tbody>
</table>
</section>
</main>
<footer class="row"><span>马里布住宅　·　05 版对照　·　选择任意单图可打开大图</span><a href="#top">返回机位 ↑</a></footer>
<script>
const {views,blend,drawings,measurements,report}=__DATA__;
const $=id=>document.getElementById(id);
function make(tag,content,cls){
  const e=document.createElement(tag);
  if(content!=null)e.textContent=content;
  if(cls)e.className=cls;
  return e;
}
function tile(parent,title,extra,path){
  const fig=make('figure'),a=make('a'),heading=make('div',title,'caption'),box=make('div',null,'tile');
  if(extra)heading.append(make('small',extra));
  if(path){
    a.href=path;a.target='_blank';a.rel='noopener';
    const pic=make('img');pic.alt=title+' '+extra;pic.src=path;
    box.append(pic);
  }else{
    box.textContent='待出图';
    box.classList.add('pending');
  }
  a.append(heading,box);fig.append(a);parent.append(fig);
}
if(blend){$('blend').href=blend;$('blend').hidden=false}
if(report){$('report').href=report;$('report').hidden=false}
if(measurements.length){
  for(const row of measurements){
    const tr=make('tr');
    for(const val of row)tr.append(make('td',val??'—'));
    $('rows').append(tr);
  }
}
tile($('isolate'),'模型剖切','临时隐藏水幕、门窗及护栏，保留实际踏板与楼板',drawings.CUTAWAY);
const angles=make('div');angles.id='angles';$('isolate').append(angles);
tile(angles,'梯下仰视','单边入墙，踏板之间透空',drawings.FLOATING_DETAIL);
tile(angles,'中庭日光','04 原机位看 05 的上下楼口',drawings.ATRIUM_fixed);
tile($('plans'),'剖面图','两跑直梯上下重叠',drawings.SECTION);
tile($('plans'),'平面图','一层出入口分设两端',drawings.PLAN);

let shot, fixed=false, mode='v05';
for(const view of views){
  const button=make('button',view.name);
  button.dataset.view=view.id;
  button.onclick=()=>choose(view);
  $('shots').append(button);
}
function choose(view){
  shot=view;
  fixed=Boolean(shot.moved && shot.fixed && (!shot.latest || mode==='v45'));
  document.documentElement.style.setProperty('--aspect',shot.aspect);
  for(const button of $('shots').children)
    button.setAttribute('aria-pressed',String(button.dataset.view===shot.id));
  $('cue').textContent=shot.cue;
  $('note').textContent=shot.note;
  $('stamp').textContent=shot.stamp;
  compare();
}
function compare(){
  const selected=fixed?shot.fixed:shot.latest;
  const locked=shot.moved?shot.fixed:shot.latest;
  const label=shot.moved?(fixed?'原机位':'新机位'):'同机位';
  const filmLabel=shot.id==='EXT_SITE'?'提亮':shot.id==='core'?'局部':'';
  const choices={
    v05:[shot.film,selected,'原片','05 '+label],
    v04:[shot.film,shot.prev,'原片','04'],
    v45:[shot.prev,locked,'04','05 同机位']
  };
  $('board').replaceChildren();
  tile($('board'),'电影原片',filmLabel,shot.film);
  tile($('board'),'04 版','原机位',shot.prev);
  tile($('board'),'05 版',label,selected);
  $('fixed').hidden=!shot.moved;
  $('fixed').disabled=!(shot.fixed && shot.latest);
  $('fixed').textContent=fixed?(shot.latest?'切回 05 新机位':'新机位待出图'):(shot.fixed?'查看 05 原机位':'原机位待出图');
  const enabled=Object.keys(choices).filter(key=>choices[key][0] && choices[key][1]);
  const active=enabled.includes(mode)?mode:enabled[0];
  for(const button of $('pairs').children){
    button.disabled=!enabled.includes(button.id);
    button.setAttribute('aria-pressed',String(button.id===active));
  }
  $('stage').hidden=!active;
  if(!active)return;
  const [a,b,left,right]=choices[active];
  $('film').src=a;$('film').alt=shot.name+' '+left;
  $('model').src=b;$('model').alt=shot.name+' '+right;
  $('left').textContent=left;$('right').textContent=right;
  cut();
}
function cut(){
  const n=Number($('range').value);
  $('stage').style.setProperty('--cut',n+'%');
  $('left').hidden=n<17;$('right').hidden=n>73;
}
for(const button of $('pairs').children)button.onclick=()=>{
  mode=button.id;
  if(shot.moved && mode==='v45')fixed=true;
  if(mode==='v05' && shot.latest)fixed=false;
  compare();
};
$('fixed').onclick=()=>{fixed=!fixed;mode='v05';compare()};
$('range').oninput=cut;
$('range').ondblclick=()=>{$('range').value=50;cut()};
choose(views.find(v=>v.id===location.hash.slice(1))||views[0]);
</script>
</body>
</html>'''


if __name__ == '__main__':
    data = collect()
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    (ROOT / '楼梯与屋面.html').write_text(PAGE.replace('__DATA__', payload), encoding='utf8')
    for key in ('film', 'prev', 'latest', 'fixed'):
        missing = [v['id'] for v in data['views'] if not v[key] and (key != 'fixed' or v['moved'])]
        if missing:
            print('Pending', key, missing)
    print('Drawings:', [k for k,v in data['drawings'].items() if v], 'Project:', data['blend'])
