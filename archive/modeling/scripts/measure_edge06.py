"""Measure visible lower-edge samples in the 00:09:25.816 reference and matching render."""
import bpy
import numpy as np
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
# Local search centres in a shared frame rectangle. Skip both palm trunks.
samples=[(86,224),(110,216),(141,206),(204,193),(224,190),(282,180),(308,173),
         (327,169),(356,162),(383,157),(402,150),(430,172),(468,181),(530,187),
         (610,190),(670,188),(745,184),(793,180),(842,175),(901,169),(966,164),(1040,158)]

def read(path):
    image=bpy.data.images.load(str(root/path),check_existing=False)
    image.colorspace_settings.name='Non-Color'
    w,h=image.size
    pixels=np.empty(w*h*4,dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(h,w,4)[::-1,:,:3]

def edge(frame,x,y):
    # Detect a bright-to-dark edge using 5 columns and 2 rows on either side.
    strip=frame[y-26:y+26,x-2:x+3].mean(axis=1) @ np.array([.213,.715,.072])
    contrast=(strip[:-3]+strip[1:-2]-strip[2:-1]-strip[3:])*127.5
    index=int(np.argmax(contrast))
    return y-24+index,round(float(contrast[index]),1)

film=read('references/frames/EXT_BUTTRESS.jpg')
model=read('previews/revision06/EXT_BUTTRESS.png')
assert film.shape[:2]==(1608,3840) and model.shape[:2]==(858,1460)
out=dict(camera='EXT_BUTTRESS',time='00:09:25.816',source_wh=[3840,1608],render_xywh=[1280,120,1460,858],
    method='Top-left pixel coordinates. At selected visible locations, compare the strongest downward brightness drop within 24 px of each manually identified lower edge. Average 5 columns, 2 rows on each side. Same search in both images. No image warp. These samples were used for modelling, not an independent accuracy estimate.',
    samples=[])
for x0,y0 in samples:
    x,y=1625+x0,586+y0
    yf,cf=edge(film,x,y)
    yr,cr=edge(model,x-1280,y-120)
    out['samples'].append(dict(arc='narrow' if x0<413 else 'wide',x=x,search_y=y,film_y=yf,render_y=yr+120,
        delta_y=yr+120-yf,film_contrast=cf,render_contrast=cr))
for name in ['narrow','wide','both']:
    ds=[abs(p['delta_y']) for p in out['samples'] if name in (p['arc'],'both')]
    out[name]=dict(count=len(ds),mean_abs_px=round(sum(ds)/len(ds),2),max_abs_px=max(ds))
print(out['both'])
(root/'reports/edge_06.json').write_text(json.dumps(out,indent=2)+'\n')
