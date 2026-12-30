"""Generate the local stair comparison without loading Blender or its reports."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGES = 'previews/revision10'
SHOTS = [
    dict(name='中庭全景', key='ATRIUM_WIDE', film='LIVING_REVERSE', time='01:04:37.708',
         note='从右向左看四级短阶、转弯平台和悬浮梯。原片反打还能看到右侧独立的钢琴区台阶。'),
    dict(name='中庭梯口', key='ATRIUM', film='STAIRS', time='00:57:49.008',
         note='从水幕右侧的短阶往左看，留意悬浮踏板从哪里开始升高。'),
    dict(name='平台近景', key='ATRIUM_LANDING', film='STAIRS_LANDING', time='00:57:54.430',
         note='第四级与整段平台齐平。走到雕塑后方，才踏上第一块悬浮踏板。'),
    dict(name='工作室门口', key='GARAGE_DOOR', film='GARAGE_DOOR', time='01:15:01.039',
         note='隔着玻璃看直梯末段与扶手，再看最后一级到右侧玻璃门之间的平台。'),
]

PAGE = '''<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>10 · 中庭楼梯 | 马里布住宅</title>
<style>
:root{color-scheme:dark;--bg:#10191c;--paper:#f4eee3;--text:#becac9;--mint:#96dbce;--amber:#f7c08e;--line:#304045}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--paper);font:15px/1.65 system-ui,"PingFang SC","Microsoft YaHei",sans-serif;margin:0}
main{width:min(94%,1440px);margin:auto;padding:22px 0 32px}
header,.row,nav,.group{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header,.row{justify-content:space-between}
header{border-bottom:1px solid var(--line);padding-bottom:15px}
nav{gap:16px;font-size:14px}
h1,h2,figure{margin:0}
h1{font-size:clamp(22px,2.2vw,30px)}
h1 span{font:italic 24px Georgia,serif;color:var(--amber);margin-right:12px}
h2{font-size:19px}
p{margin:8px 0;color:var(--text)}
a{color:var(--mint);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:4px}
button{font:inherit;color:inherit;background:transparent;border:1px solid var(--line);border-radius:5px;padding:5px 13px;cursor:pointer}
button:hover{border-color:var(--mint)}
button[aria-pressed=true]{color:var(--bg);background:var(--mint);border-color:var(--mint);font-weight:600}
button:focus-visible,a:focus-visible,#stage:focus-within{outline:2px solid var(--amber);outline-offset:3px}
#tools{margin:18px 0 10px}
img{display:block;width:100%;height:auto;border-radius:5px}
#stage{position:relative;--cut:50%;background:#0a1214;border-radius:5px}
#overlay,#slider,#before{position:absolute;inset:0;width:100%;height:100%;margin:0}
#before{clip-path:inset(0 calc(100% - var(--cut)) 0 0);object-fit:contain}
#slider{opacity:0;cursor:ew-resize;touch-action:pan-y}
#edge{position:absolute;left:var(--cut);inset-block:0;width:2px;transform:translateX(-50%);background:white}
#edge:after{content:'‹  ›';white-space:pre;position:absolute;top:50%;transform:translate(-50%,-50%);width:34px;height:34px;text-align:center;border-radius:50%;background:var(--paper);color:var(--bg);font:22px/32px system-ui}
#caption{font-size:14px;color:var(--text);margin:10px 0 22px}
#mode{color:var(--amber);font-variant-numeric:tabular-nums;margin-right:10px}
#plans{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;border-block:1px solid var(--line);padding:20px 0}
figure{display:flex;flex-direction:column}
figure a{display:block;margin-top:auto;padding-top:4px}
figure img{transition:box-shadow .15s}
figure a:hover img{box-shadow:0 0 0 1px var(--mint)}
footer{font-size:14px;margin-top:16px}
strong{color:var(--paper);margin-right:10px}
@media(max-width:880px){
 main{padding:14px 0 22px}
 .group{gap:6px}
 button{font-size:14px;min-height:38px;padding:4px 10px}
 #plans{grid-template-columns:1fr;gap:16px}
 #caption{gap:4px;margin-bottom:14px}
}
</style>
<main>
<header>
  <h1><span>10</span>中庭楼梯</h1>
  <nav><a href="reports/flight_10.json">楼梯检查 ↗</a><a href="reports/routes_10.json">通行检查 ↗</a><a href="build/Malibu_10.blend" download>10 工程 ↓</a></nav>
</header>
<div class="row" id="tools">
  <div class="group" role="group" aria-label="观察位置" id="shots"></div>
  <div class="group" role="group" aria-label="画面版本" id="versions"></div>
</div>
<div id="stage">
  <img id="mainImage" src="@images/ATRIUM_WIDE.png" alt="中庭全景 · 10 版">
  <div id="overlay" hidden>
    <img id="before" alt="09 版">
    <span id="edge"></span>
    <input id="slider" type="range" min="0" max="100" value="50" aria-label="09 版画面占比">
  </div>
</div>
<div class="row" id="caption">
  <div aria-live="polite"><span id="mode"></span><span id="note"></span></div>
  <a id="full" target="_blank" rel="noopener">查看大图 ↗</a>
</div>
<section id="plans" aria-label="10 版楼梯拆解">
  <figure>
    <h2>一楼 → 二楼</h2>
    <p>四级实心短阶抬高 0.656 米，平台等高左转 90°，接 22 块悬浮踏板。</p>
    <a href="@images/UPPER.png" target="_blank" rel="noopener"><img src="@images/UPPER.png" alt="从上方看短阶、平台和悬浮梯的衔接"></a>
  </figure>
  <figure>
    <h2>一楼 → 地下工作室</h2>
    <p>画框旁起步，前 15 级走浅弧，后 12 级走直线，到门前平台右转。</p>
    <a href="@images/LOWER.png" target="_blank" rel="noopener"><img src="@images/LOWER.png" alt="从上方看通往工作室的浅弧、直梯与门前平台"></a>
  </figure>
  <figure>
    <h2>两层侧视</h2>
    <p>隐去承托墙和水幕，查看平台下的下行空间与踏板间的空隙。</p>
    <a href="@images/SECTION.png" target="_blank" rel="noopener"><img src="@images/SECTION.png" alt="中庭上行与下行梯段侧视"></a>
  </figure>
</section>
<footer>
  <p><strong>读图</strong>09 与 10 使用相同机位，10 调整了局部照明。原片用来核对结构，取景有差异。两张俯视图隐藏了部分墙体、楼板和水幕。</p>
  <p><strong>原片可见</strong><a href="references/frames/LIVING_REVERSE.jpg" target="_blank" rel="noopener">客厅反打镜头 ↗</a> 里，贴着水幕的四级短阶与右侧钢琴区的宽台阶分开。工作室镜头能看到下行直梯的末段。</p>
  <p><strong>模型推定</strong>原片未完整展示两条路线。平台尺寸、弧度、悬浮梯级数及下楼转直位置按现有层高和门位推定。</p>
</footer>
</main>
<script>
const shots = @shots;
const versions = ['原片','09 版','10 版','09 / 10'];
const byId = id => document.getElementById(id);
let shot = shots[0], version = 2;
function controls(id, labels, select){
  const buttons = labels.map((label, index) => {
    const button = document.createElement('button');
    button.textContent = label;
    button.onclick = () => { select(index); show(); };
    byId(id).append(button);
    return button;
  });
  return active => buttons.forEach((b,i) => b.setAttribute('aria-pressed', String(i === active)));
}
const markShot = controls('shots', shots.map(s => s.name), i => shot = shots[i]);
const markVersion = controls('versions', versions, i => version = i);
function show(){
  markShot(shots.indexOf(shot));
  markVersion(version);
  const film = (shot.film === 'STAIRS_LANDING' ? '@images/' : 'references/frames/') + shot.film + '.jpg';
  const prev = '@images/before/' + shot.key + '.png';
  const latest = '@images/' + shot.key + '.png';
  const compare = version === 3;
  const path = [film, prev, latest, latest][version];
  byId('mainImage').src = path;
  byId('mainImage').alt = shot.name + ' · ' + (compare ? versions[2] : versions[version]);
  byId('before').src = prev;
  byId('before').alt = shot.name + ' · 09 版';
  byId('overlay').hidden = !compare;
  byId('mode').textContent = compare ? '左 09 · 右 10，拖动分隔线' : version === 0 ? '原片 ' + shot.time : versions[version];
  byId('note').textContent = shot.note;
  byId('full').href = path;
  byId('full').textContent = compare ? '查看 10 版大图 ↗' : '查看大图 ↗';
}
byId('slider').oninput = event => byId('stage').style.setProperty('--cut', event.target.value + '%');
show();
</script>
</html>
'''

if __name__ == '__main__':
    page = PAGE.replace('@images', IMAGES).replace('@shots', json.dumps(SHOTS, ensure_ascii=False))
    output = ROOT / '中庭楼梯.html'
    output.write_text(page, encoding='utf-8')
    print(output)
