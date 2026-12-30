"""Verify paired full-gate views, assemble the offline slider and contact prints."""
from pathlib import Path
from hashlib import sha256
import json,sys,subprocess,os
sys.dont_write_bytecode=True
from plates18 import DAY,NIGHT,reference,camera,root,LUMA

folder=root/'previews/revision18'
big=['HALL_18','AXIAL_17','CASCADE_17','F032','EXT_PULLBACK','EXT_NEAR']
sections={
'中庭':[
 ('HALL_18','挑廊下望向水幕','17 左侧墙面一直顶到天花。18 延伸低弧挑廊，在后面留出两层竖向灯带，让石柱和地面倒影把前后景分开。','原片左侧挑廊的弧线更平缓，雕塑背后偏青，水盘在画面中占得更少。'),
 ('AXIAL_17','中庭横望 · 原机位','沿用 17 的镜头看挑廊的尽端。新檐口伸到画宽的 67%，从下方仍能看到楼梯和画墙。','柱身在这里遮去部分后排灯带，原片左后方更通透。水幕下沿还偏亮。'),
 ('TURN_18','楼梯转台与水盘','把视点移近梯段，保留踏步和转台尺寸。压暗水盘立面，加强踏步下缘与木墙的反差。','原片的踏步阴影更深，池底石子更细。近景雕塑在模型里稍靠右。'),
 ('CASCADE_17','水幕近景 · 原机位','17 水幕和背墙连成一片亮黄。18 减少正面泛光，加深下缘，沿梯段留出一条斜向暗线。','原片的水线疏密变化更大。后墙竖纹和灯光仍有些抢眼。'),
 ('ATRIUM_TURN','转台全景','从原有远机位看完整水盘，核对踏步、扶手和雕塑之间的距离。','相较原片，水盘露出更多，雕塑底座偏大，右边梯段也更显眼。'),
 ('REVERSE_17','从客厅回望中庭','左侧水幕压暗，中央隔墙回收，原先全黑的洞口变为有侧光的过道。右侧琴盖轮廓更清楚。','中间仍能看到大块木墙。原片琴台前的弧形台阶更宽，左边水幕后方有更强的背光。'),
 ('SOUTH_18','琴台、壁炉与中庭','新增稍宽的反打，检查挑廊和水盘的关系，并把壁炉完整放进画面。','模型里水幕和琴台相距更远，右侧壁炉前的陈设偏多，地面反光偏弱。'),
 ('HALL_DAY','挑廊日景 · 空间检查','与本组第一张同机位，打开日光查看新挑廊的进深、石柱位置和后墙开口。','原片为夜景。这里只核对空间，明暗请看本组第一张。')],
'海侧外景':[
 ('F032','海湾斜视','17 左上方的山崖压住了海湾。18 降低近湾山脊，向后展开缓坡、沿坡聚落和海滩，礁石之间能看到分段浪线。','沙滩偏窄，崖面比原片更暖、更陡。右侧屋顶外端仍比原片偏右约 19 像素。'),
 ('COAST_16','沿崖望向海湾','从更靠岸的位置复核远山与海岸交接。18 坡脚露出了浅海和沙带，近景海水有了多层浪线。','原片左侧岩壁有一段更平的切面，岸边白浪更细密。山腰建筑在模型里偏淡。'),
 ('F003','海上远望','核对整片岬角的天际线。18 降低左后山脊，拉开远山层次，崖脚增加深色礁石和泡沫。','左侧两道山脊交界较硬，海崖前缘更圆，缺少原片浅色的大片断层。'),
 ('EXT_PULLBACK','海侧正面远景','沿正面轴线看山谷、坡上房屋和悬挑支座。山腰增加低矮房屋，近坡加强暗色灌木。','远处几道山脊分界偏硬，原片有更多空气雾。近崖竖向纹理也更强。'),
 ('EXT_NEAR','泳池与悬挑支座','泳池石基在三条测线只差 1 至 4 像素，保留高度。加深基座石材和灌丛，修整坡面与支座的交接。','池边石带仍稍显厚重。模型的灌木更密，原片支座下方的岩石更浅。'),
 ('EXT_BUTTRESS','支肋与坡脚','近看石基、棕榈和混凝土支肋。18 让植被沿坡分布，崖面增加侵蚀形成的暗部。','池侧露石仍比原片多，棕榈较瘦，近坡的深色斑块偏密。'),
 ('GARDEN_17','泳池庭院','从露台回看坡顶和花池交界，检查加深的基座是否影响庭院轮廓。','原片围墙有更多枝叶遮挡，楼梯外侧较暗，模型的园林边缘更齐。')],
'陆侧俯视':[
 ('SITE_13', '屋顶全貌', '俯看新海岸与屋顶的交界。两版保留 14 版左侧圆檐和右侧连续弧面。', '左圆檐与后檐仍有局部投影重叠。原片屋顶有更多斑驳反光，入口深浅关系也不同。'),
 ('ROOF_17', '双筒近景', '以双筒、长弧檐口和泳池作定位，复核地形变化后屋面的夜间剪影。', '原片屋面更不均匀，筒口和天窗的明暗关系不同，两筒连线仍有偏角。'),
 ('APPROACH_17', '入口俯视', '沿用入口夜景机位，看回车场、引导灯和两侧的崖顶树冠。', '回车场的铺地太亮，原片中入口下方有更深的树影。')],
'客厅':[
 ('F004', '客厅正打', '从海景窗一侧核对灯井、转角与中庭入口。18 的低挑廊没有挡住临窗坐席。', '灯井是室内推定，外屋面未开新孔。原片窗外更亮，两边还有柱框，镜头右侧的挑廊更弯。'),
 ('ALCOVE_17', '画墙与吉他', '看画墙右边的开口。18 能看到新增挑廊的底面和转折，竖灯露出的宽度变窄。', '原片能看到更多沙发背和窗光，画幅、吉他间距、前景陈设仍有不同。'),
 ('LIVING_REVERSE', '反打原机位', '在原机位检查转角后的通道，18 缩短隔断，露出较亮的侧墙，水盘下缘也更深。', '雕塑比原片更靠左，水帘边界被画框截断，琴台后窗仍有较明显的蓝色。'),
 ('LIVING_REVERSE_DAY', '反打日光', '两版均切回日景，核对水幕下沿、琴盖与走廊开口的几何变化。', '原片是夜景，此组只看空间与材质。夜间明暗请看“水幕反打”。'),
 ('PIANO_17', '琴台与壁炉', '从侧面看调整后的琴盖与后窗之间的空隙，保留原有弧阶和壁炉。', '前景石块较大，火焰仍是造型几何。原片琴台更暗，壁炉的亮部更集中。'),
 ('LOUNGE_16', '琴台原机位', '用原来的琴台视点，检查盖板和琴身的侧影有没有挡住柜内灯光。', '原片看向舞台的角度更低，柜体只露出一部分，琴台背景更暗。'),
 ('SETTEE_17', '临窗夜景', '检查场外海岸和中庭夜光对临窗坐席的影响，沙发和弧灯的位置沿用 17。', '模型的顶檐露出太多，远海蓝色偏灰，缺少原片地平线上的细小光点。')],
'主卧':[
 ('SUITE_17', '主卧晨光', '核对更新海面后窗外的海平线和露台边缘，卧室陈设沿用 17。', '左侧棕榈比原片突出，窗外雾光不够强。床品为静态造型。'),
 ('SUITE_16', '主卧原机位', '在原机位比对窗外水色与玻璃反射，核对床尾是否挡住窗下沿。', '原片右侧暗边更宽，栏杆与海平线的位置仍稍有偏差。'),
 ('BEDROOM', '斜看床尾', '斜看床尾，检查地形调整是否改变视野内的海天线。', '原片这一帧的调光玻璃尚未全亮，模型为固定晨光。此角度也比原片偏斜。'),
 ('BALCONY_17', '阳台外看', '从室外复核坡顶树冠、栏杆与卧室窗前的遮挡。', '原片下层外墙更暗，前景枝叶和露台转角仍不吻合。'),
 ('FENESTRA_17', '隔窗近看', '从近处看调整海面后的玻璃反光，框线和卧室位置保留。', '读数和纹样按画面推定，右边棕榈入画偏多，栏杆和玻璃反射仍更规整。')],
'地下车库':[
 ('BENCH_17', '工作台正面', '检查工作台、屏幕和远端灯槽。地下室的桌组和车列保持原位。', '原片的背景更密，屏幕大小、斜顶比例和地面高光仍有差别。'),
 ('GARAGE', '车库原机位', '从车库原机位看左右车列、桌组和窗带，核对外侧地形有没有挡光。', '原片中近处椅背和显示器之间更疏，窗带更倾斜。'),
 ('CARS_17', '车列侧视', '侧看车列与检测台之间的空间，车体右侧最窄余量仍为 82.4 厘米。', '车型沿用简化模型。原片车身轮廓更低，右侧还有更多车辆和设备。'),
 ('WORKSHOP_16', '工位侧看', '从工作区一侧复查车列、窗带和推车，核对地下室的入光。', '新设备也遮住部分车辆。原片车列较平直，这个斜机位适合核对空间关系。'),
 ('RAMP_17', '弯道入口', '从车道看向外坡下方，检查新山体与车道内壁的交接和灯光。', '原片镜头已进入弯道，模型入口露出更多直墙。转角后能看见的车道较短。'),
 ('DOOR_MATCH', '车库玻璃门', '两版拍摄时临时合门。18 的木饰面从玻璃后透出，原有下行踏步和扶手保持原位。', '原片楼梯背墙和门内更暗，右侧横档与画框高低仍有出入。工程打开时门扇保持通行位置。')],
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
    baseline,edited=load('17'),load('18')
    hi=None if proof else load('4k')
    for rev,m in [('17',baseline),('18',edited)]:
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
            for v,m in [('17',baseline),('18',edited),('4k',hi)]:
                if v=='4k' and (not m or key not in big):continue
                p=folder/v/(key+'.png')
                if v=='17' and not p.exists():
                    p=root/'previews/revision17/17'/(key+'.png')
                item=m['plates'][key]
                assert camera_data(item)==camera_data(b),key
                checks[v]=verify_file(p,item,m['gate'])
                src.append(str(p.relative_to(root)))
            views.append(dict(group=group,id=key,title=title,src=src,night=b['night'],luma=stem in LUMA,
                              camera=b['camera'],lens=round(b['lens'],2),change=change,gap=gap))
            tested[key]=dict(reference=src[0],camera=b['camera'],night=b['night'],exposure=b['exposure'],
                             mean_and_std_by_render=checks)
    assert len(views)==len(tested)==len(DAY+NIGHT)
    report=dict(source_17=baseline['sha256'],source_18=edited['sha256'],pairs=len(views),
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
    for t in ['参考原片','17 版','18 版  ·  精修']:label(t,w+gutter,round(w*.107))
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
    template=Path(__file__).with_suffix('.html').read_text()
    (root/'中庭与海岸.html').write_text(template.replace('__PLATES__',json.dumps(views,ensure_ascii=False)))
    if not proof:
        (root/'reports/plates_18.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if '--page-only' not in sys.argv:
        contact(views,'compare.jpg',['HALL_18','AXIAL_17','REVERSE_17','F032','EXT_PULLBACK','EXT_NEAR'],536)
        contact(views,'court.jpg',[v['id'] for v in views if v['group']=='中庭'],612)
        contact(views,'coast.jpg',[v['id'] for v in views if v['group']=='海侧外景'],612)
    print('verified',report['pairs'],'pairs,',report['reference_frames'],'references,',report['cameras'],'cameras,',len(report['four_k']),'4K')
if __name__=='__main__':main()
