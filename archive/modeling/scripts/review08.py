"""Local film / 07 / 08 split view. Run after rendering the registered shots."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import review07 as prior

ROOT = prior.ROOT
REV = 'previews/revision08'

# Coordinates relative to the film offsets in review07. The dashed curve is
# a reading direction across the surface, not a physical joint in the roof.
CROSSING = {
    'EXT_SITE': (
        'M126 210 C320 194 404 256 570 251 S780 206 938 218',
        'M155 189 L126 210 L159 227 M906 194 L938 218 L901 236',
    ),
    'EXT_APPROACH': (
        'M131 174 C300 159 398 222 552 217 S788 167 947 179',
        'M160 153 L131 174 L164 191 M915 155 L947 179 L910 197',
    ),
    'EXT_ROOF': (
        'M132 274 C321 248 453 351 658 322 S887 224 1071 239',
        'M161 251 L132 274 L166 289 M1039 215 L1071 239 L1034 257',
    ),
}


def land_marks(view):
    # Keep each *rim* from the earlier tracing. Discard both longitudinal
    # connector lines and leave the interval between the drums clear.
    rim_a, rim_b, *_ = view['paths']
    across, tips = CROSSING[view['id'].removesuffix('_fixed')]
    moon = [(kind.replace('arc', 'shelf'), d)
            for kind, d in view['paths'] if kind.startswith('arc')]
    return [rim_a, rim_b, ('arc?', across), ('arc', tips), *moon]


def collect():
    data = prior.collect()
    for v in data['views']:
        v['prev'] = v['latest']
        v['latest'] = f"{REV}/{v['id']}.png"
        if v['id'].startswith('EXT_SITE'):
            v['paths'] = land_marks(v)
        if v['id'] == 'EXT_SITE':
            v['prevDetail'] = v['detail']
            v['detail'] = f'{REV}/SITE_DETAIL.png'
            v['text'] = '两座圆筒各自独立。屋面从画面左侧穿过两筒之间，平滑接入右侧大顶。下层月牙从近筒脚下露出。原片为提亮夜景，模型为日景。'
        elif v['id'] == 'EXT_SITE_fixed':
            v['text'] = '保留早期工程的俯视相机，检查筒身是否分开、曲面能否横向贯通。这个角度与原片取景有差别。'
        elif v['id'] == 'F032':
            v['text'] = '从斜侧看两道独立筒壁，再沿近筒后方的曲面追到右侧大顶。'

    for v, (name, text) in zip(data['refs'], [
        ('两道筒口', '先看两个圆口各自的边缘，留意它们之间可见的屋面。'),
        ('横向曲面', '沿青绿色箭头从左向右看，屋面从两个圆筒之间通过。'),
        ('下层月牙', '近筒脚下的月牙低于横向曲面，右端逐渐被上层大顶遮住。'),
    ]):
        v['paths'] = land_marks(v)
        v.update(name=name, text=text)
    data['model'] = [
        dict(name='07 版 · 分色图', path=f'{REV}/07-COLOR_DETAIL.png',
             note='两筒之间的橙色筒壁挡住了左右两片屋面。'),
        dict(name='08 版 · 分色图', path=f'{REV}/COLOR_DETAIL.png',
             note='橙色只标两座独立圆筒，青绿色标出横向贯通的曲面。粉色标出下层月牙。'),
        dict(name='08 版 · 筒间斜俯视', path=f'{REV}/DETAIL.png'),
        dict(name='08 版 · 屋顶俯视', path=f'{REV}/PLAN.png'),
    ]
    data['blend'] = 'build/Malibu_08.blend'
    return data


def layout():
    # Use the same controls, slider, clipping and anchor behaviour as 07.
    page = prior.layout()
    header = page[:page.index('<section id="reading">')]
    header = (header.replace('07 · 双筒与月牙', '08 · 筒间曲面')
              .replace('<span>07</span>双筒与月牙', '<span>08</span>筒间曲面')
              .replace('07 工程 ↓', '08 工程 ↓')
              .replace('屋面与双弧.html">06 版', '双筒与月牙.html">07 版')
              .replace('原片 / 07', '原片 / 08').replace('原片 / 06', '原片 / 07')
              .replace('06 / 07', '07 / 08')
              .replace('双筒与月牙分色图', '分色对照')
              .replace('下层月牙</span>', '曲面走向</span>')
              .replace('相连筒身</span>', '独立筒口</span>')
              .replace('左侧圆顶</span>', '下层月牙</span>')
              .replace('推定连接', '推测走向'))
    sections = '''<section id="reading">
<div class="row"><h2>沿着屋面穿过两筒之间</h2><button id="showLines" aria-pressed="true">隐藏判读线</button></div>
<p>青绿色箭头示意曲面的延伸方向。橙色分别描出两个筒口，粉色勾出下层月牙。阴影与遮挡处的形状按多帧画面推断。</p>
<div id="references" class="duo"></div>
</section>
<section id="modelViews">
<div class="row"><h2>07 与 08 分色对照</h2><a href="previews/revision08/SITE_DETAIL.png">08 原幅局部 ↗</a></div>
<p>两版使用相同的机位与配色。橙色是筒壁，青绿色是屋面，粉色是下层月牙。沿青绿色从左向右看，08 版的屋面穿过两个圆筒中间。</p>
<div class="duo" id="modelGrid"></div>
<p>模型中两筒外壁相隔约 3.67 米。四条横向剖面共有 764 个采样点，均落在同一片屋面上。<a href="reports/roof_08.json">查看几何测量 ↗</a></p>
<p>屋面起伏、筒口倾角和窗框下沉深度按多个镜头估算。按 3840 像素宽的陆侧画面计算，两筒中心的上下间距约 164 像素，原片估读约 191 像素。模型中的两筒仍偏左。</p>
</section>
'''
    tail = page[page.index('</main>'):]
    tail = (tail.replace("prev:'06 版',latest:'07 版'", "prev:'07 版',latest:'08 版'")
            .replace("['下层月牙','相连筒身','左侧圆顶']", "['曲面走向','独立筒口','下层月牙']")
            .replace("key==='latest' && enlarge && v.detail", "enlarge && nativeDetail(v,key)")
            .replace("if(v.detail && key==='latest')a.href=v.detail;", "if(nativeDetail(v,key))a.href=nativeDetail(v,key);"))
    detail = """function nativeDetail(v,key){
  return key==='prev'?v.prevDetail:key==='latest'?v.detail:null;
}
"""
    # The two colour renders are native-resolution crops from the same camera.
    grid = """for(const m of model){
  const a=link($('modelGrid'),m.path,m.name);
  const img=el('img',a);img.src=m.path;img.alt=m.name;
  if(m.note)el('p',a.parentNode,'',m.note);
}
"""
    return (header + sections + tail[:tail.index('function paint(')] + detail +
            tail[tail.index('function paint('):tail.index('for(const m of model)')] +
            grid + tail[tail.index('choose(views.find'):])


if __name__ == '__main__':
    data = collect()
    files = {v['film'] for v in data['views'] + data['refs']}
    files.update(v[k] for v in data['views'] for k in ('prev', 'latest'))
    files.update(m['path'] for m in data['model'])
    files.update([data['blend'], data['views'][0]['prevDetail'], data['views'][0]['detail']])
    pending = [f for f in sorted(files) if not (ROOT / f).is_file()]
    if pending:
        print('Pending:', pending)
    html = layout().replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    html=html.replace('<nav aria-label="页面导航">','<nav aria-label="页面导航"><a href="屋面精修.html">09 屋面精修 ↗</a>')
    (ROOT / '筒间曲面.html').write_text(html, encoding='utf8')
    print('Views:', len(data['views']), 'References:', len(data['refs']), 'Models:', len(data['model']))
