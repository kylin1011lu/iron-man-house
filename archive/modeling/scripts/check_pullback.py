"""Temporal spot checks on the saved pullback camera between the three fitted poses."""
import bpy,math,json,statistics
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
cam=s.objects['SEA_PULLBACK']
keys=json.loads((root/'reports/model_check_02.json').read_text())['anchors']
# Hand read on SDR 960 x 402, using a 960 x 238 middle strip beginning at y=64.
extra={
    33:dict(pool=(192,128),stair=(244,99),beak=(446,106),crown=(599,48),wing=(797,61),lip=(546,135),toeM=(536,207)),
    97:dict(pool=(286,115),stair=(317,98),beak=(453,100),crown=(556,62),wing=(693,74),lip=(531,120),toeM=(512,164)),
    129:dict(pool=(309,108),stair=(336,94),beak=(459,94),crown=(549,62),wing=(671,71),lip=(523,112),toeM=(508,151)),
}
check={}
previous=None;ds=[];lens=[]
for frame in range(1,cam['end_frame']+1):
    s.frame_set(frame)
    pos=cam.matrix_world.translation.copy()
    if previous is not None:ds.append((pos-previous).length)
    lens.append(cam.data.lens)
    previous=pos
    if frame not in extra:continue
    matched={}
    for key,(x,y) in extra[frame].items():
        v=world_to_camera_view(s,cam,Vector(keys[key]['position_m']))
        screen=[960*v.x,402*(1-v.y)]
        reference=[x,y+64]
        err=round(math.dist(reference,screen),2)
        matched[key]={'model':[round(k,2) for k in screen],'film':reference,'error':err}
    errs=[x['error'] for x in matched.values()]
    check[frame]={'median':round(statistics.median(errs),2),'maximum':max(errs),'details':matched}
    print(frame,check[frame]['median'],max(errs),'px at 960 width')
out=dict(method='Seven hand-read landmarks per frame, pixels at 960 x 402. Separate from the fit shots. Includes annotation error.',
         frame_count=len(lens),step_range_m=[min(ds),max(ds)],lens_range_mm=[min(lens),max(lens)],observations=check)
(root/'reports/pullback_check.json').write_text(json.dumps(out,indent=2)+'\n')
