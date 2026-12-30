"""Verify 13 and 14 plates, produce the still sheet and offline comparison."""
from pathlib import Path
from hashlib import sha256
import json, os, subprocess

root=Path(__file__).resolve().parents[1]
folder=root/'previews/revision14'
def read(p):
    return json.loads(p.read_text())

def job(v,name):
    parent=folder if name=='plan14' or v=='14' else root/'previews/revision13'
    return parent/v/name

data=read(root/'reports/outline_14.json')['versions']
for v in ('13','14'):
    assert sha256((root/f'build/Malibu_{v}.blend').read_bytes()).hexdigest()==data[v]['sha256']
for name,keys in [('plan14',['PLAN_14']),('moon',['SITE_13']),('aerial',['SITE_13','EXT_NEAR','EXT_PULLBACK','F003','F032'])]:
    old,new=[read(job(v,name)/'render.json') for v in ('13','14')]
    for info,v in ((old,'13'),(new,'14')):
        assert info['sha256']==data[v]['sha256']
        for key in keys:
            assert (job(v,name)/(key+'.png')).stat().st_size>0
    assert all(old[k]==new[k] for k in ('engine','film_gate','samples','seed','sun','view'))
    for key in keys:
        a,b=old['plates'][key],new['plates'][key]
        assert all(a[k]==b[k] for k in ('lens','shift','matrix','exposure','crop','sensor'))

font=os.environ.get('CJK_FONT',str(Path.home()/'Library/Fonts/NotoSansSC.ttf'))
cmd=['magick','-font',font,'-pointsize','27','-fill','#ffedcd','-gravity','NorthWest']
for image,label in [(root/'references/luma/EXT_SITE.jpg','原片  /  提亮'),(job('13','moon')/'SITE_13.png','13  /  改前'),
                    (job('14','moon')/'SITE_13.png','14  /  圆顶与长弧')]:
    cmd+=['(',str(image),'-resize','1920x804','-crop','1536x612+36+192','+repage','-annotate','+31+15',label,')']
subprocess.run(cmd+['-bordercolor','#495755','-border','0x1','-append','-quality','95',str(folder/'compare.jpg')],check=True)
# Inline the same styling and drag control as the camera study to retain file:// support.
previous=(root/'陆侧俯视.html').read_text()
header=previous.split('<header>')[0].replace('马里布住宅 · 陆侧俯视','马里布住宅 · 圆顶与长弧')
slider=previous.split('<script>')[1].split('const site=')[0]
html=r"""
<header><small>MALIBU　 /　 14</small><nav><a href="#plan">垂直俯视</a><a href="#sea">海侧复查</a><a href="build/Malibu_14.blend">14 工程 ↗</a></nav></header>
<section>
<div class="row"><h1>左翼正圆，右翼长弧</h1><a href="previews/revision14/compare.jpg">原片与两版三联图 ↗</a></div>
<p>13 与 14 共用同一台相机。拖动分界看左侧独立屋顶，再沿着双筒旁的檐线看到最右端。</p>
<div class="controls">
<div id="pairs" class="buttons"><button>原片与 14</button><button>13 与 14</button><button>原片与 13</button></div>
<div class="buttons"><button id="night">夜景</button><button id="day">日景</button><label><input id="trace" type="checkbox">原片标点</label></div></div>
<div id="land"></div>
<p>夜景使用同一套临时灯光。原片为提亮帧。圆檐在这个角度比原片显得更深，后方泳池也露得更多。</p>
<nav><a href="references/frames/EXT_SITE.jpg">原始夜景</a><a href="references/luma/EXT_ROOF.jpg">相邻俯视帧</a><a href="陆侧俯视.html">机位与 13 版对照</a></nav>
</section>
<section id="plan">
<div class="row"><h2>垂直俯视</h2><a href="reports/outline_14.json">屋面测量 ↗</a></div>
<p>屋顶以同心圆收边，模型半径 14.75 米。下图用正交相机，能直接检查平面轮廓。右侧主檐从双筒旁延伸至翼端，斜俯视下只留一个弧顶。</p>
<div id="top"></div>
<p>按 3840 × 1608 画幅量取右侧主檐上缘 12 处，平均纵向偏差从 36.74 降至 9.52 像素。原片标点用于拟合，只代表所选位置。</p>
</section>
<section id="sea">
<div class="row"><h2>海侧复查</h2><a href="reports/east_14.json">东翼端点 ↗</a></div>
<p>日景保留原机位。改成正圆后，东翼悬挑在近景略有缩短，斜视 F032 下向右偏约 19 像素。</p>
<div class="controls"><div class="buttons" id="angles"><button>近景</button><button>拉远</button><button>远景 F003</button><button>斜视 F032</button></div>
<label><input type="checkbox" id="ref"> 左侧换成原片</label></div>
<div id="coast"></div></section>
<footer><nav><a href="复刻计划与跟进.md">计划与跟进</a><a href="reports/roof_14.json">屋面搭接</a><a href="reports/profiles_14.json">檐线</a><a href="reports/junction_14.json">楼梯</a><a href="reports/routes_14.json">通行</a></nav>
<a href="build/Malibu_13.blend">13 工程 ↗</a></footer>
<script>
__SLIDER__
const land=desk('land',true),plan=desk('top',false),sea=desk('coast',false);
$('top').querySelector('.stage').style.aspectRatio='1920 / 1120';
plan(...[13,14].map(v=>['previews/revision14/'+v+'/plan14/PLAN_14.png',v+' 版正投影']));
function plate(v,job,key){
 return ['previews/revision'+v+'/'+v+'/'+job+'/'+key+'.png',v+' 版'];
}
let pair=0,day=false,angle=0;
function show(){
 const job=day?'aerial':'moon';
 land(pair===1?plate(13,job,'SITE_13'):['references/luma/EXT_SITE.jpg','原片提亮'],plate(pair===2?13:14,job,'SITE_13'));
 $('day').setAttribute('aria-pressed',day);$('night').setAttribute('aria-pressed',!day);
}
function sides(){
 const key=['EXT_NEAR','EXT_PULLBACK','F003','F032'][angle];
 sea($('ref').checked?['references/frames/'+key+'.jpg','原片']:plate(13,'aerial',key),plate(14,'aerial',key));
}
function group(id,update){
 const list=Array.from($(id).children);
 list.forEach((el,i)=>el.onclick=()=>{list.forEach(b=>b.setAttribute('aria-pressed',b===el));update(i)});
 list[0].click();
}
group('pairs',i=>{pair=i;show()});group('angles',i=>{angle=i;sides()});
$('night').onclick=()=>{day=false;show()};$('day').onclick=()=>{day=true;show()};
$('trace').onchange=()=>$('land').querySelector('svg').style.display=$('trace').checked?'block':'none';
$('ref').onchange=sides;
</script></html>
"""
(root/'圆顶与长弧.html').write_text(header+html.replace('__SLIDER__',slider))
