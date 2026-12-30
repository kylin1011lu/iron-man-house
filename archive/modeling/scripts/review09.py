"""Compare the film and the two registered roof revisions in a local HTML file."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import review08 as prior

ROOT = prior.ROOT
REV = 'previews/revision09'
SEA_FOCUS = [0, 0, 1370, 572]
# This rectangle is local to SITE_DETAIL, not to the full 3840 x 1608 frame.
RISE = [365, 83, 720, 322]


def collect():
    data = prior.collect()
    shots = {v['id']: v for v in data['views']}
    for key, view in shots.items():
        view['prev'] = view['latest']
        view['latest'] = f'{REV}/{key}.png'

    # The far lip is the lower edge of the white fascia above the window band.
    # Both sea shots use the same tracing in core.png coordinates.
    upper = ('arc', 'M137 215 C327 211 496 220 690 242')
    for key in ('core', 'EXT_NEAR'):
        shots[key]['paths'] = [upper, *shots[key]['paths']]
    core = shots['core']
    core.update(focus=SEA_FOCUS, text='从左向右看上檐怎样缓缓降到近筒旁。再沿中间薄檐、前方宽檐各看一遍，留意两道檐之间的暗窗。')

    site = shots['EXT_SITE']
    site.update(prevDetail=site['detail'], detail=f'{REV}/SITE_DETAIL.png',
                detailBox=site['focus'], text='从陆侧看两筒之间横向延伸的屋面，再看下层月牙的两端。电影画面为提亮夜景，模型为日景。')
    x, y, w, h = RISE
    ox, oy, dw, dh = site['detailBox']
    assert 0 <= x < x + w <= dw and 0 <= y < y + h <= dh
    rise = dict(site, id='EXT_SITE_rise', name='筒旁局部',
                focus=[ox + x, oy + y, w, h],
                text='看远筒右侧到棕榈树影之间的屋面。选「08 / 09」左右拖动，观察 08 版的小突起处怎样过渡。')
    core['sameLight']=f'{REV}/CORE_LIGHT08.png'
    rise['sameLight']=f'{REV}/SITE_LIGHT08.png'
    data['views'] = [core, rise, shots['F032'], site, shots['EXT_SITE_fixed'],
                     shots['EXT_BUTTRESS'], shots['EXT_NEAR']]

    roof, approach, _ = data['refs']
    data['refs'] = [
        dict(core, name='海侧 · 三道檐口',
             text='上檐与前檐用青绿色标出。粉色薄檐从左边伸到近筒脚下，两侧的窗带逐渐收窄。'),
        dict(site, name='陆侧 · 筒间曲面',
             text='青绿色虚线沿屋面横穿两筒之间。近筒下方的粉色轮廓是入口上方的月牙。'),
        roof, approach,
    ]
    for ref in data['refs']:
        for key in ('prev', 'latest', 'prevDetail', 'detail', 'detailBox'):
            ref.pop(key, None)
    data['model'] = [
        dict(name='08 版 · 分色图', path=f'{prior.REV}/COLOR_DETAIL.png'),
        dict(name='09 版 · 分色图', path=f'{REV}/COLOR_DETAIL.png'),
        dict(name='09 版 · 筒间斜俯视', path=f'{REV}/DETAIL.png'),
        dict(name='09 版 · 屋顶俯视', path=f'{REV}/PLAN.png'),
    ]
    data['blend'] = 'build/Malibu_09.blend'
    return data


def layout():
    page = prior.layout()
    header = page[:page.index('<section id="reading">')]
    header = (header.replace('08 · 筒间曲面', '09 · 屋面精修')
              .replace('<span>08</span>筒间曲面', '<span>09</span>屋面精修')
              .replace('08 工程 ↓', '09 工程 ↓')
              .replace('双筒与月牙.html">07 版', '筒间曲面.html">08 版')
              .replace('原片 / 08', '原片 / 09').replace('原片 / 07', '原片 / 08')
              .replace('07 / 08', '08 / 09')
              .replace('#references{grid-template-columns:repeat(3,', '#references{grid-template-columns:repeat(2,')
              .replace('曲面走向</span>', '屋面与檐口</span>')
              .replace('独立筒口</span>', '圆筒</span>')
              .replace('下层月牙</span>', '薄檐或月牙</span>'))
    header=header.replace('<button id="v56">08 / 09</button>',
       '<button id="v56">08 / 09</button><button id="same" hidden>08 / 09 同光</button>')
    header=header.replace('<div id="board"', '<p id="sameNote" hidden>两版均使用 08 版的日照。拖动分隔线检查几何轮廓，下方三张图保留各版原有光线。</p><div id="board"')
    sections = '''<section id="reading">
<div class="row"><h2>海侧檐口与陆侧屋面</h2><button id="showLines" aria-pressed="true">隐藏判读线</button></div>
<p>实线沿可辨认的边缘绘制，虚线表示推测的走向。陆侧的青绿色箭头指示屋面延伸方向。</p>
<div id="references" class="duo"></div>
<p>按 3840 像素宽的海侧画面，在原片中手工标记 46 个可辨认的檐口位置，再从相同机位测量模型。上檐的平均纵向偏差由 36.6 降到 1.4 像素，薄檐由 2.1 降到 1.5 像素，前檐由 7.5 降到 0.5 像素。数据只覆盖所选下缘，无法代表整栋房子的还原程度。<a href="reports/profiles_09.json">查看采样点 ↗</a></p>
<p>陆侧筒旁局部用同一对横坐标比较轮廓。相对两端连线，最高处从约 18 像素降到约 2 像素。09 版调整了日照角度和强度，选「08 / 09 同光」可以单看几何变化。</p>
</section>
<section id="modelViews">
<div class="row"><h2>08 与 09 分色对照</h2><a href="previews/revision09/SITE_DETAIL.png">09 陆侧原幅局部 ↗</a></div>
<p>橙色是筒壁，青绿色是两侧相通的屋面，粉色是入口上方的下层月牙。下排两个角度用来检查曲面的空间关系。</p>
<div class="duo" id="modelGrid"></div>
</section>
'''
    # Keep the previous page's controls. Map each source image to its actual
    # rectangle in the shared frame, including nested crops of SITE_DETAIL.
    paint = """function paint(parent,v,key,enlarge=false,mark=false){
  const [ox,oy,bw,bh]=v.box;
  const view=enlarge && v.focus ? v.focus:[0,0,bw,bh];
  const [x,y,w,h]=view;
  const detail=enlarge && nativeDetail(v,key);
  const fullFilm=key==='film' && v.id!=='core';
  const [sx,sy,sw,sh]=detail?v.detailBox:fullFilm?[-ox,-oy,3840,1608]:[0,0,bw,bh];
  parent.replaceChildren();
  const img=el('img',parent);
  img.src=detail||v[key];img.alt=v.name+' · '+labels[key];
  img.style.cssText='position:absolute;width:'+100*sw/w+'%;height:'+100*sh/h+'%;left:'+100*(sx-x)/w+'%;top:'+100*(sy-y)/h+'%';
  if(mark)lines(parent,v,view);
  return w/h;
}
"""
    tail = page[page.index('</main>'):page.index('function paint(')] + paint + page[page.index('function tile('):]
    tail = (tail.replace("prev:'07 版',latest:'08 版'", "prev:'08 版',latest:'09 版'")
            .replace('reference||v.id==="EXT_SITE"', 'true')
            .replace("v.id.replace('_fixed','')", "v.id.replace(/_(fixed|rise)$/,'')"))
    tail=(tail.replace("const modes={", "const modes={same:['prev','latest'],")
        .replace("  const [a,b]=modes[mode];", """  if(mode==='same'&&!shot.sameLight)mode='v06';
  const [a,b]=modes[mode];
  const equal=mode==='same'&&!trace;
  $('same').hidden=!shot.sameLight;
  $('sameNote').hidden=!equal;
  const fixed=equal&&shot.id==='EXT_SITE_rise';
  if(fixed)zoom=true;
  const rightView=equal?{...shot,[fixed?'detail':'latest']:shot.sameLight}:shot;""")
        .replace("paint($('back'),shot,b,zoom);", "paint($('back'),rightView,b,zoom);")
        .replace("$('right').textContent=labels[b];","$('right').textContent=equal?'09 版 · 沿用 08 日照':labels[b];")
        .replace("$('zoom').hidden=!shot.focus;", "$('zoom').hidden=!shot.focus||fixed;"))
    return header + sections + tail


if __name__ == '__main__':
    data = collect()
    files = {v['film'] for v in data['views'] + data['refs']}
    files.update(v[k] for v in data['views'] for k in ('prev', 'latest', 'prevDetail', 'detail') if k in v)
    files.update(m['path'] for m in data['model'])
    files.add(data['blend'])
    files.update(v['sameLight'] for v in data['views'] if 'sameLight' in v)
    pending = [f for f in sorted(files) if not (ROOT / f).is_file()]
    if pending:
        print('Pending:', pending)
    html = layout().replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    (ROOT / '屋面精修.html').write_text(html, encoding='utf8')
    print('Views:', len(data['views']), 'References:', len(data['refs']), 'Models:', len(data['model']))
