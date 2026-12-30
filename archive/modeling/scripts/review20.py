"""Full-frame reference comparisons with optional, model-specific measurements."""
from pathlib import Path
from hashlib import sha256
import json,sys,subprocess,os
sys.dont_write_bytecode=True
from plates20 import DAY,NIGHT,reference,camera,root,LUMA

folder=root/'previews/revision20'
big=['F004','LOUNGE_20','CASCADE_17','HALL_18','EXT_PULLBACK','F032']
sections={
'水幕与悬梯':[
 ('LOUNGE_20','挑廊下的客厅反打','新增广角，两版在同一位置补拍。沿左侧深色踏板往下看，水幕后能看到梯段收进石座。再看右上角木色采光筒内衬。','原片左边的悬梯斜线更长，雕塑上方留白更多。琴台与水盘之间，模型仍露出较多地坪。'),
 ('CASCADE_17','水幕近景','水膜在梯段一侧更透，另一端保留蓝绿色反光。踏板底面压暗，扶手与后墙分开，池底加了一层细石。','原片的水幕边缘更暗，透过水膜看过去的台阶更宽。水盘在模型里占得更多。'),
 ('HALL_18','挑廊下看水幕','从挑廊下看梯段。19 版楼梯下段隐在亮斑中，20 版把背光移向侧面，暗色踏板更连续。','原片的廊下更暗，地面反光更碎。模型里水幕与水盘露出的范围仍偏大。'),
 ('AXIAL_17','中庭横望','横向对比挑廊底部、楼梯和灯槽的明暗，核对梯段上半部的遮挡。','模型右侧水盘露得更多。原片的立柱高光更窄，过道背光更集中。'),
 ('TURN_18','扶手与转台','沿左墙的扶手看向水幕下缘。加深金属色，保留水盘石座和梯段位置。','水盘的边缘比原片近，模型里的浮雕石纹和墙面分缝也更明显。'),
 ('ATRIUM_TURN','转台全景','从早期机位复核上层踏板、短梯和弧形水盘。对照雕塑底座旁的细石尺度。','画面左上方踏板仍有裁切，水幕的明暗变化比原片均匀。'),
 ('HALL_DAY','挑廊日景','与挑廊夜景共用相机，在日光下检查扶手和踏板是否被玻璃遮住。','原片为夜景，日景只用来判断尺寸、材质和遮挡。')],
'客厅顶部':[
 ('F004','客厅正打与白色弧檐','按原片下缘重新放样白檐，把上方转角接回顶棚。点「测点」可看十列下缘的投影，平均纵向偏差从 116.3 降至 4.9 像素。','右上转角在原片中更薄。圆形采光口的下沿仍偏低，窗框更明显，左下角露出的琴台较多。'),
 ('REVERSE_17','水幕与琴台 · 原机位','保留原反打，比较右上角亮椭圆和水幕底部。木色内衬把天光收进深处，梯段底面和水纹更易区分。','旧机位左边只拍到梯段下端。原片右上角的弧形暗部更连贯，壁炉右侧也更完整。'),
 ('SALON_19','水幕、琴台与壁炉','看原来的广角。比较水盘与悬梯交界处的轮廓，以及采光筒和琴台顶灯之间的暗部。','雕塑尖端与挑廊下沿在投影里相碰。原片的墙柱反光更亮，梯段的坡度更陡。'),
 ('SOUTH_18','从中庭看壁炉','从中庭一侧核对木色顶面和琴台收口，台阶位置与上版相同。','原片左边短梯更靠近琴台，中央地面露得更少。右端陈设仍不同。'),
 ('LIVING_REVERSE','反打 · 早期机位','从早期的机位看向弧形隔墙，观察深色筒壁和水幕反光。','雕塑偏左，水盘左缘出画，近处弧阶延伸到了右边框。'),
 ('PIANO_17','琴台近景','检查深色顶面下四条灯、酒柜和墙面的层次，核对琴台弧阶的遮挡。','琴台前沿离镜头较近，能看到的踏步少于原片。壁炉开口较宽，火焰为静态造型。'),
 ('LOUNGE_16','琴台与壁炉侧视','从侧面复查炉台转角和琴台上方亮度。','原片琴身后侧较暗，柜体只露出局部。模型的亮条更整齐，右边还能看到一点窗外。'),
 ('ALCOVE_17','画墙与吉他','由画墙向门内看，检查压低白檐后画框、门口和吉他上方的间距。','原片能看到更多沙发背和窗光，画幅、吉他间距、前景陈设仍有不同。'),
 ('SETTEE_17','临窗夜景','复查临窗沙发上方的小采光口，与反打里的大采光筒分开处理。','弧灯造型仍有差异，原片窗外有细小远光，模型海面偏灰。'),
 ('LOUNGE_DAY','挑廊下的反打 · 日景','同一台新增相机的白天补拍，可看清水幕上方的木饰面、偏心内衬和白檐背面。','原片是夜景，夜间效果请看本页第一组。'),
 ('SALON_DAY','琴台广角 · 日景','日光下检查采光口缩小后，顶面、隔墙和钢琴周围的明暗。','原片为夜景，日景只用于核对空间和遮挡。'),
 ('LIVING_REVERSE_DAY','原机位 · 日景','从原日景机位检查挑廊底面的木材和缩小的采光口，比较两版天光在地上的反射。','日光让地坪亮得多，原片里琴台背后几乎看不到海景。')],
'悬崖岩层':[
 ('EXT_PULLBACK','海崖正面与山谷','按裂隙和层理重做近崖。中段的陡壁分出纵向岩柱，下方接斜坡。点「测点」可以核对 12 处远山轮廓。','原片中段有更深的岩缝，左侧的台地更宽。崖顶灌木仍偏密。'),
 ('F032','海湾斜视','从海湾看岩层转折、基部平台和崖脚。支肋、悬挑和原先的海湾开口保持原位。','前缘的浅色岩块仍较突出，原片有更宽的沙带。模型左崖更陡，坡顶更绿。'),
 ('F003','海上远望','从远处看住宅下方的整块崖面，检查新岩体与坡脚是否衔接，山谷轮廓沿用 19。','原片崖面的色块更连贯，浪线与底部暗带之间有更多浅色岩滩。'),
 ('COAST_16','沿海岸望向山腰','从侧面看相邻砂岩块的凹凸和层理走向，远处浅滩与聚落保持原样。','近处礁岩边缘仍偏直，原片的坡顶更平，山腰建筑更多。'),
 ('EXT_NEAR','泳池与支座','支肋位置没有变化。新坡面让第六根支肋比 19 少露 4 像素，点「测点」可复核。','第六根下缘比原片高 7 像素，19 版高 3 像素。泳池边石材仍偏亮，树冠也偏瘦。'),
 ('EXT_BUTTRESS','支肋斜视','核对坡面与第六根支肋的遮挡。其可见下缘在 19 版比原片低 9 像素，20 版低 3 像素。','其余支肋的下缘和原片仍有偏差。近处的灌木和石带更密。'),
 ('GARDEN_17','露台与泳池','从露台复查新岩面与崖顶植被的交界，检查坡面变化是否影响庭院。','原片围墙和外侧梯段有更多植物遮挡，模型边缘更齐。')],
'陆侧俯视':[
 ('SITE_13', '屋顶全貌', '沿用 14 版正圆与长弧，检查山坡与植被调整后崖顶的夜间轮廓。', '左圆檐与后檐仍有局部投影重叠。原片屋顶有更多斑驳反光，入口深浅关系也不同。'),
 ('ROOF_17', '双筒近景', '以双筒和泳池定位，检查远山变化有没有扰动屋面的轮廓。', '原片屋面更不均匀，筒口和天窗的明暗关系不同，两筒连线仍有偏角。'),
 ('APPROACH_17', '入口俯视', '从回车场侧检查坡顶边线、入户灯与屋面位置。', '回车场的铺地太亮，原片中入口下方有更深的树影。')],
'主卧':[
 ('SUITE_17', '主卧晨光', '复看窗外的海平线和露台边缘，主卧陈设保持原位。', '左侧棕榈比原片突出，窗外雾光不够强。床品为静态造型。'),
 ('SUITE_16', '主卧原机位', '对比窗面反射和外部亮度，检查山体变化是否影响主卧采光。', '原片右侧暗边更宽，栏杆与海平线的位置仍稍有偏差。'),
 ('BEDROOM', '斜看床尾', '斜看床尾，检查场外地形变化有没有改变海天线。', '原片这一帧的调光玻璃尚未全亮，模型为固定晨光。此角度也比原片偏斜。'),
 ('BALCONY_17', '阳台外看', '从室外复核玻璃反光、坡顶树冠及栏杆遮挡。', '原片下层外墙更暗，前景枝叶和露台转角仍不吻合。'),
 ('FENESTRA_17', '隔窗近看', '近看玻璃反光，检查画面右侧棕榈与窗框的关系。', '读数和纹样按画面推定，右边棕榈入画偏多，栏杆和玻璃反射仍更规整。')],
'地下车库':[
 ('BENCH_17', '工作台正面', '检查工作台、屏幕和远端灯槽。地下室的桌组和车列保持原位。', '原片的背景更密，屏幕大小、斜顶比例和地面高光仍有差别。'),
 ('GARAGE', '车库原机位', '从车库原机位看左右车列、桌组和窗带，核对外侧地形有没有挡光。', '原片中近处椅背和显示器之间更疏，窗带更倾斜。'),
 ('CARS_17', '车列侧视', '侧看车列与检测台之间的空间，车体右侧最窄余量仍为 82.4 厘米。', '车型沿用简化模型。原片车身轮廓更低，右侧还有更多车辆和设备。'),
 ('WORKSHOP_16', '工位侧看', '从工作区一侧复查车列、窗带和推车，核对地下室的入光。', '近处设备遮住部分车辆。原片车列较平直，这个斜机位适合核对空间关系。'),
 ('RAMP_17', '弯道入口', '从车道看向外坡下方，检查新山体与车道内壁的交接和灯光。', '原片镜头已进入弯道，模型入口露出更多直墙。转角后能看见的车道较短。'),
 ('DOOR_MATCH', '车库玻璃门', '临时关闭车库玻璃门，检查梯段背墙和门框。保存的门仍在通行位置。', '原片楼梯背墙和门内更暗，右侧横档与画框高低仍有出入。工程打开时门扇保持通行位置。')],
}

def load(v):
    return json.loads((folder/v/'render.json').read_text())

def verify_file(path,item,size):
    assert item['sha256']==sha256(path.read_bytes()).hexdigest(),path
    result=subprocess.check_output(['magick',str(path),'-format','%w %h %[fx:mean] %[fx:standard_deviation]','info:'],text=True)
    w,h,mean,sd=result.split()
    assert [int(w),int(h)]==size and .018<float(mean)<.96 and float(sd)>.024,(path,result)
    return [round(float(mean),5),round(float(sd),5)]

def camera_data(item):
    return {k:v for k,v in item.items() if k not in ('sha256','seconds')}

def verify(proof):
    baseline,edited=load('19'),load('20')
    hi=None if proof else load('4k')
    for rev,m in [('19',baseline),('20',edited)]:
        assert m['sha256']==sha256((root/f'build/Malibu_{rev}.blend').read_bytes()).hexdigest()
        assert m['gate']==[1440,603]
        assert set(m['plates'])=={r[0] for r in DAY+NIGHT}
    assert all(edited[k]==baseline[k] for k in ['version','samples','gate','device','seed','frame','transform'])
    if hi:
        assert hi['sha256']==edited['sha256'] and hi['gate']==[3840,1608]
        assert set(hi['plates'])==set(big)
    views=[]
    tested={}
    for group,rows in sections.items():
        for key,title,change,gap in rows:
            a=baseline['plates'][key]
            b=edited['plates'][key]
            assert camera_data(a)==camera_data(b),key
            stem=next(f for name,f,_ in DAY+NIGHT if name==key)
            assert camera(key)==b['camera'] and reference(stem)==b['reference']
            assert (root/reference(stem)).is_file()
            src=[reference(stem)]
            checks={}
            for v,m in [('19',baseline),('20',edited),('4k',hi)]:
                if v=='4k' and (not m or key not in big):continue
                p=folder/v/(key+'.png')
                if v=='19' and key not in ('LOUNGE_DAY','LOUNGE_20'):
                    p=root/'previews/revision19/19'/(key+'.png')
                item=m['plates'][key]
                assert camera_data(item)==camera_data(b),key
                checks[v]=verify_file(p,item,m['gate'])
                src.append(str(p.relative_to(root)))
            views.append(dict(group=group,id=key,title=title,src=src,night=b['night'],luma=stem in LUMA,
                              camera=b['camera'],lens=round(b['lens'],2),change=change,gap=gap))
            tested[key]=dict(reference=src[0],camera=b['camera'],night=b['night'],exposure=b['exposure'],
                             mean_and_std_by_render=checks)
    assert len(views)==len(tested)==len(DAY+NIGHT)
    report=dict(source_19=baseline['sha256'],source_20=edited['sha256'],pairs=len(views),
                reference_frames=len({v['src'][0] for v in views}),cameras=len({v['camera'] for v in views}),
                matched_settings=['pose','sensor','clip','shift','lens','frame','door','exposure','night flag',
                                  'gate','samples','seed','device','transform'],
                note='Same cameras between models. Reference frames are not warped or scored. Twilight lighting is edition-specific. Mean and standard deviation detect blank renders, not similarity.',
                resolution=edited['gate'],samples=edited['samples'],four_k=list(hi['plates']) if hi else [],
                four_k_samples=hi['samples'] if hi else None,plates=tested,passed=True)
    return views,report

def contact(views,name,keys,w,crops=None):
    # Normalize to the same gate before any detail crop.
    path=Path(os.environ.get('MALIBU_FONT',str(Path.home()/'Library/Fonts/NotoSansSC.ttf')))
    font=str(path) if path.exists() else '/System/Library/Fonts/PingFang.ttc'
    gutter=5
    W=w*3+2*gutter
    h=344 if crops else round(w*1608/3840)
    bg='#101415'
    args=['magick','-background',bg,'-font',font,'-fill','#dac7a8','-pointsize',str(round(w*.047)),
            '-gravity','West']
    def label(text,width,height):
        args.extend(['(','-size',f'{width}x{height}','xc:'+bg,'-annotate','+8+0',text,')'])
    args.append('(')
    for t in ['参考原片','19 版','20 版  ·  精修']:label(t,w+gutter,round(w*.107))
    args.extend(['+append',')'])
    args.extend(['-fill','#d2dcd9','-pointsize',str(round(w*.034))])
    for key in keys:
        v=next(x for x in views if x['id']==key)
        label(v['title']+'   /   '+key+('      同区域放大' if crops else '')+('      原片已提亮' if v['luma'] else ''),W+gutter,round(w*.081))
        args.append('(')
        for pic in v['src'][:3]:
            args.extend(['(',str(root/pic),'-strip'])
            if crops:
                x,y=crops[key]
                args.extend(['-resize','1440x603','-gravity','NorthWest','-crop',f'{w}x{h}+{x}+{y}','+repage'])
            else:
                args.extend(['-resize',f'{w}x{h}'])
            args.extend(['-gravity','West','-extent',f'{w+gutter}x{h}',')'])
        args.extend(['+append',')'])
    args.extend(['-append','-bordercolor',bg,'-border','16','-sampling-factor','4:4:4','-quality','94',str(folder/name)])
    subprocess.run(args,check=True)

def main():
    proof='--proof' in sys.argv
    views,report=verify(proof)
    survey=json.loads((root/'reports/survey_20.json').read_text())
    versions=['19','20']
    assert survey['passed'] and all(survey[i]['sha256']==report['source_'+i] for i in versions)
    for name,digest in survey['references'].items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
    feet=[json.loads((root/f'reports/feet_{rev}.json').read_text())['views'] for rev in versions]
    for v in views:
        key=v['id']
        if key in ('EXT_PULLBACK','F004'):
            pts=[(survey[i]['fascia'] if key=='F004' else survey[i]['skyline']['independent'])['cuts'] for i in versions]
            v['cuts']=[[[z['x'],z['reference']]for z in pts[0]]]+[[[z['x'],z['projected']]for z in rows]for rows in pts]
        if key in ('EXT_BUTTRESS','EXT_NEAR'):
            rows=[d[key][-1] for d in feet]
            v['cuts']=[[[rows[1]['model'][0],rows[1]['film_y']]]]+[[x['model']]for x in rows]
    template=Path(__file__).with_suffix('.html').read_text()
    (root/'水幕与岩层.html').write_text(template.replace('__PLATES__',json.dumps(views,ensure_ascii=False)))
    if not proof:
        (root/'reports/plates_20.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if '--page-only' not in sys.argv:
        contact(views,'compare.jpg',['CASCADE_17','HALL_18','LOUNGE_20','F004','EXT_PULLBACK','F032'],540)
        crops={'CASCADE_17':(212,12),'F004':(752,0),'EXT_PULLBACK':(378,254)}
        contact(views,'details.jpg',list(crops),688,crops)
        contact(views,'water.jpg',[v['id'] for v in views if v['group']=='水幕与悬梯'],612)
        contact(views,'coast.jpg',[v['id'] for v in views if v['group']=='悬崖岩层'],612)
    print('verified',report['pairs'],'pairs,',report['reference_frames'],'references,',report['cameras'],'cameras,',len(report['four_k']),'4K')
if __name__=='__main__':main()
