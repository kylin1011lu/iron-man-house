"""Review crops share the same film pixel bounds in all three columns."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
def read(name):return json.loads((root/name).read_text(encoding='utf8'))
timing={s['id']:s['time'] for s in read('references/index.json')['frames']}
data=[read('reports/east_0%d.json'%n) for n in [2,3]]
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>东翼悬挑复核 · 马里布住宅</title><link rel="icon" href="data:,">
<style>
:root{color-scheme:dark;--line:#344446;--fg:#f5efe6;--ink:#10191b;--a:#85dfcf;--b:#ffc288}
*{box-sizing:border-box}body{background:var(--ink);color:var(--fg);font:15px/1.65 system-ui,'PingFang SC',sans-serif;margin:0 auto;width:93%;max-width:1660px}
header,nav,.row,.caps,footer{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
header,footer{padding:20px 0;border-bottom:1px solid var(--line)}a{color:var(--a);text-decoration:none}a:hover{text-decoration:underline}header b,#time{font:13px/1.5 Menlo,monospace;color:var(--b);letter-spacing:.11em}h1,h2,p,figure{margin:0}h1,h2{font-weight:540;letter-spacing:.04em}h1{font-size:clamp(24px,2vw,34px)}h2{font-size:20px}p{color:#b7c3c2;margin-top:6px}
nav{justify-content:flex-start}button{cursor:pointer;color:inherit;background:transparent;border:1px solid var(--line);border-radius:5px;padding:6px 14px;font:inherit}button[aria-pressed=true]{color:var(--ink);background:var(--fg)}button:hover{border-color:var(--a)}
.row{margin:23px 0 12px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.caps{margin:6px 0 8px;font-size:17px}
.caps small{font:12px/1.5 Menlo,monospace;color:#b9c7c6}.shot{display:block;position:relative}.shot img{width:100%;height:auto;display:block;border-radius:3px}.shot span{position:absolute;display:none;outline:2px solid var(--b);background:#ffbd6719;box-shadow:0 0 0 1px #161619b0}
.shot span + span{outline-color:var(--a);background:#85dfcf18}.marked .shot span{display:block}#board{padding:9px 0 15px}.marked figure:last-child .caps,.grid figure:last-child .caps{color:var(--a)}
label{cursor:pointer}input{accent-color:var(--a)}.flag{color:var(--b)}.text{margin:13px 0 27px;padding:15px 18px;background:#1b292b;border-radius:4px}.text b{font-weight:520;color:var(--fg)}.data{display:grid;grid-template-columns:1.3fr 1fr;gap:4vw;align-items:start}
table{width:100%;border-collapse:collapse;margin:11px 0 8px;font-variant-numeric:tabular-nums}td,th{border-bottom:1px solid var(--line);padding:7px 0;text-align:right}th{font-weight:400;color:#b4bfbd}td:first-child,th:first-child{text-align:left}td:last-child{color:var(--a)}.small{font-size:13px;color:#aab9b6}footer{margin-top:30px;border-top:1px solid var(--line);border-bottom:0;padding-bottom:36px}
@media(max-width:830px){.grid,.data{grid-template-columns:1fr}.grid{gap:10px}.data{gap:22px}body{max-width:635px}button{padding:5px 8px;font-size:14px}.row{margin-top:16px}.caps{margin:2px 0 5px}h1{font-size:24px}.text{margin-top:0}.small{font-size:12px}table{font-size:14px}header{gap:5px}header b{font-size:11px}}
</style>
<header><b>MALIBU　/　EAST WING　03</b><nav><a href="复刻进度.html">全屋对照</a>　<a href="build/Malibu_03.blend" download>03 工程 ↗</a>　<a href="previews/east/full/F003.png">4K 远景 ↗</a></nav></header>
<div class="row"><h1>东翼悬挑与露台</h1><div id="time"></div></div>
<div class="row"><nav id="tabs"></nav><label id="marklabel"><input id="mark" type="checkbox"> 标出两处透景区域</label></div>
<section id="board"><div class="grid" id="grid"></div></section>
<div class="text" id="caption"></div>
<div class="data"><div><h2>右侧轮廓离原片有多远</h2><table><thead><tr><th>检查位置</th><th>原片横坐标</th><th>02 偏差</th><th>03 偏差</th></tr></thead><tbody id="table"></tbody></table>
<p class="small">按原始 3840 × 1608 画幅计，单位为像素。对照的是各部分右边缘与人工标注的横向距离。正值表示偏右，负值表示偏左。手工标点有误差。</p></div>
<div><h2>开口是否真正留出来了</h2><p>在正面远景的两个方框里，从相机向模型投射射线。穿过近处建筑、植被与地形，能到达后方 65 米处的视线计为通过。</p>
<table><thead><tr><th>正面远景</th><th>02 版通过数</th><th>03 版通过数</th></tr></thead><tbody id="rays"></tbody></table>
<p class="small">两版使用相同的相机和裁切范围，点击图片可看原尺寸。支撑背面与连接坡道的位置仍为推定。全屋对照页中的拉远视频保留 02 版。</p></div></div>
<footer><a href="reports/east_02.json">02 轮廓数据</a><a href="reports/east_03.json">03 轮廓数据</a><a href="reports/routes_03.json">03 通行检查</a><a href="README.md">工程说明</a></footer>
<script>
const [old,now]=__DATA__,timing=__TIME__;
const $=id=>document.getElementById(id);
const titles={F003:'正面远景',EXT_NEAR:'海侧近景',EXT_PULLBACK:'拉远中段',F032:'斜侧远景'};
const labels={roof:'薄檐外端',glass:'弧窗右缘',slab:'白色楼板外端',pedestal:'支撑右缘',palm_terrace:'棕榈露台外端'};
const desc={F003:'看屋檐和玻璃之间的远山，再看楼板下方的空隙。03 版把窗带向内退，加厚白色楼板，收窄支撑，并把前方的棕榈露台分开。',EXT_NEAR:'近景能看到窗带末端的转折。03 版保留了独立的前景露台，原片里的玻璃反射、支撑内侧开口和岩坡仍需细化。',EXT_PULLBACK:'中段的几个轮廓整体偏右。当前只调整了东翼的几何，未单独移动这台相机。',F032:'换到侧面可以看见白色楼板下面还有实体承托。支撑的收腰轮廓已经接近原片，玻璃分格、树形和下方暗部还存在差异。'};
const names=[['film','原片','2008'],['02','调整前','BLENDER 02'],['03','调整后','BLENDER 03']];
const signed=n=>(n>0?'+':'')+n.toFixed(1);
function select(k){
    for(const b of $('tabs').children)b.setAttribute('aria-pressed',String(b.dataset.id===k));
    $('time').textContent=k+'  /  '+timing[k];
    $('marklabel').hidden=k!=='F003';
    $('grid').innerHTML=names.map(([dir,label,code])=>{
        const file='previews/east/'+dir+'/'+k+'.png';
        let marks=k!=='F003'?'':now.F003_openings.map(z=>{let [x,y,u,v]=z.rect;return '<span style="left:'+((x-2280)/5)+'%;top:'+((y-404)/3.1)+'%;width:'+((u-x)/5)+'%;height:'+((v-y)/3.1)+'%"></span>'}).join('');
        return '<figure><div class="caps">'+label+'<small>'+code+'</small></div><a class="shot" target="_blank" href="'+file+'"><img src="'+file+'" alt="'+label+' · '+titles[k]+'">'+marks+'</a></figure>';
    }).join('');
    $('caption').textContent=desc[k];
    $('table').innerHTML=Object.entries(now.views[k]).map(([i,d])=>'<tr><td>'+labels[i]+'</td><td>'+d.reference_x+'</td><td>'+signed(old.views[k][i].delta_px)+'</td><td>'+signed(d.delta_px)+'</td></tr>').join('');
}
$('mark').onchange=()=>$('grid').classList.toggle('marked',$('mark').checked);
const fmt=v=>v.beyond+' / '+v.rays;
$('rays').innerHTML=now.F003_openings.map((v,i)=>'<tr><td>'+(i?'楼板下方':'屋檐下方')+'</td><td>'+fmt(old.F003_openings[i])+'</td><td>'+fmt(v)+'</td></tr>').join('');
for(const [k,label] of Object.entries(titles)){let b=document.createElement('button');b.dataset.id=k;b.textContent=label;b.onclick=()=>select(k);$('tabs').append(b)}
select('F003')
</script></html>"""
(root/'东翼对照.html').write_text(page.replace('__DATA__',json.dumps(data)).replace('__TIME__',json.dumps(timing)),encoding='utf8')
