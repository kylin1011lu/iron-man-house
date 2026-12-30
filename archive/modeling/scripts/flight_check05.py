"""Measure the evaluated treads and registered architectural cameras in the saved 05–09 scenes."""
from pathlib import Path
from mathutils import Vector
import bpy,json
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
version=Path(bpy.data.filepath).stem[-2:]
assert bpy.app.background and version in ('05','06','07','08','09')
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
out={'file':Path(bpy.data.filepath).name,'measurement':'Evaluated meshes in metres. Test the centroid and two tracks across every tread. Check orientation and XY overlay of corresponding treads, vertical free space and support. Clear height excludes any material not intercepted at those points.'}
def bounds(ob):
    v=[ob.matrix_world@Vector(v) for v in ob.evaluated_get(dg).bound_box]
    return [[min(p[i] for p in v),max(p[i] for p in v)] for i in range(3)]
def cast(x,y,z,d):
    ok,p,n,j,o,m=s.ray_cast(dg,Vector((x,y,z)),Vector((0,0,d)),distance=12)
    return (o.name,p.z) if ok else ('',None)
rows={}
for name in ('LOW','HIGH'):
    tread=sorted((o for o in s.objects if o.name.startswith('Flight.'+name+'.')),key=lambda o:o.name)
    pieces=[];head=[]
    for ob in tread:
        b=bounds(ob);x,y,z=[(a+c)*.5 for a,c in b]
        top=b[2][-1]
        for v in [-.55,0,.55]:
            hit,level=cast(x,y+v,top+.08,-1)
            assert hit==ob.name and abs(level-top)<.002,(ob.name,hit)
            up,h=cast(x,y+v,top+.01,1)
            if h is not None:head.append(h-top)
        pieces.append([x,y,top,b[0][1]-b[0][0],b[1][1]-b[1][0],b[2][1]-b[2][0]])
    run=[p[0]-q[0] for p,q in zip(pieces,pieces[1:])]
    rise=[q[2]-p[2] for p,q in zip(pieces,pieces[1:])]
    assert min(run)>.30 and min(rise)>.16 and max(rise)<.18 and min(head)>1.88
    assert max(p[1] for p in pieces)-min(p[1] for p in pieces)<.001
    rows[name]=pieces
    out[name]=dict(count=len(tread),width_m=round(pieces[0][4],4),slab_m=round(pieces[0][5],4),
                  going_m=round(sum(run)/len(run),4),rise_m=round(sum(rise)/len(rise),5),
                  min_sampled_headroom_m=round(min(head),4),support_samples=len(tread)*3,
                  xyz_centres_at_top=[[round(v,5) for v in p[:3]] for p in pieces])
assert len(rows['HIGH'])==len(rows['LOW'])==27
err=max(max(abs(a[i]-b[i]) for i in [0,1,3,4]) for a,b in zip(rows['HIGH'],rows['LOW']))
out['max_plan_difference_m']=round(err,7)
assert err<1e-4
assert not any(o.name.startswith(('UP.','DOWN.','Middle well.')) for o in s.objects)
# Compare against the 04 camera parameters on disk. Exclude the two re-baked walk cameras.
baseline=json.loads((root/'reports/west_04.json').read_text())['cameras']
same=[]
for name,orig in baseline.items():
    if name in ('WALK_GARAGE','WALK_SUITE'):continue
    cam=s.objects[name]
    delta=max(abs(a-b) for row,p in zip(orig['matrix_world'],cam.matrix_world) for a,b in zip(row,p))
    assert delta<1e-5 and abs(orig['lens_mm']-cam.data.lens)<1e-4,(name,delta)
    assert max(abs(orig['shift_x']-cam.data.shift_x),abs(orig['shift_y']-cam.data.shift_y))<1e-5
    same.append(name)
out['unchanged_on_frame_one']=same
out['door_pivot_deg']=round(s.objects['Workshop | door pivot'].rotation_euler.z*180/3.14159265)
assert out['door_pivot_deg']==90
(root/f'reports/flight_{version}.json').write_text(json.dumps(out,indent=2)+'\n')
print(out['HIGH']['min_sampled_headroom_m'],out['LOW']['min_sampled_headroom_m'],err,len(same))
