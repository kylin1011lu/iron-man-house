"""Build the local 06/07 comparison using the existing split-view and film overlays."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review06 import ROOT, FILM, LUMA, CORE, SIDE, TERRACE, PAGE as PAGE06, item

FULL = [0, 0, 3840, 1608]
FOCUS = [805, 675, 1570, 921]
REV = 'previews/revision07'

# Paths are in full-resolution film pixels, relative to the crop origins in
# land_view(). Question marks mark inferred segments in shadow or occluded.
SITE = [
    ('drum', 'M415 132 C425 81 586 113 570 162 C556 217 401 186 415 132 Z'),
    ('drum', 'M378 328 C382 261 585 283 578 355 C571 430 374 395 378 328 Z'),
    ('drum', 'M415 132 Q407 165 402 199 M570 162 L571 206 M378 328 Q371 386 375 491'),
    ('drum?', 'M402 199 Q396 259 378 328 M571 206 Q527 264 578 355'),
    ('arc?', 'M375 491 Q472 465 563 445'),
    ('arc', 'M563 445 Q745 398 904 427'),
    ('arc?', 'M904 427 Q954 436 1014 438 M1014 438 Q967 444 900 461'),
    ('arc', 'M900 461 C719 507 547 560 425 687 Q376 745 366 807'),
    ('arc?', 'M366 807 Q363 766 384 684'),
    ('shelf', 'M28 350 Q231 380 326 454 M372 496 C467 610 386 747 174 819'),
    ('shelf?', 'M326 454 Q356 473 372 496'),
]
APPROACH = [
    ('drum', 'M417 94 C426 40 591 70 577 119 C566 173 402 149 417 94 Z'),
    ('drum', 'M376 296 C381 231 582 252 586 319 C585 394 376 367 376 296 Z'),
    ('drum', 'M417 94 L405 155 M577 119 L579 163 M376 296 L376 468'),
    ('drum?', 'M405 155 Q393 226 376 296 M579 163 Q527 228 586 319'),
    ('arc?', 'M376 468 Q462 434 571 413'),
    ('arc', 'M571 413 Q753 373 904 397'),
    ('arc?', 'M904 397 Q970 405 1014 412 Q956 412 894 434'),
    ('arc', 'M894 434 C715 485 552 543 441 652 Q386 713 370 798'),
    ('shelf', 'M58 332 Q203 359 322 427 M375 469 C465 590 391 740 172 818'),
    ('shelf?', 'M322 427 Q353 447 375 469'),
]
ROOF = [
    ('drum', 'M479 137 C488 62 677 93 666 163 C656 239 464 208 479 137 Z'),
    ('drum', 'M425 435 C432 330 683 366 676 471 C675 589 413 548 425 435 Z'),
    ('drum', 'M479 137 L465 219 M666 163 L667 217 M425 435 L425 666'),
    ('drum?', 'M465 219 Q427 342 425 435 M667 217 Q582 321 676 471'),
    ('arc?', 'M425 666 Q549 626 662 590'),
    ('arc', 'M662 590 Q868 523 1077 560'),
    ('arc?', 'M1077 560 Q1175 575 1230 587 Q1188 600 1129 617'),
    ('arc', 'M1129 617 C850 705 612 796 499 962'),
    ('shelf', 'M41 480 Q238 513 362 618 M425 666 Q525 781 445 954'),
    ('shelf?', 'M362 618 Q390 642 425 666'),
]


def collect():
    frames = json.loads((ROOT / 'references/index.json').read_text('utf8'))['frames']
    times = {f['id']: f['time'] for f in frames}

    def land_view(key, name, paths, text, y=705):
        return item(key, name, times[key], f'{LUMA}/{key}.jpg', FULL, paths, text,
                    focus=FOCUS if y == 705 else [805, 575, 1570, 921], offset=[905, y])

    site = land_view('EXT_SITE', '陆侧俯视', SITE,
                     '两个圆窗下的筒身直接相连。看近筒脚下的月牙，左端沿圆顶下弯，右端收进上层屋面。原片为提亮夜景，模型为日景。')
    views = [
        site,
        dict(site, id='EXT_SITE_fixed', name='原俯视机位', focus=[110, 245, 3400, 1360],
             text='保留早期工程的俯视相机。这个角度与电影取景有差别，用来检查两筒相连的部分和月牙上下的遮挡。'),
        item('F032', '斜侧双筒', times['F032'], f'{FILM}/F032.jpg',
             [1700, 110, 1100, 320], SIDE,
             '从斜侧看两只高低错开的筒口，再看它们下方的连接和中间薄檐。'),
        item('core', '海侧屋面', times['EXT_NEAR'], 'previews/audit/film/core.png',
             [0, 0, 1700, 1080], CORE,
             '近筒遮住高筒的一部分。中间薄檐在筒脚收住，檐下有一道内退的暗窗。', focus=[0, 24, 1700, 612]),
        item('EXT_BUTTRESS', '露台双弧', times['EXT_BUTTRESS'], f'{FILM}/EXT_BUTTRESS.jpg',
             [1280, 120, 1460, 858], TERRACE,
             '海侧露台的窄弧从花池旁抬起，宽檐圆头向下兜住。这里与陆侧入口的月牙分处两侧。', focus=[186, 290, 1274, 530]),
        item('EXT_NEAR', '海侧全景', times['EXT_NEAR'], f'{FILM}/EXT_NEAR.jpg',
             FULL, CORE, '从海侧看两筒与两翼的高度关系，再沿大檐检查露台的收边。', offset=[1670, 265]),
    ]
    for v in views:
        v['prev'] = f"previews/revision06/{v['id']}.png"
        v['latest'] = f"{REV}/{v['id']}.png"
    site['detail'] = f'{REV}/SITE_DETAIL.png'
    refs = [
        land_view('EXT_ROOF', '近筒脚下', ROOF,
                  '沿近筒的亮边往下看，月牙内弧藏在筒脚阴影里。', y=605),
        land_view('EXT_APPROACH', '月牙外檐', APPROACH,
                  '沿入口玻璃上方的亮边向右看，下层月牙逐渐收窄。'),
        dict(site, name='双筒与圆顶', text='从两个采光口之间的连接处向下看，左侧圆顶遮住月牙的一端。'),
    ]
    return dict(views=views, refs=refs, model=[
        dict(name='陆侧分色图', path=f'{REV}/COLOR.png'),
        dict(name='陆侧日景', path=f'{REV}/EXT_SITE.png'),
        dict(name='筒身接合斜俯视', path=f'{REV}/DETAIL.png'),
        dict(name='屋顶俯视', path=f'{REV}/PLAN.png'),
    ], blend='build/Malibu_07.blend')


def layout():
    # Reuse the standalone controls, clip geometry and keyboard/touch behaviour
    # from the 06 page without changing that page or its source.
    header = PAGE06[:PAGE06.index('<section id="reading">')]
    header = (header.replace('06 · 屋面与双弧', '07 · 双筒与月牙')
              .replace('<span>06</span>屋面与双弧', '<span>07</span>双筒与月牙')
              .replace('06 工程 ↓', '07 工程 ↓')
              .replace('楼梯与屋面.html">05 版', '屋面与双弧.html">06 版')
              .replace('原片 / 06', '原片 / 07').replace('原片 / 05', '原片 / 06')
              .replace('05 / 06', '06 / 07')
              .replace('双弧与连接带', '下层月牙').replace('圆筒</span>', '相连筒身</span>')
              .replace('中间薄檐', '左侧圆顶')
              .replace('模型补充视角', '双筒与月牙分色图')
              .replace('</style>', '''
#references{grid-template-columns:repeat(3,minmax(0,1fr))}
@media(max-width:850px){#references{grid-template-columns:1fr}}
</style>'''))
    sections = '''<section id="reading">
<div class="row"><h2>从陆侧看月牙的两条弧</h2><button id="showLines" aria-pressed="true">隐藏判读线</button></div>
<p>三帧按影片时间排列。实线沿可见轮廓绘制，虚线表示阴影或遮挡处的推测走向。</p>
<div id="references" class="duo"></div>
</section>
<section id="modelViews">
<div class="row"><h2>07 模型分层</h2><a href="previews/revision07/SITE_DETAIL.png">查看原幅局部 ↗</a></div>
<p>橙色是连成一体的双筒，青绿色是下层月牙。分色图只临时改了这两个部件的材质，其他视图沿用工程原色。下排两个角度为模型检查机位。</p>
<div class="duo" id="modelGrid"></div>
<p>模型保留了 06 的机位和两个圆窗的位置。陆侧两圆心的上下间距仍比原片估读值小约 27 像素，按原幅宽 3840 像素计算。遮住的部分按多角度图像推定。 <a href="reports/roof_07.json">查看几何测量 ↗</a></p>
</section>
'''
    tail = PAGE06[PAGE06.index('</main>'):]
    tail = (tail.replace('model,blend,edge', 'model,blend')
            .replace("prev:'05 版',latest:'06 版'", "prev:'06 版',latest:'07 版'")
            .replace('paint(frame,v,key,false,reference)', 'paint(frame,v,key,reference||v.id==="EXT_SITE",reference)')
            .replace("img.src=v[key];", "const nativeCrop=key==='latest' && enlarge && v.detail; img.src=nativeCrop||v[key];")
            .replace('  if(mark)lines', "  if(nativeCrop) img.style.cssText='position:absolute;inset:0;width:100%;height:100%';\n  if(mark)lines")
            .replace("  const frame=el('div',a,'tile');","  if(v.detail && key==='latest')a.href=v.detail;\n  const frame=el('div',a,'tile');")
            .replace('shot=v;zoom=true;', '''shot=v;zoom=true;
  const keys=v.id.startsWith('EXT_SITE')?['下层月牙','相连筒身','左侧圆顶']:['屋面与檐口','圆筒','中间薄檐'];
  keys.forEach((name,i)=>$('legend').children[i].lastChild.textContent=name);'''))
    return header + sections + tail[:tail.index("$('edgeReport')")] + tail[tail.index('const legend='):]


if __name__ == '__main__':
    data = collect()
    files = {v['film'] for v in data['views'] + data['refs']}
    files.update(v[k] for v in data['views'] for k in ('prev', 'latest'))
    files.update(m['path'] for m in data['model'])
    files.add(data['blend'])
    files.add(data['views'][0]['detail'])
    pending = [f for f in sorted(files) if not (ROOT / f).is_file()]
    if pending:
        print('Pending:', pending)
    html = layout().replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    html=html.replace('<nav aria-label="页面导航">','<nav aria-label="页面导航"><a href="筒间曲面.html">08 筒间曲面 ↗</a>')
    (ROOT / '双筒与月牙.html').write_text(html, encoding='utf8')
    print('Views:', len(data['views']), 'References:', len(data['refs']), 'Models:', len(data['model']))
