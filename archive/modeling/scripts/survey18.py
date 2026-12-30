"""Read-only geometry probes for the new return and Pacific shore."""
import bpy,json,sys
from hashlib import sha256
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
from verify16 import ROOF
from sight17 import compare

def check(s):
    dg=bpy.context.evaluated_depsgraph_get()
    # Only the new interior construction against protected geometry.
    def bounds(o):
        return [(min(a),max(a))for a in zip(*[o.matrix_world@Vector(v)for v in o.bound_box])]
    def intersect(a,b):
        return all(lo<=high and hi>=low for (lo,hi),(low,high) in zip(a,b))
    store={}
    z_extent={}
    def tree(o):
        if o.name in store:return store[o.name]
        ev=o.evaluated_get(dg)
        data=ev.to_mesh()
        pts=[ev.matrix_world@v.co for v in data.vertices]
        z_extent[o.name]=(min(v.z for v in pts),max(v.z for v in pts))
        result=BVHTree.FromPolygons(pts,[p.vertices[:] for p in data.polygons])
        ev.to_mesh_clear()
        store[o.name]=result
        return result
    boxes={o:bounds(o)for o in s.objects if o.type in ('MESH','CURVE','FONT','SURFACE') and not o.hide_render}
    new=[o for o in boxes if o.name.startswith('Loggia |')]
    original=[o for o in boxes if o.name in ROOF+['Upper gallery','01 | Main continuous slab','Garage slab'] or
              any(c.name.split(' / ')[0] in {'21'+f for f in 'abcdefgh'} for c in o.users_collection)]
    problems=[]
    bearing=[]
    bvh=0
    for o in new:
        for q in original:
            if intersect(boxes[o],boxes[q]):
                bvh+=1
                hit=tree(o).overlap(tree(q))
                if hit:
                    bottom=z_extent[o.name][0]
                    top=z_extent[q.name][1]
                    if q.name=='01 | Main continuous slab' and bottom==top:
                        bearing.append(dict(object=o.name,slab=q.name,triangle_pairs=len(hit),
                                            evaluated_min_z=bottom,slab_max_z=top))
                    else:
                        problems.append([o.name,q.name,len(hit)])
    cameras={}
    for name in ['HALL_18','TURN_18','SOUTH_18']:
        c=s.objects[name]
        radius=.52
        limits=[(v-radius,v+radius)for v in c.location]
        hits=[]
        for o,b in boxes.items():
            if not intersect(limits,b):continue
            r=tree(o).find_nearest(c.location,radius)
            if r[0] is not None:hits.append((round(r[3],6),o.name))
        cameras[name]=dict(surface_within_m=radius,closest=min(hits) if hits else None,
                           near_plane_radius_m=max(v.length for v in c.data.view_frame(scene=s))*c.data.clip_start/
                           abs(c.data.view_frame(scene=s)[0].z))
    corners=[world_to_camera_view(s,s.objects['AXIAL_17'],s.objects['Loggia | suspended cornice'].matrix_world@v.co)
             for v in s.objects['Loggia | suspended cornice'].data.vertices]
    return dict(new_objects=len(new),protected_objects=len(original),bvh_pairs=bvh,overlaps=problems,bearing_contacts=bearing,
                camera_probes=cameras,projected_cornice_right_x=max(v.x for v in corners))

def main():
    assert bpy.app.background
    result=dict(method='Frame 1. Ray counts are first-hit geometry, measured from upper left, before shading. '
        'Camera probes sample distance to visible surface geometry near each lens. '
        'Triangle intersections test new Loggia geometry against the 6 protected roof pieces, 3 decks and 21a-h stair groups only, not internal joinery or full-scene containment. Exact contact of a mesh bottom with the top of the slab is recorded separately at evaluated vertex precision.')
    for version in ('17','18'):
        src=root/f'build/Malibu_{version}.blend'
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
        s=bpy.context.scene;s.frame_set(1)
        probes={}
        for k,area in [('F032',[.01,.32,.22,.55]),('AXIAL_17',[.33,.04,.67,.31])]:
            probes[k]=compare(s,k,area,100,50)
        result[version]=dict(sha256=sha256(src.read_bytes()).hexdigest(),visible=probes)
    m=check(s)
    result['interior']=m
    result['passed']=bool(m['new_objects'] and m['bvh_pairs'] and not m['overlaps']
        and all(not a['closest'] or a['closest'][0]>a['near_plane_radius_m'] for a in m['camera_probes'].values()))
    (root/'reports/survey_18.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(m)
    assert result['passed']
if __name__=='__main__':main()
