"""Rebuild the offline comparison from the existing film plates and rendered previews."""

import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'previews/audit'
CROPS = {'west': 'EXT_NEAR', 'west_oblique': 'F032', 'core': 'EXT_NEAR', 'east': 'F003'}
# View, title, task, observation in 03, visual check, other film frames.
VIEWS = [
    ('west', '西侧泳池', '重点调整',
     '原片池沿下露出一截石基，右端的连廊向上收起，底下留着深色空隙。03 的白色池壁几乎直接落在土坡上，水面也显得窄。',
     '04 重做了溢流边、石基、坡面、上升的连廊与外梯。正面能看到独立的石基和桥下空隙。右端的转折仍偏直，水色偏淡，石面分块过于规则。',
     'EXT_POOL F032'),
    ('west_oblique', '外梯斜侧', '重点调整',
     '原片还能看见水面和池沿的高差，外梯从花池后方转上卧室露台。03 的池壁成了一整块白面，梯墙和花池之间也太空。',
     '04 用同一套池体和坡面检查斜侧。石基从这个角度看还露得过多，外梯在画面左侧偏长，棕榈花池和池边回折还要合看。',
     'EXT_NEAR EXT_BALCONY'),
    ('core', '主楼与支肋', '重点调整',
     '原片屋脊在中央分层升起，檐口和上层窗带之间留着暗槽。03 的弧带一路卷到屋顶，六道支肋在窗带下方也显得过薄。',
     '04 将前檐、中间挑檐和高屋脊分开，补了六道支肋侧面和窗带凹槽。前檐左端偏尖，右侧屋面转折偏直，左端车库墙还比原片宽。',
     'EXT_BUTTRESS F032'),
    ('east', '东侧圆翼', '保留 03 形体',
     '原片最上方薄檐伸得最远，深色窗带向内退，下一层白色楼板停得更早。支座向内收，下方露出一段背景。',
     '四个海侧机位的五处构件外缘投影与 03 一致。正面远景的两块开口共检查 370 条射线，未被近处植被或坡顶挡住。背面进深仍是推定。',
     'EXT_NEAR EXT_PULLBACK F032'),
    ('EXT_NEAR', '海侧近景', '重点调整',
     '03 的泳池、上层窗带和主楼前檐读成几道平行横线。原片里池台有高差，主檐上方的退台与弯折更分明。',
     '04 恢复了池底石基、桥下暗部与主楼的分层挑檐。对照棕榈树、支肋与右侧山坡，能看到树冠大小和地面明暗分布仍有差异。',
     'EXT_POOL EXT_BUTTRESS'),
    ('EXT_PULLBACK', '拉远中段', '跨镜头核对',
     '从近景拉远后，原片里屋顶折点、外梯和支肋仍能辨认。03 的山体、树冠和屋顶在几处叠成一道边。',
     '04 拉远中段，东翼五处边缘仍比原片估读位置靠右约 9 至 15 像素。两翼高度、谷口宽度和林带交界仍需跨帧检查。',
     'EXT_NEAR F003'),
    ('F003', '正面远景', '环境调整',
     '03 的山脊离屋顶偏近，近山像连续堆起的块石。原片的树冠大小不一，坡顶有成片灌木，崖面还有横向断层。',
     '04 调整山脊和灌木后，树带更细。山坡的颜色、崖面的岩层方向与水线白浪仍有明显差异。原片地名字幕不参与对照。',
     'EXT_PULLBACK EXT_COAST'),
    ('F032', '斜侧远景', '环境调整',
     '原片左侧能看见弯入远处的沙湾，右侧屋后还有树木和建筑。03 的山墙压近海岸，崖面纵向沟槽重复，屋后层次偏少。',
     '04 的海湾仍然开口偏小，左侧缺远处海滩和雾中的建筑层次。右坡太陡，近崖的竖向深沟仍比原片密。',
     'EXT_COAST F003'),
    ('EXT_SITE', '陆侧俯视', '优先复核',
     '原片两个圆天窗近乎竖排，入口上方是深凹的月牙形檐口。03 远端圆窗被遮住一部分，右侧近檐一直垂到画底。',
     '先校正俯角和方位，再判断屋片重叠与入口弧度。夜景已提亮为灰度图，车道接点在画外，不能据此确定路线。',
     'EXT_ROOF EXT_APPROACH'),
    ('F004', '海景客厅', '仅对照',
     '天窗和弧灯的位置已接近。03 两侧门框退出画面，右上挑廊像贴墙的檐板，原片右端通道也被连续墙面挡住。',
     '先从门洞后方取景，保住天窗尺度，再查斜木墙、通道和前景石块。逆光会冲淡原片的玻璃接缝。',
     'LIVING_MEDIA LIVING_ALCOVE'),
    ('LIVING_REVERSE', '客厅反打', '优先复核',
     '原片水幕旁接一小段台阶，弧形大阶围住琴台，右侧是低矮的斜边壁炉。03 中部整面墙截断了视线，琴台偏右。',
     '用水幕、琴台与壁炉定位后再核对短阶和柜体。夜景暗部会藏住栏杆，但仍可看清台阶与洞口轮廓。',
     'PIANO_ALCOVE LIVING_PIANO'),
    ('ATRIUM', '中庭楼梯', '优先复核',
     '原片隔着水幕看到踏步向左上升，左边是双画和下行扶手。03 向右上升，前景栏杆横穿石床，左侧直接露出室外。',
     '先移近水幕，让雕塑顶部出画，再结合客厅反打核对上行梯旋向。地下梯还要从车库复核，不能一起镜像。',
     'ATRIUM_AXIAL STAIRS_CODA LIVING_REVERSE'),
    ('BEDROOM', '主卧', '优先复核',
     '原片从床侧近乎正对海窗，右边能看到躺椅、脚凳、望远镜和书桌。03 左下被灯罩盖住，中庭露出，右侧空旷。',
     '先定床沿、海平线和右侧墙界，再布置家具。相邻帧显示暗色区域会透光，这里要保留调光玻璃。',
     'BEDROOM_CLEAR BEDROOM_GLASS'),
    ('GARAGE', '车库工作室', '优先复核',
     '两组屏幕大致对位，但 03 后方坡道口偏窄，顶梁压到洞口上沿。原片上方还有一排墙板，右侧斜墙有一条宽窗带。',
     '用工位和屏幕固定前景，再查净高、洞口、右窗和左侧灯区。日光强度会影响窗带亮度，边界应以墙板分缝为准。',
     'GARAGE_AXIS GARAGE_BEAMS GARAGE_CARS'),
    ('GARAGE_DOOR', '车库梯脚', '仅对照',
     '原片右端为闭合的分格玻璃门。03 的门在画面中段打开，楼梯和两侧栏杆大面积露出，玻璃下方的白石带不明显。',
     '先统一门扇状态，平移到门框和竖梃对齐，再看踏步外缘、靠墙扶手与楼梯底部。另两个机位能分辨开门与遮挡。',
     'GARAGE_LANDING GARAGE_STAIRS'),
]


def image_path(path):
    if path.is_file() and path.stat().st_size > 0:
        return path.relative_to(ROOT).as_posix()
    return None


def png_size(path):
    with path.open('rb') as stream:
        header = stream.read(24)
    if len(header) != 24 or header[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'Invalid PNG: {path}')
    return struct.unpack('>II', header[16:])


def collect():
    frames = {f['id']: f for f in json.loads((ROOT / 'references/index.json').read_text('utf8'))['frames']}
    shots = []
    for key, title, task, before, check, extras in VIEWS:
        frame = CROPS.get(key, 'STAIRS' if key == 'ATRIUM' else key)
        ref = ROOT / 'references' / frames[frame]['full']
        if key in CROPS:
            ref = AUDIT / 'film' / (key + '.png')
        elif key == 'EXT_SITE':
            ref = ROOT / 'references/luma/EXT_SITE.jpg'
        if not image_path(ref):
            raise FileNotFoundError(ref)
        w, h = png_size(ref) if key in CROPS else (3840, 1608)
        versions = {}
        for version in ('03', '04'):
            path = AUDIT / version / (key + '.png')
            versions[version] = image_path(path)
            if versions[version]:
                x, y = png_size(path)
                if x*h != w*y:
                    raise ValueError(f'Check aspect ratio: {path}')
        links = []
        for other in extras.split():
            path = image_path(ROOT / 'references' / frames[other]['full'])
            if path:
                links.append([frames[other]['title'], path])
        shots.append(dict(id=key, title=title, task=task, before=before, check=check,
                          frame=frame, time=frames[frame]['time'], film=image_path(ref),
                          versions=versions, ratio=f'{w}/{h}', links=links))
    full = AUDIT / 'full/EXT_NEAR.png'
    if image_path(full) and png_size(full) != (3840, 1608):
        raise ValueError(f'Check resolution: {full}')
    def report(name):
        return json.loads((ROOT/'reports'/(name+'.json')).read_text('utf8'))
    old,new = (report('west_'+v) for v in ('03','04'))
    assert old['cameras']==new['cameras'], 'Camera mismatch'
    assert report('east_03')['views']==report('east_04')['views']
    assert report('east_03')['F003_openings']==report('east_04')['F003_openings']
    route=report('routes_04')
    assert route['passed'] and len(route['routes'])==3
    cuts=[]
    for a,b in zip(old['cuts'],new['cuts']):
        assert a['x']==b['x'] and a['reference']==b['reference']
        cuts.append([a['x'],a['reference'],a['model'],b['model']])
    oblique=AUDIT/'full/F032.png'
    if image_path(oblique) and png_size(oblique)!=(3840,1608):
        raise ValueError('Check oblique resolution')
    return dict(shots=shots,full=image_path(full),oblique=image_path(oblique),cuts=cuts,
                rays=sum(a['ray_count'] for a in route['routes']))


PAGE = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>马里布住宅 · 全屋复核</title>
<link rel="icon" href="data:,">
<style>
:root{color-scheme:dark;--bg:#10191c;--paper:#f4eee3;--text:#becac9;--mint:#96dbce;--amber:#f7c08e;--line:#304045;--well:#19272b;--aspect:1450/865}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--paper);font:15px/1.65 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
header,main,footer{width:93%;max-width:1680px;margin:auto}
a{color:var(--mint);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:4px}
h1,h2,h3,p{margin:0}h1,h2,h3{line-height:1.4;font-weight:580}
h1{font-size:clamp(23px,2vw,31px)}h2{font-size:21px}h3{font-size:17px}
p{color:var(--text)}button{font:inherit;color:inherit;background:none;border:1px solid var(--line);padding:5px 12px;border-radius:5px;cursor:pointer}
button:hover:not(:disabled){border-color:var(--mint)}button:disabled{color:#829295;cursor:default}
button[aria-pressed=true]{color:var(--bg);border-color:var(--mint);background:var(--mint);font-weight:600}
button:focus-visible,a:focus-visible,#stage:focus-within{outline:2px solid var(--amber);outline-offset:3px}
.row,nav,.brand,.actions,.buttons{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.row{justify-content:space-between}
header,footer{padding:17px 0;border-bottom:1px solid var(--line);font-size:14px}
nav{gap:20px}.brand{gap:16px}.brand svg{width:56px}
.mono,#stamp{font:12px/1.5 ui-monospace,Menlo,monospace;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.brand .mono{color:var(--amber);font-weight:650;letter-spacing:.16em}
.intro{margin:21px 0 17px}.intro p{font-size:14px;margin-top:5px}
#full{font-size:14px;color:var(--mint)}#full:not([href]){color:var(--text);text-decoration:none}
#shots{display:grid;gap:7px;font-size:14px}
.group{display:grid;grid-template-columns:49px auto;align-items:baseline;gap:9px}
.group>span{color:var(--text);font-size:13px;letter-spacing:.12em}
.buttons{gap:6px}
#board{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:21px;scroll-margin:12px}
#board a{display:block;color:var(--paper);position:relative}
#board a[href]:hover .tile{outline:2px solid var(--mint)}
.caption{display:flex;justify-content:space-between;align-items:center;font-weight:550;margin-bottom:7px}
.caption span{font:13px/1.5 system-ui;color:var(--mint)}
.tile,#stage{aspect-ratio:var(--aspect);position:relative;overflow:hidden;border-radius:5px;background:#091114}
.tile{display:grid;place-items:center;color:var(--text)}
.tile img,#stage img{position:absolute;width:100%;height:100%;inset:0;object-fit:contain}
#focus{padding:14px 0 15px;border-bottom:1px solid var(--line);margin-bottom:19px}
#focus h2{font-size:19px}#task{color:var(--amber);font-size:13px}#stamp{color:var(--text);overflow-wrap:anywhere}
#inspect{display:grid;grid-template-columns:minmax(0,2.2fr) minmax(295px,1fr);gap:24px}
.compare{margin-bottom:10px}.compare button{font-size:14px;padding:4px 12px}
.help{font-size:13px;color:var(--text)}
#stage{--cut:50%;isolation:isolate;user-select:none}
#film{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#split{position:absolute;left:var(--cut);width:2px;inset-block:0;background:#fff;transform:translateX(-50%);box-shadow:0 0 4px #10191c66}
#split:after{content:'‹  ›';white-space:pre;background:var(--paper);color:var(--bg);position:absolute;top:50%;left:1px;transform:translate(-50%,-50%);width:40px;height:40px;line-height:37px;text-align:center;border-radius:50%;font-size:23px;box-shadow:0 1px 6px #0003}
#range{position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;cursor:ew-resize;touch-action:pan-y;appearance:none;-webkit-appearance:none}
#range::-webkit-slider-thumb{appearance:none;-webkit-appearance:none;width:1px;height:1px}
#range::-moz-range-thumb{border:0;width:1px;height:1px}
.tag{position:absolute;top:11px;left:11px;background:#0c171cef;color:#fff;font-size:13px;padding:4px 10px;border-radius:3px}
#right{right:11px;left:auto}
aside{border-top:1px solid var(--line);align-self:start;padding-top:13px}
aside h3{font-size:15px;color:var(--amber);margin:0 0 7px}
aside p{font-size:15px;line-height:1.8;margin-bottom:19px}
aside h3:nth-of-type(2){color:var(--mint)}
#links{display:flex;gap:6px 18px;flex-wrap:wrap;font-size:14px}
#list{margin:32px 0;padding-top:24px;border-top:1px solid var(--line)}
#list h2{margin-bottom:15px}
#issues{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.entry{display:block;background:var(--well);padding:16px 19px;text-align:left}
.entry b{color:var(--paper);font-weight:550}.entry b:after{content:' ↗';color:var(--mint)}
.entry span{display:block;color:var(--text);font-size:14px;margin-top:4px}
footer{border-top:1px solid var(--line);border-bottom:none;padding:20px 0 36px;color:var(--text);font-size:13px}
[hidden]{display:none!important}
@media(max-width:980px){
#inspect{grid-template-columns:1fr;gap:19px}aside p{margin-bottom:14px}
#board{gap:8px}.caption span{font-size:12px}
}
@media(max-width:670px){
body{font-size:14px}header{padding:13px 0}nav{gap:8px 15px;font-size:13px}
.brand svg{width:44px}.intro{margin:15px 0 12px}.intro p,#full{font-size:13px}
.group{grid-template-columns:31px auto;gap:5px}.group>span{letter-spacing:0;font-size:12px}
.buttons{gap:5px}#shots button,.compare button{font-size:13px;padding:5px 8px}
#board{margin-top:16px;gap:5px}.tile{font-size:12px}.caption{font-size:13px;margin-bottom:4px}
.caption span{font-size:0}.caption span:after{content:'↗';font-size:13px}
#focus{gap:5px;margin-bottom:14px}#stamp{font-size:11px}#focus h2{font-size:17px}
#split:after{width:28px;height:28px;line-height:26px;font-size:16px}
.tag{font-size:11px;top:6px;left:6px;padding:3px 6px}#right{right:6px}
#issues{grid-template-columns:1fr;gap:8px}.entry{padding:13px 15px}
aside p{font-size:14px}#list{margin:20px 0}
}
#samples{border-left:2px solid var(--mint);background:#152327;padding:14px 18px;margin-bottom:20px;font-size:14px}
#samples h3{font-size:15px}#samples button{font-size:13px}#samples p,.summary,.extra span{font-size:13px;color:var(--text)}
#cutrows,#extras{display:flex;flex-wrap:wrap;gap:14px;margin:12px 0}
#cutrows div{flex:1;min-width:150px;color:var(--text)}
#cutrows b{display:inline-block;color:var(--amber);font-weight:550;font-variant-numeric:tabular-nums;padding-left:12px}
.tile svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;filter:drop-shadow(0 1px 2px #10191c)}
.extra{margin-top:30px}
#extras a{flex:1;min-width:140px;font-size:14px}
#extras img{display:block;width:100%;border-radius:5px;margin-bottom:6px}
</style>
</head>
<body>
<header class="row" id="top">
<div class="brand"><svg viewBox="0 0 66 32" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">
<path d="M2 11 Q14 8 28 10 L43 4 43 8 64 8 M4 16 Q23 15 41 10 L62 15 M17 17 Q33 22 52 16 M20 18 L22 25 M26 19 L27 28 M32 19 L32 30 M38 19 L37 30 M44 18 L42 28 M50 17 L47 25"/></svg>
<span class="mono">MALIBU　/　2008</span></div>
<nav aria-label="页面导航"><a href="楼梯与屋面.html">05 楼梯与屋面 ↗</a><a href="build/Malibu_04.blend" download>04 Blender 工程 ↗</a><a href="#list">全屋问题</a><a href="references/index.html">电影图库 ↗</a><a href="复刻进度.html">旧版复刻进度 ↗</a></nav>
</header>
<main>
<div class="row intro">
<div><h1>马里布住宅 · 全屋复核</h1>
<p>04 重点调整西侧泳池、主楼屋面、六道支肋和山景植被。东翼保留 03 形体，室内本轮仅作对照。</p></div>
<nav><a id="full" target="_blank" rel="noopener">04 海侧近景 · 3840 × 1608</a><a id="oblique" target="_blank" rel="noopener">04 斜侧全图 ↗</a></nav>
</div>
<nav id="shots" aria-label="选择对照画面"></nav>
<section id="board" aria-label="原片与两版渲染并排对照"></section>
<div id="focus" class="row" aria-live="polite"><div class="actions"><h2 id="name"></h2><span id="task"></span></div><span id="stamp"></span></div>
<div id="samples" hidden>
<div class="row"><h3>泳池石基露出高度 <small>· 像素</small></h3><button id="markers" aria-pressed="false">标出三条测线</button></div>
<div id="cutrows"></div>
<p>读数顺序为原片估读、03、04。原片边缘受植被和阴影遮挡。三条测线用于校形，仅反映这张局部的投影。<a href="reports/west_04.json" target="_blank">测量记录 ↗</a></p>
</div>
<section id="inspect" aria-label="局部复核">
<div>
<div class="row compare">
<div class="buttons"><button id="v03">原片 / 03</button><button id="v04">原片 / 04</button></div>
<span class="help">左右拖动分隔线，双击居中</span>
</div>
<div id="stage">
<img id="model" alt=""><img id="film" alt="">
<div id="split"></div><span class="tag" id="left">原片</span><span class="tag" id="right"></span>
<input type="range" min="0" max="100" step="0.1" value="50" id="range" aria-label="调节左侧原片的显示比例">
</div>
</div>
<aside>
<h3>03 版偏差</h3><p id="before"></p>
<h3>复核要点</h3><p id="check"></p>
<h3>相关原片</h3><div id="links"></div>
</aside>
</section>
<section id="list">
<div class="row"><h2>全屋问题清单</h2><a href="#top">回到机位选择 ↑</a></div>
<div id="issues"></div>
<div class="row extra"><h2>04 版补充视角</h2><span>自由查看模型 · 无对应原片</span></div>
<div id="extras"></div>
<p class="summary">三条路线已通过 <span id="count"></span> 条射线抽检，覆盖入口到车库、入口到主卧和车道入库。<a href="reports/routes_04.json" target="_blank">通行记录 ↗</a></p>
</section>
</main>
<footer class="row">
<span>原片采用本地 SDR 预览。机位、门扇状态及布光仍有差异，分屏用于核对轮廓和遮挡。</span>
<a href="东翼对照.html">东翼历次对照 ↗</a>
</footer>
<script>
const {shots,full,oblique,cuts,rays}=__DATA__;
const $=id=>document.getElementById(id);
const make=(tag,content,cls)=>{
  const el=document.createElement(tag);
  if(content)el.textContent=content;
  if(cls)el.className=cls;
  return el;
};
const groups=[['局部',0,4],['全景',4,9],['室内',9,15]];
const issues=[
 ['west','西翼 · 池台和外梯','先看石基、池沿与悬挑底下的阴影，再用斜侧机位查连廊坡度、外梯落点和花池遮挡。'],
 ['core','主楼 · 屋脊和支肋','核对中央屋脊的转折、前檐与窗带的夹层，再查六道肋的厚度、外张和入岩位置。'],
 ['east','东翼 · 檐下留空','保留薄檐、内退玻璃与下层挑板的层次。新增树冠和地形不能遮住支座外侧的空隙。'],
 ['F032','崖海 · 植被与远山','正面看山谷和树带分层，斜侧看海湾纵深。岩壁的重复纹理和沿岸浪花仍需单独处理。'],
 ['EXT_SITE','陆侧 · 入口弧线','用前后天窗校准方位，再判断入口内凹和屋面交叠。画外车道按可通行空间推定。'],
 ['ATRIUM','中庭 · 上行梯方向','从水幕前和琴台对面两处核对上行踏步，分别检查通往卧室、车库的转折，保持三层连通。'],
 ['LIVING_REVERSE','客厅 · 挑廊和琴台','正面查门框和右侧通道，反打查短阶、琴台与壁炉。先核对空间，再处理夜景与玻璃。'],
 ['BEDROOM','主卧 · 海窗和床侧视线','复核床沿与海窗夹角、右侧墙界和家具摆位，确认室外露台与室内对应。'],
 ['GARAGE','工作室 · 层高和坡道','对齐屏幕后核对后墙开口、顶梁及侧窗。考虑到室内外空间冲突，优先保留可见比例。'],
 ['GARAGE_DOOR','车库门 · 梯脚衔接','对齐关门状态和玻璃分格，再看楼梯与扶手。隐藏部分允许调整，保留从室外连续走入车库的路线。']
];
let current, preferred='04';
if(oblique)$('oblique').href=oblique;
else $('oblique').hidden=true;
$('count').textContent=rays.toLocaleString('zh-CN');
for(const [key,label] of [['AXON','俯瞰全屋'],['POOL','泳池露台'],['WATERLINE','支肋仰视'],['DRIVE','入口庭院']]){
  const link=make('a',label+' ↗'), thumb=make('img');
  link.href='previews/audit/04/'+key+'.png';link.target='_blank';link.rel='noopener';
  thumb.src=link.href;thumb.alt=label;thumb.loading='lazy';link.prepend(thumb);
  $('extras').append(link);
}
for(const [i,[x,...set]] of cuts.entries()){
  const line=make('div','测线 '+(i+1)+' · x='+x);
  line.append(make('b',set.map(v=>v.visible_stone_px).join('  /  ')));
  $('cutrows').append(line);
}
function drawCuts(){
  const on=$('markers').getAttribute('aria-pressed')==='true';
  $('markers').textContent=on?'隐藏测线':'标出三条测线';
  const ns='http://www.w3.org/2000/svg';
  document.querySelectorAll('#board .tile').forEach((card,j)=>{
    card.querySelector('svg')?.remove();
    if(!on||current.id!=='west')return;
    const svg=document.createElementNS(ns,'svg');
    svg.setAttribute('viewBox','0 0 1450 865');
    for(const [i,[x,...set]] of cuts.entries()){
      const a=set[j],top=a.wall_top_y,b=a.wall_bottom_y,end=b+a.visible_stone_px;
      function mark(y,z,c){
        let line=document.createElementNS(ns,'path');
        line.setAttribute('d','M'+x+' '+y+'V'+z+'M'+(x-15)+' '+y+'h30M'+(x-15)+' '+z+'h30');
        line.setAttribute('stroke',c);line.setAttribute('stroke-width','6');svg.append(line);
      }
      mark(top,b,'#024c54');mark(b,end,'#ffad4d');
      const label=document.createElementNS(ns,'text');
      label.setAttribute('x',x);label.setAttribute('y',top-19);label.setAttribute('fill','#052124');
      label.setAttribute('text-anchor','middle');label.setAttribute('font-size','37');
      label.setAttribute('stroke','#fff');label.setAttribute('stroke-width','5');label.setAttribute('paint-order','stroke');
      label.textContent=String(i+1);svg.append(label);
    }
    card.append(svg);
  });
}
$('markers').onclick=()=>{
  $('markers').setAttribute('aria-pressed',String($('markers').getAttribute('aria-pressed')!=='true'));drawCuts();
};
if(full){$('full').href=full;$('full').textContent+=' ↗'}
else $('full').textContent+=' · 待渲染';
for(const [group,start,end] of groups){
  const row=make('div',null,'group'), buttons=make('div',null,'buttons');
  for(const shot of shots.slice(start,end)){
    const button=make('button',shot.title);
    button.dataset.view=shot.id;
    button.onclick=()=>choose(shot.id);
    buttons.append(button);
  }
  row.append(make('span',group),buttons);
  $('shots').append(row);
}
for(const [view,title,summary] of issues){
  const button=make('button',null,'entry');
  button.append(make('b',title),make('span',summary));
  button.onclick=()=>{choose(view);$('board').scrollIntoView({block:'start'})};
  $('issues').append(button);
}
function tile(title,path){
  const card=make('a'), caption=make('div',title,'caption'), box=make('div',null,'tile');
  if(path){
    card.href=path;card.target='_blank';card.rel='noopener';
    caption.append(make('span','打开大图 ↗'));
    const pic=make('img');pic.alt=current.title+' · '+title;pic.src=path;box.append(pic);
  }else box.textContent='待渲染';
  card.append(caption,box);
  $('board').append(card);
}
function setVersion(){
  const versions=current.versions;
  const active=versions[preferred]?preferred:versions['03']?'03':'04';
  for(const key of ['03','04']){
    const b=$('v'+key);
    b.disabled=!versions[key];b.setAttribute('aria-pressed',String(active===key && !!versions[key]));
  }
  $('stage').hidden=!versions[active];
  if(!versions[active])return;
  $('model').src=versions[active];$('model').alt=current.title+' · '+active;
  $('right').textContent=active+' 版';
  cut();
}
function choose(id){
  current=shots.find(s=>s.id===id)||shots[0];
  document.documentElement.style.setProperty('--aspect',current.ratio);
  for(const b of $('shots').querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.view===current.id));
  $('board').replaceChildren();
  const source=current.id==='EXT_SITE'?'原片 · 提亮':'原片';
  tile(source,current.film);tile('03 版',current.versions['03']);tile('04 版',current.versions['04']);
  for(const k of ['task','before','check'])$(k).textContent=current[k];
  $('name').textContent=current.title;
  $('stamp').textContent=current.frame+'　/　'+current.time+(current.frame!==current.id&&current.id!=='ATRIUM'?'　局部':'');
  $('film').src=current.film;$('film').alt=current.title+' · '+source;
  $('left').textContent=source;
  $('links').replaceChildren();
  for(const [title,path] of current.links){
    const a=make('a',title+' ↗');a.href=path;a.target='_blank';a.rel='noopener';$('links').append(a);
  }
  $('samples').hidden=current.id!=='west';drawCuts();
  setVersion();
}
function cut(){
  const n=Number($('range').value);
  $('stage').style.setProperty('--cut',n+'%');
  $('left').hidden=n<18;$('right').hidden=n>82;
}
for(const key of ['03','04'])$('v'+key).onclick=()=>{preferred=key;setVersion()};
$('range').oninput=cut;
$('range').ondblclick=()=>{$('range').value=50;cut()};
choose(location.hash.slice(1));
</script>
</body>
</html>'''


if __name__ == '__main__':
    data = collect()
    encoded = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    (ROOT / '全屋复核.html').write_text(PAGE.replace('__DATA__', encoded), encoding='utf8')
    for v in ('03', '04'):
        pending = [s['id'] for s in data['shots'] if not s['versions'][v]]
        print(v, 'pending', pending)
