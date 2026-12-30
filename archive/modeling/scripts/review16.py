"""Build a file:// review from the registered 14 and 16 plates."""
from pathlib import Path
from hashlib import sha256
import json,subprocess,os

root=Path(__file__).resolve().parents[1]
folder=root/'previews/revision16'
old,new=[json.loads((folder/n/'render.json').read_text()) for n in ('14','16')]
for v,info in [(14,old),(16,new)]:
    assert info['sha256']==sha256((root/f'build/Malibu_{v}.blend').read_bytes()).hexdigest()
assert all(old[k]==new[k] for k in ['version','device','samples','seed','gate'])
for name,cam in old['plates'].items():
    assert all(cam[k]==new['plates'][name][k] for k in ['pose','lens','shift','exposure','camera'])
    assert all((folder/n/(name+'.png')).stat().st_size>0 for n in ['14','16'])

font=os.getenv('CJK_FONT',str(Path.home()/'Library/Fonts/NotoSansSC.ttf'))
cmd=['magick','-font',font,'-background','#122129','-fill','#ffdda9','-gravity','Center',
     '-pointsize','24','(','-size','862x58','label:14   /   原有布置','label:16   /   室内精修','+append',')']
for title,n in [('客厅　/　海侧弧窗','F004'),('琴台　/　壁炉与酒柜','LOUNGE_16'),('主卧　/　窗边休息区','BEDROOM'),('工作室　/　车列与设备','WORKSHOP_16')]:
    cmd+=['(','-size','1724x44','-pointsize','21','label:'+title,')','(']
    for v in ('14','16'):
        cmd+=['(',str(folder/v/(n+'.png')),'-resize','860x','-bordercolor','#324249','-border','1x1',')']
    cmd+=['+append',')']
subprocess.run(cmd+['-append','-quality','95',str(folder/'rooms.jpg')],check=True)
cmd=['magick']
for name in ['F004','SUITE_16','WORKSHOP_16']:
    cmd+=['(',str(folder/'16'/(name+'.png')),'-resize','1000x','-bordercolor','#162429','-border','0x1',')']
subprocess.run(cmd+['-append','-quality','94',str(folder/'interiors.jpg')],check=True)
source=(root/'陆侧俯视.html').read_text()
head=source.split('<header>')[0].replace('马里布住宅 · 陆侧俯视','马里布住宅 · 海岸与室内')
slider=source.split('<script>')[1].split('const site=')[0]
groups=[
 ('rooms','客厅与主卧','14 版保留原布置。16 版重做客厅石材与木饰面、琴台、壁炉、床品和窗边休息区。主卧使用原有 BEDROOM 机位。',[
  ['客厅','F004','F004'],['反打','LIVING_REVERSE','LIVING_REVERSE'],['琴台','LOUNGE_16','LIVING_PIANO'],
  ['主卧','BEDROOM','BEDROOM']]),
 ('workshop','地下工作室','原机位从工作台后看向车道。侧面机位可查看灯带、机械臂和四辆车的间距。车辆保留比例模型，设备和仪表按画面推定。',[
  ['工作台侧面','WORKSHOP_16','GARAGE_CARS'],['桌后原机位','GARAGE','GARAGE']]),
 ('glass','客厅弧窗','沿原有窗台重建 19 跨曲面玻璃、压条、接缝和地面石材。两版外看机位都放在 14 版檐下，内看及斜看沿用 12 版样板机位。',[
  ['外看','BAY_OUT',None],['内看','BAY_IN',None],['斜看','BAY_RAKE',None]]),
 ('coast','海岸与屋面','14 版的圆顶和后檐关系沿用至 16。海岸增加砂岩块面和远海过渡。斜视可复查东翼悬挑，夜景使用临时布光。',[
  ['海岸远景','COAST_16','EXT_COAST'],['海侧近景','EXT_NEAR','EXT_NEAR'],['斜视','F032','F032'],['陆侧俯视','SITE_13','EXT_SITE'],['夜景','DUSK','EXT_SITE']])]
for _,_,_,rows in groups:
    for label,n,ref in rows:
        assert n in new['plates']
        if ref:assert (root/'references/frames'/(ref+'.jpg')).is_file()
sections=''
for id,title,caption,rows in groups:
    control='<label><input type="checkbox"> 左图换成原片</label>' if rows[0][2] else ''
    buttons=''.join('<button>'+row[0]+'</button>' for row in rows)
    sections+=f'''<section id="{id}"><div class="row"><h2>{title}</h2>{control}</div>
    <p>{caption}</p><div class="controls"><div class="buttons">{buttons}</div></div>
    <div id="desk-{id}"></div></section>'''
master=root/'renders/16/master'
pullback=[(1,'海侧近景','EXT_NEAR'),(65,'拉远中景','EXT_PULLBACK'),(160,'崖海远景','F003')]
coast_script=''
if all((master/f'{i:04d}.json').exists() for i,_,_ in pullback):
    for i,_,ref in pullback:
        record=json.loads((master/f'{i:04d}.json').read_bytes())
        assert record['sha256']==new['sha256'] and record['bytes']==(master/f'{i:04d}.png').stat().st_size
        assert (root/'references/frames'/(ref+'.jpg')).is_file()
    choices=''.join(f'<button data-frame="{i:04d}" data-ref="{ref}">{label} · {i:03d}</button>'
                    for i,label,ref in pullback)
    first_pass=all((master.parent/'study'/f'{i:04d}.png').is_file() for i,_,_ in pullback)
    alt='<label><input type="checkbox"> 左图换成海岸修正前</label>' if first_pass else ''
    sections=f'''<section id="pullback"><div class="row"><h2>海侧拉远 · 原幅</h2>{alt}</div>
    <p>左侧默认为原片，右侧为 16 版运镜原帧。用图下方的链接打开 3840 × 1608 原图，检查右侧悬挑、支肋入岩和远景岸线。</p>
    <div class="controls"><div class="buttons">{choices}</div></div><div id="desk-pullback"></div></section>'''+sections
    coast_script="""
const pull=desk('desk-pullback',false), choices=document.querySelectorAll('#pullback .buttons button');
const before=document.querySelector('#pullback input[type=checkbox]');
choices.forEach(b=>b.onclick=()=>{
  const left=before&&before.checked?['renders/16/study/'+b.dataset.frame+'.png','修正前']:['references/frames/'+b.dataset.ref+'.jpg','原片'];
  pull(left,['renders/16/master/'+b.dataset.frame+'.png','16 版 4K']);
  choices.forEach(c=>c.setAttribute('aria-pressed',b===c));
});
if(before)before.onchange=()=>Array.from(choices).find(b=>b.getAttribute('aria-pressed')==='true').click();
choices[0].click();
"""
film=''
for filename,label in [('Malibu_16_4K.mp4','4K 运镜短片'),('Malibu_16_preview.mp4','运镜试片')]:
    if not (folder/filename).is_file():continue
    details='试片用于查看剪辑和运镜，早于最后一轮窗顶和玻璃修正。'
    if filename.endswith('4K.mp4'):
        summary=json.loads((root/'reports/motion_16.json').read_bytes())
        assert summary['passed'] and summary['sha256']==new['sha256']
        frames=[65,182,237,287,344,395,479,538]
        subprocess.run(['magick','montage','-font',font]+[str(master/f'{f:04d}.png') for f in frames]+
                       ['-tile','2x4','-geometry','800x335+2+2','-background','#122129',
                        '-quality','94',str(folder/'film.jpg')],check=True)
        details='<a href="previews/revision16/Malibu_16_preview.mp4">轻量版 · 1280 × 536 ↗</a>　<a href="reports/motion_16.json">成片核对 ↗</a>'
    film=f'''<section id="film"><div class="row"><h2>{label}</h2><a href="previews/revision16/{filename}">单独播放 ↗</a></div>
    <p>23.19 秒 · 8 个镜头 · 无声。点击下方镜头名直接跳转。{details}</p>
    <video src="previews/revision16/{filename}" controls playsinline preload="metadata" poster="previews/revision16/16/EXT_NEAR.png" style="display:block;width:100%;background:#06090b;aspect-ratio:3840/1608"></video>
    <div class="controls"><div class="buttons" id="cues">'''+''.join(f'<button data-f="{k}">{n}</button>' for k,n in
    [(1,'海侧'),(161,'入口'),(209,'客厅'),(269,'琴台'),(317,'主卧'),(365,'楼梯'),(449,'工作室'),(497,'夜景')])+'''</div></div></section>'''
    break
body='''<header><small>MALIBU　 /　 16</small><nav><a href="#rooms">客厅与主卧</a><a href="#workshop">工作室</a>
<a href="#glass">弧窗</a><a href="#coast">海岸与屋面</a><a href="build/Malibu_16.blend">16 工程 ↗</a></nav></header>
<section><div class="row"><h1>海岸与室内</h1><a href="previews/revision16/rooms.jpg">四组改前改后 ↗</a></div>
<p><a href="previews/revision16/16/SUITE_16.png">16 版主卧海景机位 ↗</a></p><p style="margin-bottom:0">两版共用相机和曝光。拖动分界线比较，点「叠图」可调整透明度。原片用于比较构图和细节，新机位与原片存在视角差异。</p></section>
'''+film+sections+'''
<footer><nav><a href="复刻计划与跟进.md">计划与跟进</a><a href="圆顶与长弧.html">14 版屋面</a><a href="reports/verify_16.json">屋面与弧窗</a><a href="reports/edit_16.json">运镜</a><a href="reports/junction_16.json">接缝</a><a href="reports/routes_16.json">通行</a><a href="previews/revision16/16/render.json">渲染记录</a></nav>
<a href="build/Malibu_14.blend">14 工程 ↗</a></footer>
<script>
'''+slider+coast_script+'''
const sources=GROUPS;
for(const [id,,,rows] of sources){
 const panel=$(id),stage=desk('desk-'+id,false),toggle=panel.querySelector('label input');
 const buttons=Array.from(panel.querySelectorAll('.buttons button'));
 const slider=panel.querySelector('input[type=range]'); slider.value=22;slider.oninput();
 let index=0;
 function show(){
   const [,name,frame]=rows[index];
   const plate=v=>['previews/revision16/'+v+'/'+name+'.png',v+' 版'];
   const ref=name==='DUSK'?'luma':'frames';
   stage(toggle&&toggle.checked?['references/'+ref+'/'+frame+'.jpg','原片']:plate(14),plate(16));
   buttons.forEach((b,i)=>b.setAttribute('aria-pressed',i===index));
 }
 buttons.forEach((b,i)=>b.onclick=()=>{index=i;show()});
 if(toggle)toggle.onchange=show;show();
}
const v=document.querySelector('video');
if(v){
 const seq=Array.from(document.querySelectorAll('#cues button'));
 seq.forEach(b=>b.onclick=()=>{v.currentTime=(Number(b.dataset.f)-1)*1001/24000+.001;v.play()});
 v.ontimeupdate=()=>seq.forEach((b,i)=>b.setAttribute('aria-pressed',v.currentTime*24000/1001+1>=b.dataset.f&&(!seq[i+1]||v.currentTime*24000/1001+1<seq[i+1].dataset.f)));
}
</script></html>
'''
(root/'海岸与室内.html').write_text(head+body.replace('GROUPS',json.dumps(groups,ensure_ascii=False)))
