"""Reopen the saved house. Inspect the four detailed cars against each other,
their wheels and the static garage. The thresholds concern geometry, not film likeness.
"""
import sys,json,hashlib,itertools
from pathlib import Path
from math import degrees
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
from fleet21 import CARS
from verify16 import snapshot

def bounds(points):
    return [(min(q),max(q)) for q in zip(*points)]

def run():
    a,b=snapshot('20'),snapshot('21')
    s=bpy.context.scene
    assert s['Source 20']==a['sha256']
    assert all(b[k]==a[k] for k in ('stairs','roof'))
    assert all(b['cameras'][n]==v and b['clip'][n]==a['clip'][n] for n,v in a['cameras'].items())
    assert set(b['cameras'])-set(a['cameras'])=={'FLEET_21'}
    dg=bpy.context.evaluated_depsgraph_get()
    checks=dict(sha256=b['sha256'],source_sha256=a['sha256'],retained_cameras=len(a['cameras']),
                retained_stair_elements=len(b['stairs']),retained_roof_meshes=len(b['roof']),
                extra_camera='FLEET_21',cars={},overlaps=[],invalid_meshes=[],
                method='Frame 1 evaluated triangle intersections, wheel-to-body, car-to-car and car-to-static surroundings. No check of internal assembly seams. Lowest vertices against garage slab at -4.68 m.',
                missing_files=[v for v in bpy.utils.blend_paths(absolute=True,packed=False) if not Path(v).is_file()])
    trees={}
    def tree(o):
        if o not in trees:
            e=o.evaluated_get(dg)
            me=e.to_mesh()
            trees[o]=BVHTree.FromPolygons([e.matrix_world@v.co for v in me.vertices],
                                          [list(f.vertices) for f in me.polygons])
            e.to_mesh_clear()
        return trees[o]
    def cross(o,u):
        faces=tree(o).overlap(tree(u))
        if faces:
            checks['overlaps'].append([o.name,u.name,len(faces)])
    vehicles=[]
    for k,(style,name,_,axle,*_) in CARS.items():
        r=s.objects['Vehicles.'+style]
        assert r.get('Model')==name
        parts=set(r.children)
        wheels={s.objects[name+' | '+label+' '+side] for side in ('L','R') for label in ('Front','Rear')}
        assert len(wheels)==4 and wheels < parts
        body=parts-wheels
        vehicles.append(parts)
        coords=[]
        z={}
        for o in parts:
            assert o.type=='MESH' and o.visible_get() and not o.hide_render
            if o.data.validate(verbose=False):checks['invalid_meshes'].append(o.name)
            mat=r.matrix_world.inverted()@o.matrix_world
            coords.extend([mat@v.co for v in o.data.vertices])
            if o in wheels:
                assert abs(abs(o.location.y)-axle)<.0001
                z[o.name]=round(1000*(min((o.matrix_world@v.co).z for v in o.data.vertices)+4.68),4)
                for u in body:cross(o,u)
        extents=[round(hi-lo,4) for lo,hi in bounds(coords)]
        checks['cars'][name]=dict(anchor=r.name,heading_deg=round(degrees(r.rotation_euler.z),3),
             wheelbase_m=round(2*axle,3),installed_LWH_m=[extents[1],extents[0],extents[2]],
             tyre_gap_mm=z,objects=len(parts),polygons=sum(len(o.data.polygons) for o in parts))
        assert all(-.01<=v<.5 for v in z.values()) and min(v.z for v in coords)>-.0001
    for left,right in itertools.combinations(vehicles,2):
        for o,u in itertools.product(left,right):cross(o,u)
    fleet=set.union(*vehicles)
    box=bounds(o.matrix_world@Vector(v) for o in fleet for v in o.bound_box)
    for o in s.objects:
        if o in fleet or o.type not in ('MESH','CURVE','SURFACE','FONT') or o.hide_render:continue
        v=bounds(o.matrix_world@Vector(q) for q in o.bound_box)
        if any(lo>high or hi<low for (lo,hi),(low,high) in zip(v,box)):continue
        for u in fleet:cross(o,u)
    checks['passed']=not any(checks[k] for k in ('invalid_meshes','overlaps','missing_files'))
    text=json.dumps(checks,indent=2,ensure_ascii=False)
    print(text)
    (base/'reports/verify_21.json').write_text(text+'\n')
    assert checks['passed']
if __name__=='__main__':run()
