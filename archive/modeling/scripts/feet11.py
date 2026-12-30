"""Sample exposed noses using first-hit rays through the evaluated scene, plus bearing probes."""
import json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy, bmesh
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
src=Path(bpy.data.filepath)
s=bpy.context.scene
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
rock=s.objects['Headland | erosion study'].evaluated_get(dg)
# Approximate film toe y in source crops. Use two frontal ranges and a
# separate close-up. In the oblique view the first two piers overlap.
refs={'EXT_NEAR':(720,[370,487,524,520,483,415]),'EXT_PULLBACK':(630,[260,322,341,339,320,281]),
      'EXT_BUTTRESS':(798,[535,718,780,767,716,600]),'F032':(293,[None,293,310,307,289,257])}
def cast(cam,x,y):
    q=cam.data
    d=cam.matrix_world.to_quaternion()@Vector((q.sensor_width*((x+.5)/3840-.5+q.shift_x),
        q.sensor_width*((804-y-.5)/3840+q.shift_y),-q.lens))
    ok,hit,n,i,ob,m=s.ray_cast(dg,cam.location,d)
    return ob.name if ok else ''
def sample(cam,ob,front):
    # Sample each row at the projected centre of the front profile, +/- 2 px.
    def pix(v):
        q=world_to_camera_view(s,cam,ob.matrix_world@v)
        return (q.x*3840,(1-q.y)*1608)
    pts=list(map(pix,front))
    row=None
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        for y in range(round(y0),round(y1)):
            x=int(x0+(x1-x0)*(y+.5-y0)/(y1-y0))
            if sum(cast(cam,x+dx,y)==ob.name for dx in (-2,0,2))>=2:
                row=[x,y]
    return row

out=dict(file=src.name,unit='3840 x 1608 pixels, origin top left. Manual contact heights, not a whole-image metric.',
    method='Last row where 2/3 primary rays hit the rib within 2 px of its projected front centreline. '
           'Bottom cage corners projected vertically onto the terrain only. Positive depth is embedded.',
    ribs=[],views={k:[] for k in refs})
rib_trees=[]
for i in range(6):
    ob=s.objects['Buttress.%02d'%(i+1)]
    vs=ob.data.vertices
    front=[(vs[j].co+vs[j+1].co)*.5 for j in range(0,68,4)]
    depth=[]
    for p in list(vs)[-4:]:
        ok,hit,_,_=rock.ray_cast((p.co.x,p.co.y,5),(0,0,-1))
        assert ok
        depth.append(round(hit.z-p.co.z,4))
    bm=bmesh.new()
    bm.from_object(ob,dg)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    crossed=sum(i<j and set(bm.faces[i].verts).isdisjoint(bm.faces[j].verts) for i,j in tree.overlap(tree))
    out['ribs'].append(dict(name=ob.name,corner_depth_m=depth,nonmanifold=sum(not e.is_manifold for e in bm.edges),
                             intersecting_nonadjacent_faces=crossed))
    rib_trees.append(tree)
    bm.free()
    for key,(top,ry) in refs.items():
        xy=sample(s.objects[key],ob,front[10:])
        target=ry[i]+top if ry[i] else None
        out['views'][key].append(dict(rib=i+1,model=xy,film_y=target,dy=xy[1]-target if xy and target else None))
out['mean_abs_y_px']={}
for k,rows in out['views'].items():
    err=[abs(row['dy']) for row in rows if row['dy'] is not None]
    out['mean_abs_y_px'][k]=round(sum(err)/len(err),2)
    print(k,[r['dy'] for r in rows],out['mean_abs_y_px'][k])
out['adjacent_web_face_pairs']=[len(a.overlap(b)) for a,b in zip(rib_trees,rib_trees[1:])]
print(out['ribs'],out['adjacent_web_face_pairs'])
# Service window reveal stations in the unobstructed central opening.
out['central_window']=[]
for key,x,ref in [('EXT_NEAR',2436,[890,930]),('EXT_PULLBACK',2136,[772,795]),('EXT_BUTTRESS',2880,[1042,1105]),('F032',2244,[435,453])]:
    cam=s.objects[key]
    ys=[y for y in range(ref[0]-65,ref[1]+68) if cast(cam,x,y).startswith('Raked lights.Panes')]
    out['central_window'].append(dict(camera=key,x=x,film_y=ref,model_y=[min(ys),max(ys)] if ys else None))
print(out['central_window'])
(root/'reports'/('feet_'+src.stem[-2:]+'.json')).write_text(json.dumps(out,indent=2)+'\n')
if src.stem!='Malibu_10':
    assert not any(out['adjacent_web_face_pairs'])
    assert all(min(row['corner_depth_m'])>0 and not row['nonmanifold'] and not row['intersecting_nonadjacent_faces']
               for row in out['ribs'])
