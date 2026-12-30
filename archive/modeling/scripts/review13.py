"""Check matched plates and build a portable local comparison with no server."""
from pathlib import Path
import json
import hashlib
import subprocess
import os

root=Path(__file__).resolve().parents[1]
dir13=root/'previews/revision13'
def read(p):
    return json.loads(p.read_text())
report=read(root/'reports/aerial_13.json')
baseline=read(root/'previews/exterior11/11/sun/render.json')
for version in ('11','13'):
    digest=hashlib.sha256((root/f'build/Malibu_{version}.blend').read_bytes()).hexdigest()
    assert report['versions'][version]['sha256']==digest
    for job in ('aerial','moon'):
        render=read(dir13/version/job/'render.json')
        assert render['sha256']==digest
        other=read(dir13/'11'/job/'render.json')
        for key,view in render['plates'].items():
            ref=baseline if job=='aerial' and key!='SITE_13' else other
            assert all(render[k]==ref[k] for k in ('engine','film_gate','samples','seed','view','sun'))
            right=ref['plates'][key]
            assert all(view[k]==right[k] for k in ('matrix','lens','shift','sensor','crop','exposure'))
            assert (dir13/version/job/(key+'.png')).stat().st_size>0
assert baseline['sha256']==report['versions']['11']['sha256']
font=os.environ.get('CJK_FONT',str(Path.home()/'Library/Fonts/NotoSansSC.ttf'))
command=['magick','-font',font,'-pointsize','27','-fill','#ffedcd','-gravity','NorthWest']
for image,label in [(root/report['reference'],'原片  /  提亮'),(dir13/'11/moon/SITE_MATCH.png','11  /  原机位'),
                    (dir13/'13/moon/SITE_13.png','13  /  新机位与屋面')]:
    command+=['(',str(image),'-resize','1920x804','-crop','1536x612+36+192','+repage','-annotate','+31+15',label,')']
subprocess.run(command+['-bordercolor','#364040','-border','0x1','-append','-quality','94',str(dir13/'compare.jpg')],check=True)
rows=[]
for name,v,c in [('原版','11','SITE_MATCH'),('只换机位','11','SITE_13'),('只改屋面','13','SITE_MATCH'),('同时调整','13','SITE_13')]:
    d=report['versions'][v]['views'][c]
    rows.append(f"<tr><td>{name}</td><td>{d['upper_outline_mae']:.2f}</td><td>{d['extrema_mae']:.2f}</td><td>{d['rim_dy']:.2f}</td></tr>")
marks='<polyline fill="none" stroke-width="3" points="'+' '.join(f'{x},{y}' for x,y in report['upper_outline'])+'"/>'
marks+=''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x,y in report['upper_outline'])
marks+=''.join(f'<path stroke-width="4" d="M{x-24} {y}h48 M{x} {y-24}v48"/>' for x,y in report['rim_xy'])
html=r"""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><title>马里布住宅 · 陆侧俯视</title>
<style>
:root{color-scheme:dark;--ink:#eef0ea;--muted:#abb9be;--gold:#f3ca94;--line:#344448;--base:#0e161a}
*{box-sizing:border-box}body{background:var(--base);color:var(--ink);font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;margin:0 auto;width:min(94%,1420px)}
header,nav,.row,.buttons,.controls,.slide,footer{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}
header,footer{padding:18px 0;font-size:14px}header,section{border-bottom:1px solid var(--line)}
nav{gap:18px}b{font-weight:560}a{color:var(--gold);text-decoration:none}a:hover{text-decoration:underline}
small{color:var(--gold);font:12px/1.6 ui-monospace,monospace;letter-spacing:.12em}section{padding:24px 0 30px}
h1,h2{line-height:1.25;margin:0;font-weight:550}h1{font-size:clamp(24px,3.3vw,44px)}h2{font-size:clamp(22px,2.4vw,33px)}
p{color:var(--muted);margin:9px 0 17px}button{appearance:none;border:1px solid var(--line);border-radius:5px;color:var(--ink);background:transparent;cursor:pointer;padding:6px 13px;font:inherit;font-size:14px}
button[aria-pressed=true]{background:var(--gold);color:#19252a;border-color:var(--gold)}button:hover{border-color:var(--gold)}
.buttons{justify-content:flex-start;gap:6px}.controls{margin:16px 0 12px}.controls label{font-size:14px;cursor:pointer}input{accent-color:var(--gold)}
.stage{--cut:49%;--opacity:.49;position:relative;isolation:isolate;overflow:hidden;aspect-ratio:1920/804;background:#090e11;cursor:ew-resize;touch-action:pan-y;user-select:none}
.stage img,.stage svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;-webkit-user-drag:none}
.left{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
.divider{position:absolute;left:var(--cut);height:100%;width:1px;background:#ffeccb;box-shadow:0 0 3px #111}
.divider:after{content:'‹   ›';white-space:pre;position:absolute;top:12%;left:0;transform:translateX(-50%);padding:1px 10px;border-radius:20px;border:1px solid #fff9;background:#0d171bd9;font-size:18px}
.blend .left{opacity:var(--opacity);clip-path:none}.blend .divider{display:none}
.stage svg{fill:var(--gold);stroke:var(--gold);filter:drop-shadow(0 1px 1px #000)}.slide{flex-wrap:nowrap;margin:9px 0;color:var(--muted);font-size:14px}
.slide input{min-width:35px;flex:1}.slide a{white-space:nowrap}.slide button{white-space:nowrap;padding:4px 10px}
table{width:100%;font-size:14px;text-align:right;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:10px 6px;border-bottom:1px solid var(--line)}th{color:var(--muted);font-weight:400}td:first-child,th:first-child{text-align:left}tr:last-child td{color:var(--gold)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:32px;align-items:center}footer{padding-bottom:40px}
@media(max-width:760px){body{font-size:14px;width:94%}.grid{grid-template-columns:1fr;gap:5px}nav{gap:12px}section{padding:18px 0}.controls{gap:7px}button,.slide button{font-size:13px;padding:5px 8px}.slide{font-size:12px;gap:7px}th,td{padding:7px 3px;font-size:13px}.divider:after{top:5%;font-size:14px}}
</style>
<header><small>MALIBU　 /　 13</small><nav><a href="#measure">轮廓测量</a><a href="#sea">海侧复查</a><a href="build/Malibu_13.blend">打开工程 ↗</a></nav></header>
<section>
<div class="row"><h1>陆侧俯视 · 两层弧檐</h1><a href="previews/revision13/compare.jpg">原片与两版三联图 ↗</a></div>
<p>先看双筒后方的弧顶，再看右侧翼尖。拖动分界，或切换叠图。勾选原片标点可查看屋面上缘和两个筒心。</p>
<div class="controls">
<div class="buttons" id="pairs"><button>原片与 13</button><button>11 与 13</button><button>只换机位</button><button>只改屋面</button><button>原机位复查</button></div>
<div class="buttons"><button id="sun" aria-pressed="false">日景</button><button id="night" aria-pressed="true">夜景</button><label><input id="trace" type="checkbox">原片标点</label></div></div>
<div id="site"></div>
<p id="note"></p>
<nav><a href="references/frames/EXT_SITE.jpg">原始夜景</a><a href="references/luma/EXT_ROOF.jpg">屋顶近一帧</a><a href="references/luma/EXT_APPROACH.jpg">到达区</a><a href="海崖与弧窗.html#roof">前轮对照</a></nav>
</section>
<section class="grid" id="measure"><div>
<small>EXT_SITE　 /　 3840 × 1608</small><h2>轮廓变化有多少来自机位</h2>
<p>换机位后，双筒纵距已经接近原片估读的 191 px。伸出海侧大檐与中间薄檐后，俯视里的弧顶才移回双筒后方。画面右侧长翼仍偏高，泳池和崖顶也比原片露得多。</p>
<a href="reports/aerial_13.json">查看逐点差值与相机矩阵 ↗</a></div>
<div><table><thead><tr><th>对照</th><th>上缘 31 点</th><th>外缘 5 项</th><th>双筒纵距</th></tr></thead><tbody>__ROWS__</tbody></table>
<p>单位为原幅像素。前两列为平均绝对偏差。上缘按固定横坐标量高度，外缘取两张屋面的左右、上下极值。手标点部分用于拟合，只反映所选位置。</p></div></section>
<section id="sea"><div class="row"><h2>海侧复查</h2><a href="reports/profiles_13.json">近景 46 点 ↗</a></div>
<p>原相机、同一日光。近景三道檐口的下缘采样一致。斜视和拉远时，外挑深度改变了檐下阴影和局部遮挡。</p>
<div class="controls"><div class="buttons" id="angles"><button>斜视 F032</button><button>近景</button><button>拉远</button><button>远景 F003</button></div>
<label><input id="ref" type="checkbox"> 左侧换成原片</label></div>
<div id="coast"></div></section>
<footer><nav><a href="复刻计划与跟进.md">计划与跟进</a><a href="reports/roof_13.json">屋面</a><a href="reports/junction_13.json">楼梯接缝</a><a href="reports/routes_13.json">通行</a></nav><a href="build/Malibu_11.blend">11 整屋基准 ↗</a></footer>
<script>
const $=id=>document.getElementById(id);
function desk(id,showMarks){
  const area=$(id);
  area.innerHTML='<div class="stage"><img class="right"><img class="left"><div class="divider"></div>'+
   (showMarks?'<svg viewBox="0 0 3840 1608" style="display:none">__MARKS__</svg>':'')+
   '</div><div class="slide"><a></a><input type="range" min="0" max="100" value="48" aria-label="分界位置或左图透明度"><a></a><button aria-pressed="false">叠图</button></div>';
  const panel=area.querySelector('.stage'),slider=area.querySelector('input'),mode=area.querySelector('button');
  function adjust(){
    panel.style.setProperty('--cut',slider.value+'%');
    panel.style.setProperty('--opacity',slider.value/100);
  }
  slider.oninput=adjust;adjust();
  function move(e){
    const r=panel.getBoundingClientRect();
    slider.value=(e.clientX-r.left)*100/r.width;adjust();
  }
  panel.onpointerdown=e=>{panel.setPointerCapture(e.pointerId);move(e)};
  panel.onpointermove=e=>{if(panel.hasPointerCapture(e.pointerId))move(e)};
  mode.onclick=()=>mode.setAttribute('aria-pressed',panel.classList.toggle('blend'));
  return (a,b)=>{
    const links=area.querySelectorAll('a');
    for(const [idx,[path,name]] of [a,b].entries()){
      const img=area.querySelector(idx?'.right':'.left');
      img.src=path;img.alt=name;
      links[idx].href=path;links[idx].textContent=name+' ↗';
    }
  };
}
const site=desk('site',true),coast=desk('coast',false);
let pair=0,sunny=false,angle=0;
const old='previews/exterior11/11/sun/',root='previews/revision13/';
function plate(rev,cam,name){
  const path=sunny&&rev===11&&cam==='SITE_MATCH'?old:root+rev+(sunny?'/aerial/':'/moon/');
  return [path+cam+'.png',name];
}
function draw(){
  const film=['references/luma/EXT_SITE.jpg','原片提亮'],a=plate(11,'SITE_MATCH','11 原机位'),b=plate(11,'SITE_13','11 新机位'),
  c=plate(13,'SITE_13','13 新机位'),d=plate(13,'SITE_MATCH','13 原机位');
  site(...[[film,c],[a,c],[a,b],[b,c],[a,d]][pair]);
  $('night').setAttribute('aria-pressed',!sunny);$('sun').setAttribute('aria-pressed',sunny);
  $('note').textContent=['左侧是原片提亮帧。','同时比较构图和屋面。','两边都是 11 版。仅改变相机，后沿仍然偏尖。','两边都用新机位 SITE_13。重点看双筒后方两层檐。','两边都用原机位 SITE_MATCH。'][pair]+(sunny?'模型使用工程原有日光。':'夜景为临时布光。工程默认保留日景。');
}
function showSea(){
  const name=['F032','EXT_NEAR','EXT_PULLBACK','F003'][angle],ref=$('ref').checked;
  coast(ref?['references/frames/'+name+'.jpg','原片']:[old+name+'.png','11 版'],[root+'13/aerial/'+name+'.png','13 版']);
}
function bind(id,update){
  const list=Array.from($(id).children);
  list.forEach((el,i)=>el.onclick=()=>{list.forEach(b=>b.setAttribute('aria-pressed',b===el));update(i)});
  list[0].click();
}
bind('pairs',i=>{pair=i;draw()});bind('angles',i=>{angle=i;showSea()});
$('ref').onchange=showSea;
$('trace').onchange=()=>$('site').querySelector('svg').style.display=$('trace').checked?'block':'none';
$('night').onclick=()=>{sunny=false;draw()};$('sun').onclick=()=>{sunny=true;draw()};
</script></html>
"""
(root/'陆侧俯视.html').write_text(html.replace('__ROWS__',''.join(rows)).replace('__MARKS__',marks))
