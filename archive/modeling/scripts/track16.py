"""Reopen 16 through 22 and measure the edit, including the animated source shots."""
import bpy, sys, json, hashlib
from math import degrees
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_routes import geometry

src=Path(bpy.data.filepath)
assert src.stem in ('Malibu_16','Malibu_17','Malibu_18','Malibu_19','Malibu_20','Malibu_21','Malibu_22') and bpy.app.background
revision=src.stem.removeprefix('Malibu_')
scene=bpy.context.scene
scene.frame_set(1)
tree,objects=geometry()
cam=scene.objects['TOUR_16']
edit=json.loads(cam['edit_json'])
result=dict(file=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
            method='Camera positions at each integer frame against static frame-1 evaluated surfaces. Clearance includes the farthest near-plane corner. Excludes cuts from motion comparisons.',
            frames=int(cam['end_frame']),fps=[scene.render.fps,round(scene.render.fps_base,5)],
            missing_files=[p for p in bpy.utils.blend_paths(absolute=True,packed=False) if not Path(p).is_file()],
            shots=[])
def pose(o):
    # Compare rays at the actual output gate. AUTO and HORIZONTAL both use
    # the horizontal fit with this landscape aspect ratio.
    rays=tuple(v for p in o.data.view_frame(scene=scene) for v in p.normalized())
    return (o.matrix_world.copy(),o.data.lens,o.data.shift_x,o.data.shift_y,rays)

def check(shot):
    start,end=shot['start'],shot['end']
    saved=[]
    clearance=[]
    steps=[]
    turns=[]
    for f in range(start,end+1):
        scene.frame_set(f)
        saved.append(pose(cam))
        m=saved[-1][0]
        pos=m.translation
        corners=cam.data.view_frame(scene=scene)
        radius=max(c.length*cam.data.clip_start/abs(c.z) for c in corners)
        _,_,idx,dist=tree.find_nearest(pos)
        clearance.append((dist-radius,f,objects[idx]))
        if f>start:
            prev=saved[-2][0]
            steps.append((pos-prev.translation).length)
            q=prev.to_quaternion().rotation_difference(m.to_quaternion())
            turns.append(degrees(min(q.angle,6.28318530718-q.angle)))
    near,f,obj=min(clearance)
    item=dict(label=shot['label'],frames=[start,end],min_clearance_m=round(near,4),
              nearest_frame=f,nearest=obj,travel_m=round(sum(steps),3),
              step_m=[round(min(steps),6),round(max(steps),6)],max_turn_deg=round(max(turns),5))
    matched=True
    if shot['first'] is not None:
        source=scene.objects[shot['source']]
        diff=0.
        for k,(matrix,*optics) in enumerate(saved):
            scene.frame_set(shot['first']+k)
            base,*lens=pose(source)
            diff=max(diff,max(abs(a-b) for r,t in zip(matrix,base) for a,b in zip(r,t)))
            matched &= lens==optics
        item.update(source=source.name,source_first=shot['first'],matrix_max_error=diff,optics_match=matched)
        matched &= diff<.0001
    item['passed']=matched and near>0 and min(steps)>0
    return item
for shot in edit:
    record=check(shot)
    result['shots'].append(record)
    print(record,flush=True)
result['passed']=(not result['missing_files'] and all(k['passed'] for k in result['shots'])
    and [i for sh in edit for i in range(sh['start'],sh['end']+1)]==list(range(1,cam['end_frame']+1)))
(Path(__file__).resolve().parents[1]/f'reports/edit_{revision}.json').write_text(json.dumps(result,indent=2)+'\n')
assert result['passed']
