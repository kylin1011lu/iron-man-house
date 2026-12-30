"""Verify image pairs and create the offline comparison page and contact prints."""
from pathlib import Path
from hashlib import sha256
import json,sys,subprocess,os
sys.dont_write_bytecode=True
from plates17 import DAY,NIGHT,reference,camera,root,LUMA

folder=root/'previews/revision17'
big=['F032','F004','SUITE_17','BENCH_17','SITE_13','REVERSE_17']
# Descriptions concern the architecture. The reference frames remain intact.
sections={
'海侧外景':[
 ('F032','海湾斜视','16 的后山和树冠封住了左侧海湾。17 退开山坡，补了弯曲沙岸、断崖和近海礁石。','沙岸比原片窄，背后的山坡更陡。右侧屋顶最外点在原幅向右偏约 19.5 像素。'),
 ('COAST_16','沿岸远眺','原来左端是一道连续岩壁。现在能从低断崖上方看到海湾，岸边有几道分开的浪线。','远岸山脚的房屋较少，原片的海水更浑，近海白浪更密。'),
 ('EXT_NEAR','临海正面','原来树冠偏细，支肋附近岩层过碎。加宽棕榈叶冠，调整崖面色层，保留选定的圆檐和主弧。','泳池下方露出的石基偏多，肋间窗的阴影比原片浅。'),
 ('EXT_BUTTRESS','悬挑近景','保持悬挑和支肋位置，重做两肩坡面的矮灌木，收低岩面碎斑的反差。','两株棕榈在原片中几乎重合，模型能看见两根树干。泳池弧边也更显眼。'),
 ('GARDEN_17','泳池花园','16 的上层玻璃较平，池前坡面缺少层次。17 补了卧室窗片、栏杆反光和崖顶植被。','下层窗带、池畔石基和花池的尺度仍有出入，左侧旋梯露出偏多。'),
 ('EXT_PULLBACK','支肋下方','16 从屋脚到海边都是细碎岩纹。17 在支肋下补了几段有断口的整层砂岩。','原片崖顶更绿，主岩层顶部更平，左侧白色沉积斑更明显。'),
 ('F003','正面全景','拉远检查海湾改动对正面轮廓的影响。保留房屋比例，整理中央崖面和左端低岬。','远处树线太齐，山谷比原片浅。岩面色块和水线仍有差异。')],
'陆侧俯视':[
 ('SITE_13','屋顶全貌','16 的泳池几乎隐没在暗处。17 加强海面月光、池水反光和回车场地灯，保留 14 版屋面。','左圆檐与后檐仍有局部投影重叠。原片屋顶有更多斑驳反光，入口深浅关系也不同。'),
 ('ROOF_17','双筒近景','用双筒和泳池定位近景，观察 16 的暗部和 17 的池面、月光变化。右侧长弧形状沿用 14。','原片屋面更不均匀，筒口和天窗的明暗关系不同，两筒连线仍有偏角。'),
 ('APPROACH_17','入口俯视','16 远侧水面偏暗，车道灯不易读。17 调整月光下的波纹及两圈引导灯。','回车场的铺地太亮，原片中入口下方有更深的树影。')],
'客厅':[
 ('F004','客厅正打','16 一整片平顶，缺少原片最显眼的圆形亮口。17 在原屋面下做了铜衬漫射灯井、弧梁和画廊开口。','灯井是室内推定，外屋面未开新孔。原片窗外更亮，两边还有柱框，镜头右侧的挑廊更弯。'),
 ('ALCOVE_17','画墙与吉他','16 的画墙封到尽头。17 补了深色转角、展柜、挑檐暗缝和画廊灯带，重新排了坐具。','原片能看到更多沙发背和窗光，画幅、吉他间距、前景陈设仍有不同。'),
 ('REVERSE_17','水幕反打','16 的雕塑背后接近一面黄墙。17 让水帘出现纵向折光，降低走廊照度，整理琴台、酒柜和壁炉的层次。','原片中水幕后的悬梯更清楚，琴台前的弧形台阶更宽。中间通道与连续墙面仍有差异。'),
 ('LIVING_REVERSE','反打原机位','沿用 16 的相机切到夜光，检查水幕和右侧琴台。17 保留了雕塑轮廓，调暗正面木饰面。','雕塑比原片更靠左，水帘边界被画框截断，琴台后窗仍有较明显的蓝色。'),
 ('LIVING_REVERSE_DAY','反打日光','把两版都切回日景，单独检查饰面、石材、水纹和接缝。左侧水幕靠材料和细流显形。','原片是夜景，此组只看空间与材质。夜间明暗请看“水幕反打”。'),
 ('PIANO_17','琴台与壁炉','16 的壁炉偏白，台阶受光过匀。17 调整砖衬、火光、陈列柜玻璃和台阶边缘照明。','前景石块较大，火焰仍是造型几何。原片琴台更暗，壁炉的亮部更集中。'),
 ('LOUNGE_16','琴台原机位','沿用短片的琴台机位，查看新版柜内照明、瓶罐、木饰和壁炉内壁。','原片看向舞台的角度更低，柜体只露出一部分，琴台背景更暗。'),
 ('SETTEE_17','临窗夜景','16 的地毯和沙发受光过亮。17 收掉日光补灯，缩小局部亮区，保留弧灯和咖啡桌。','模型的顶檐露出太多，远海蓝色偏灰，缺少原片地平线上的细小光点。')],
'中庭':[
 ('CASCADE_17','水幕近景','16 水纹在暖光里消失。17 调整透明度、拉长水纹，增加下缘金属收口和卵石反光。','水幕后的踏步对比度仍偏低，卵石偏大，挡水墙偏亮。原有踏步和转台未动。'),
 ('ATRIUM_TURN','转台原机位','沿用原机位，检查透明水帘能否和背后梯段分开。17 的流痕与下缘高光更明显。','相机比原片更远，水盘在画面中能看到整个椭圆，踏步厚度和反射仍有差别。'),
 ('AXIAL_17','中庭横望','远处横看，16 的水幕边界与后墙混在一起。17 调整层次，检查新灯井和玻璃后的楼梯。','这是室内差异较大的一组。原片左上有压低的弧形挑廊，左后方更深，地面对比更强。')],
'主卧':[
 ('SUITE_17','主卧晨光','16 的床头和厚枕挡住窗面。17 调整床品高度、绒毯褶皱、脚凳和望远镜，补了分片玻璃和侧光。','左侧棕榈比原片突出，窗外雾光不够强。床品为静态造型。'),
 ('SUITE_16','主卧原机位','保留短片的卧室机位。对比深色毯、窗侧家具和遮光端窗，检查改动对旧镜头的影响。','原片右侧暗边更宽，栏杆与海平线的位置仍稍有偏差。'),
 ('BEDROOM','斜看床尾','原床头占据画面较多。17 降低软装遮挡，恢复窗边脚凳、扶手椅和深色框线。','原片这一帧的调光玻璃尚未全亮，模型为固定晨光。此角度也比原片偏斜。'),
 ('BALCONY_17','阳台外看','16 的上层室内不易辨认。17 补了窗片、床尾、双层栏杆和半透明反射。','原片下层外墙更暗，前景枝叶和露台转角仍不吻合。'),
 ('FENESTRA_17','隔窗近看','16 的整片玻璃缺少分隔。17 增加图纹屏、细框、静态读数和玻璃后的床品。','读数和纹样按画面推定，右边棕榈入画偏多，栏杆和玻璃反射仍更规整。')],
'地下车库':[
 ('BENCH_17','工作台正面','16 的工作台压住了中景。17 重新定位桌组与检测台，补了仪表、灯具、工具柜和远端灯槽。','原片的背景更密，屏幕大小、斜顶比例和地面高光仍有差别。'),
 ('GARAGE','车库原机位','沿用车库正打，检查桌组缩短后的视线和车列朝向。17 能从屏幕之间看到更多地面。','原片中近处椅背和显示器之间更疏，窗带更倾斜。'),
 ('CARS_17','车列侧视','16 的车头朝前，检测台挡住第一辆车。17 调整四车角度，缩小检测台并向工作区退让。车体右侧最窄余量为 82.4 厘米。','车型沿用简化模型。原片车身轮廓更低，右侧还有更多车辆和设备。'),
 ('WORKSHOP_16','工位侧看','沿用短片工位机位，检查仪表推车、工具柜和台灯。原本空旷的左前方增加了设备。','新设备也遮住部分车辆。原片车列较平直，这个斜机位适合核对空间关系。'),
 ('RAMP_17','弯道入口','16 的车道墙面过亮，分缝与引导光很弱。17 加深墙材，重排弯道两侧洗墙灯和窄缝。','原片镜头已进入弯道，模型入口露出更多直墙。转角后能看见的车道较短。'),
 ('DOOR_MATCH','车库玻璃门','两版拍摄时临时合上门，查看门框、扶手和下行踏步。17 只调整车库侧环境光。','原片楼梯背墙和门内更暗，右侧横档与画框高低仍有出入。工程打开时门扇保持通行位置。')]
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
    baseline,edited=load('16'),load('17')
    hi=None if proof else load('4k')
    for rev,m in [('16',baseline),('17',edited)]:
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
            for v,m in [('16',baseline),('17',edited),('4k',hi)]:
                if v=='4k' and (not m or key not in big):continue
                p=folder/v/(key+'.png')
                item=m['plates'][key]
                assert camera_data(item)==camera_data(b),key
                checks[v]=verify_file(p,item,m['gate'])
                src.append(str(p.relative_to(root)))
            views.append(dict(group=group,id=key,title=title,src=src,night=b['night'],luma=stem in LUMA,
                              camera=b['camera'],lens=round(b['lens'],2),change=change,gap=gap))
            tested[key]=dict(reference=src[0],camera=b['camera'],night=b['night'],exposure=b['exposure'],
                             mean_and_std_by_render=checks)
    assert len(views)==len(tested)==len(DAY+NIGHT)
    report=dict(source_16=baseline['sha256'],source_17=edited['sha256'],pairs=len(views),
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
    for t in ['参考原片','16 版','17 版  ·  精修']:label(t,w+gutter,round(w*.107))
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
    (root/'多角度精修.html').write_text(template.replace('__PLATES__',json.dumps(views,ensure_ascii=False)))
    if not proof:
        (root/'reports/plates_17.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if '--page-only' not in sys.argv:
        contact(views,'compare.jpg',['F032','F004','REVERSE_17','SUITE_17','BENCH_17','SITE_13'],536)
        contact(views,'coast.jpg',['EXT_NEAR','EXT_BUTTRESS','GARDEN_17','EXT_PULLBACK','F003','F032','COAST_16'],568)
        contact(views,'interior.jpg',['F004','ALCOVE_17','REVERSE_17','CASCADE_17','PIANO_17','SUITE_17','CARS_17','RAMP_17'],540)
    print('verified',report['pairs'],'pairs,',report['reference_frames'],'references,',report['cameras'],'cameras,',len(report['four_k']),'4K')
if __name__=='__main__':main()
