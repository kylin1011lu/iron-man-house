"""Full-frame reference comparisons with optional, model-specific measurements."""
from pathlib import Path
from hashlib import sha256
import json,sys,subprocess,os
sys.dont_write_bytecode=True
from plates19 import DAY,NIGHT,reference,camera,root,LUMA

folder=root/'previews/revision19'
big=['SALON_19','REVERSE_17','PIANO_17','EXT_PULLBACK','F003','F032']
sections={
'客厅反打':[
 ('REVERSE_17','水幕与琴台 · 原机位','用原机位看琴台弧阶怎样接到过道。18 版的台阶缩在壁炉一侧，19 版把台阶向左展开，缩短中央隔墙。台阶可见跨度从画宽的 35.6% 增至 46.4%。','水幕后面的楼梯在原片里露出更多。琴台前阶的起点还可向左，壁炉右缘在这个角度有裁切。'),
 ('SALON_19','水幕、琴台与壁炉','补一台广角相机，让两版都能看到水盘、短梯、琴台和壁炉。新地台向水幕一侧伸出，钢琴移到柜前，背后加低矮透光石板。','原片左侧悬梯的斜线更长，琴台顶面更暗。模型露出的圆形灯井偏大。'),
 ('SOUTH_18','从中庭看壁炉','在 18 的广角机位核对壁炉两侧和弧阶末端。琴台阶面与壁炉石基按各自轮廓收口。','原片左边石阶与琴台更近，中央地坪露出的面积更小。前景石块和右端陈设也不同。'),
 ('LIVING_REVERSE','反打 · 早期机位','沿用短片反打，检查新回墙、陈列柜与琴台。18 里大块深色木墙收窄，钢琴后露出一条浅色石带。','雕塑的位置比原片靠左，水盘左边缘出画。近处弧阶延伸到了右边框。'),
 ('PIANO_17','琴台近景','调整酒柜的角度和高度，收小钢琴背后的蓝色窗面。低石带衬出琴腿，四条顶灯在新吊顶下排开。','琴台前沿离镜头较近，近景能看到的踏步级数少于原片。壁炉开口较宽，火焰为静态造型。'),
 ('LOUNGE_16','琴台与壁炉侧视','用短片机位检查琴凳与酒柜之间的距离，以及地台转角和炉台的连接。','原片琴身后侧较暗，柜体只露出局部。模型的亮条更整齐，右边还能看到一点窗外。'),
 ('SALON_DAY','补拍广角 · 日景','与本组第二张使用相同相机。日光下能分辨中央弧墙、柜子侧板和围绕地台的四级踏步。','原片为夜景，日景仅用于比较空间和遮挡。灯光请看同机位夜景。'),
 ('LIVING_REVERSE_DAY','原机位 · 日景','从原日景机位检查中央隔断的进深。两版使用同一曝光，便于判断台面和入口的实际变化。','日光让地坪亮得多。原片里琴台背后几乎看不到海景。')],
'海岸远山':[
 ('EXT_PULLBACK','远山与海崖','压低左侧挡在远山前面的山脊，把谷口移回住宅后方。另选 12 列核对原幅轮廓，平均高度偏差从 46.7 降到 13.8 像素。','谷口右坡仍偏高，12 列中最大偏差为 42 像素。崖面岩层的细碎纹理比原片密。'),
 ('F003','海上远望','拉远观察山谷、海岬和浪线。左侧陡直分界减弱，中间的低丘变浅，林冠降低后能看见坡上房屋。','原片左侧坡脚有更长的浅滩，崖面层理更平，前缘岩色也更浅。'),
 ('F032','海湾斜视','保留 18 版的海湾开口，重排崖面岩层与坡积物，消减饱和的橙色。检查远山在屋顶两边的衔接。','原片沙带更宽，左崖更平。右侧悬挑投影仍偏右约 19 像素，第六根支肋的遮挡也有细微变化。'),
 ('COAST_16','沿海岸望向山腰','从侧面观察山腰雾色与沿坡聚落，保留 18 版的浅水和礁石浪线。','山腰附近仍有一段偏陡的接缝。原片山上建筑更密，近崖斜坡的层次更清楚。'),
 ('EXT_NEAR','泳池与支座','在石基下方减薄灌木，露出更多坡面。石带三处可见高度为 67、86、94 像素，原片约 69、85、96。','正面支肋下缘更接近原片，池边石材仍然偏亮，棕榈树形也偏瘦。'),
 ('EXT_BUTTRESS','支肋斜视','坡面遮挡变化后，最右边第六根支肋比 18 多露约 10 像素。支肋本体和入岩深度未动。可点「测点」查看下缘位置。','此处下缘在原幅比原片低 9 像素，18 版高 1 像素。六根平均绝对偏差从 6.50 增至 7.83 像素。'),
 ('GARDEN_17','露台与泳池','从露台近看园林和山坡的交界，检查坡顶灌木调整后是否影响庭院。','原片围墙和外侧梯段有更多植物遮挡，模型边缘更齐。')],
'中庭':[
 ('HALL_18','挑廊下看水幕','加强水幕后方的冷色反射，检查琴台改动是否挡住另一边的画墙和悬梯。','原片地面反射更碎，挑廊右端转折更柔和。水幕的亮部比原片集中。'),
 ('AXIAL_17','中庭横望','用原 17 机位复看石柱、挑廊与悬梯。18 的挑廊和立柱尺寸不动。','柱子仍然遮住部分后排灯光。原片水幕稍暗，梯段轮廓更突出。'),
 ('TURN_18','短梯与转台','改变短梯立面的石材，让踏面与立面分开。复查水盘边缘、墙面与转台的连接。','原片的扶手背墙更暗，水盘里的卵石更小。'),
 ('CASCADE_17','水幕近景','比较水幕背光和楼梯下缘，确认亮部与雕塑轮廓能分开。','水纹仍偏整齐，原片梯下阴影更重。'),
 ('ATRIUM_TURN','转台全景','从旧机位看亮部和水盘边缘，检查过道一侧的梯级材质。','原片的画面更紧，模型里露出的水盘和底座偏大。'),
 ('HALL_DAY','挑廊日景','沿用 18 日景，检查中庭采光和挑廊转折。','原片为夜景。该图用于检查建模，亮度请参考同机位夜景。')],
'客厅正打':[
 ('F004', '客厅正打', '从客厅正面看左下角新琴台的外缘。前阶与地毯分开，原灯井、画墙和临窗沙发保留。', '左下露出的琴台比 18 多。原片窗外更亮，客厅顶面更暗。'),
 ('ALCOVE_17', '画墙与吉他', '回看新地台对画墙、吉他与入口的遮挡，主要陈设仍沿用 18。', '原片能看到更多沙发背和窗光，画幅、吉他间距、前景陈设仍有不同。'),
 ('SETTEE_17', '临窗夜景', '复核琴台夜灯在窗边的反射与坐席明暗。', '弧灯造型仍有差异，原片窗外有细小远光，模型海面偏灰。')],
'陆侧俯视':[
 ('SITE_13', '屋顶全貌', '沿用 14 版正圆与长弧，检查山坡与植被调整后崖顶的夜间轮廓。', '左圆檐与后檐仍有局部投影重叠。原片屋顶有更多斑驳反光，入口深浅关系也不同。'),
 ('ROOF_17', '双筒近景', '以双筒和泳池定位，检查远山变化有没有扰动屋面的轮廓。', '原片屋面更不均匀，筒口和天窗的明暗关系不同，两筒连线仍有偏角。'),
 ('APPROACH_17', '入口俯视', '从回车场侧检查坡顶边线、入户灯与屋面位置。', '回车场的铺地太亮，原片中入口下方有更深的树影。')],
'主卧':[
 ('SUITE_17', '主卧晨光', '复看窗外的海平线和露台边缘，主卧陈设沿用 18。', '左侧棕榈比原片突出，窗外雾光不够强。床品为静态造型。'),
 ('SUITE_16', '主卧原机位', '对比窗面反射和外部亮度，检查山体变化是否影响主卧采光。', '原片右侧暗边更宽，栏杆与海平线的位置仍稍有偏差。'),
 ('BEDROOM', '斜看床尾', '斜看床尾，检查场外地形变化有没有改变海天线。', '原片这一帧的调光玻璃尚未全亮，模型为固定晨光。此角度也比原片偏斜。'),
 ('BALCONY_17', '阳台外看', '从室外复核玻璃反光、坡顶树冠及栏杆遮挡。', '原片下层外墙更暗，前景枝叶和露台转角仍不吻合。'),
 ('FENESTRA_17', '隔窗近看', '近看玻璃反光，检查画面右侧棕榈与窗框的关系。', '读数和纹样按画面推定，右边棕榈入画偏多，栏杆和玻璃反射仍更规整。')],
'地下车库':[
 ('BENCH_17', '工作台正面', '检查工作台、屏幕和远端灯槽。地下室的桌组和车列保持原位。', '原片的背景更密，屏幕大小、斜顶比例和地面高光仍有差别。'),
 ('GARAGE', '车库原机位', '从车库原机位看左右车列、桌组和窗带，核对外侧地形有没有挡光。', '原片中近处椅背和显示器之间更疏，窗带更倾斜。'),
 ('CARS_17', '车列侧视', '侧看车列与检测台之间的空间，车体右侧最窄余量仍为 82.4 厘米。', '车型沿用简化模型。原片车身轮廓更低，右侧还有更多车辆和设备。'),
 ('WORKSHOP_16', '工位侧看', '从工作区一侧复查车列、窗带和推车，核对地下室的入光。', '新设备也遮住部分车辆。原片车列较平直，这个斜机位适合核对空间关系。'),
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
    baseline,edited=load('18'),load('19')
    hi=None if proof else load('4k')
    for rev,m in [('18',baseline),('19',edited)]:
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
            for v,m in [('18',baseline),('19',edited),('4k',hi)]:
                if v=='4k' and (not m or key not in big):continue
                p=folder/v/(key+'.png')
                if v=='18' and key not in ('SALON_DAY','SALON_19'):
                    p=root/'previews/revision18/18'/(key+'.png')
                item=m['plates'][key]
                assert camera_data(item)==camera_data(b),key
                checks[v]=verify_file(p,item,m['gate'])
                src.append(str(p.relative_to(root)))
            views.append(dict(group=group,id=key,title=title,src=src,night=b['night'],luma=stem in LUMA,
                              camera=b['camera'],lens=round(b['lens'],2),change=change,gap=gap))
            tested[key]=dict(reference=src[0],camera=b['camera'],night=b['night'],exposure=b['exposure'],
                             mean_and_std_by_render=checks)
    assert len(views)==len(tested)==len(DAY+NIGHT)
    report=dict(source_18=baseline['sha256'],source_19=edited['sha256'],pairs=len(views),
                reference_frames=len({v['src'][0] for v in views}),cameras=len({v['camera'] for v in views}),
                matched_settings=['pose','sensor','clip','shift','lens','frame','door','exposure','night flag',
                                  'gate','samples','seed','device','transform'],
                note='Same cameras between models. Reference frames are not warped or scored. Twilight lighting is edition-specific. Mean and standard deviation detect blank renders, not similarity.',
                resolution=edited['gate'],samples=edited['samples'],four_k=list(hi['plates']) if hi else [],
                four_k_samples=hi['samples'] if hi else None,plates=tested,passed=True)
    return views,report

def contact(views,name,keys,w):
    # Lay out uncropped frame triplets, one shared heading per column.
    path=Path(os.environ.get('MALIBU_FONT',str(Path.home()/'Library/Fonts/NotoSansSC.ttf')))
    font=str(path) if path.exists() else '/System/Library/Fonts/PingFang.ttc'
    gutter=5
    W=w*3+2*gutter
    h=round(w*1608/3840)
    bg='#101415'
    args=['magick','-background',bg,'-font',font,'-fill','#dac7a8','-pointsize',str(round(w*.047)),
            '-gravity','West']
    def label(text,width,height):
        args.extend(['(','-size',f'{width}x{height}','xc:'+bg,'-annotate','+8+0',text,')'])
    args.append('(')
    for t in ['参考原片','18 版','19 版  ·  精修']:label(t,w+gutter,round(w*.107))
    args.extend(['+append',')'])
    args.extend(['-fill','#d2dcd9','-pointsize',str(round(w*.034))])
    for key in keys:
        v=next(x for x in views if x['id']==key)
        label(v['title']+'   /   '+key+('      原片已提亮' if v['luma'] else ''),W+gutter,round(w*.081))
        args.append('(')
        for pic in v['src'][:3]:
            args.extend(['(',str(root/pic),'-strip','-resize',f'{w}x{h}','-gravity','West','-extent',f'{w+gutter}x{h}',')'])
        args.extend(['+append',')'])
    args.extend(['-append','-bordercolor',bg,'-border','16','-sampling-factor','4:4:4','-quality','94',str(folder/name)])
    subprocess.run(args,check=True)

def main():
    proof='--proof' in sys.argv
    views,report=verify(proof)
    survey=json.loads((root/'reports/survey_19.json').read_text())
    assert survey['passed'] and all(survey[i]['sha256']==report['source_'+i] for i in ['18','19'])
    assert survey['reference_sha256']==sha256((root/survey['reference']).read_bytes()).hexdigest()
    feet=[json.loads((root/f'reports/feet_{rev}.json').read_text())['views']['EXT_BUTTRESS'][-1] for rev in ['18','19']]
    for v in views:
        key=v['id']
        if key in ('REVERSE_17','SOUTH_18'):
            data=[survey[i]['steps'][key] for i in ['18','19']]
            v['spans']=[None]+[[z['left_x']-.002,z['right_x']+.002]for z in data]
        if key=='EXT_PULLBACK':
            pts=[survey[i]['skyline']['independent']['cuts']for i in ['18','19']]
            v['cuts']=[[[z['x'],z['reference']]for z in pts[0]]]+[[[z['x'],z['projected']]for z in rows]for rows in pts]
        if key=='EXT_BUTTRESS':
            v['cuts']=[[[feet[1]['model'][0],feet[1]['film_y']]]]+[[x['model']]for x in feet]
    template=Path(__file__).with_suffix('.html').read_text()
    (root/'客厅与远山.html').write_text(template.replace('__PLATES__',json.dumps(views,ensure_ascii=False)))
    if not proof:
        (root/'reports/plates_19.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if '--page-only' not in sys.argv:
        contact(views,'compare.jpg',['REVERSE_17','SALON_19','PIANO_17','EXT_PULLBACK','F003','F032'],540)
        contact(views,'salon.jpg',[v['id'] for v in views if v['group']=='客厅反打'],612)
        contact(views,'coast.jpg',[v['id'] for v in views if v['group']=='海岸远山'],612)
    print('verified',report['pairs'],'pairs,',report['reference_frames'],'references,',report['cameras'],'cameras,',len(report['four_k']),'4K')
if __name__=='__main__':main()
