"""Reopen both houses and verify the mounted keepsake at frame 1."""
import json, sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
from verify16 import snapshot


def bounds(points):
    return [(min(q),max(q)) for q in zip(*points)]


def triangles(o):
    mesh=o.to_mesh()
    try:
        verts=[o.matrix_world@v.co for v in mesh.vertices]
        mesh.calc_loop_triangles()
        faces=[tuple(f.vertices) for f in mesh.loop_triangles]
        return BVHTree.FromPolygons(verts,faces,all_triangles=True),verts,len(faces)
    finally:
        o.to_mesh_clear()


def run():
    a,b=snapshot('21'),snapshot('22')
    s=bpy.context.scene
    assert s['Source 21']==a['sha256']
    assert all(b[k]==a[k] for k in ('stairs','roof'))
    assert all(b['cameras'][n]==v and b['clip'][n]==a['clip'][n] for n,v in a['cameras'].items())
    extra=set(b['cameras'])-set(a['cameras'])
    assert extra=={'HEART_22','DESK_22'}
    root=s.objects['Heart.Root']
    parts=set(root.children_recursive)
    assert root.parent==s.objects['Workshop.Root'] and s.objects['Heart.Glass'] in parts
    assert parts <= set(bpy.data.collections['Heart.22'].all_objects)
    dg=bpy.context.evaluated_depsgraph_get()
    mw=root.matrix_world
    local=mw.inverted()
    trees,points,count={},[],0
    for o in sorted(parts,key=lambda o:o.name):
        assert o.type=='MESH' and not o.hide_render, o.name
        trees[o.name],verts,n=triangles(o.evaluated_get(dg))
        points.extend(verts)
        count+=n
    box=bounds(points)
    extent=bounds(local@p for p in points)
    # Include a 2 cm band below the base for the five independent support rays.
    box[2]=(box[2][0]-.02,box[2][1])
    nearby,overlaps={},[]
    for o in s.objects:
        if o in parts or o.hide_render or o.type not in ('MESH','CURVE','SURFACE','FONT'):continue
        e=o.evaluated_get(dg)
        other=bounds(e.matrix_world@Vector(v) for v in e.bound_box)
        if any(lo>high or hi<low for (lo,hi),(low,high) in zip(other,box)):continue
        tree,_,_=triangles(e)
        nearby[o.name]=tree
        for name,part in trees.items():
            hits=tree.overlap(part)
            if hits:overlaps.append([name,o.name,len(hits)])

    support=[]
    up=Vector((0,0,1))
    for x,y in [(0,0)]+[(x*.96,y*.96) for x in extent[0] for y in extent[1]]:
        foot=mw@Vector((x,y,extent[2][0]))
        hits=[]
        for name,tree in nearby.items():
            p,_,_,d=tree.ray_cast(foot+up*.002,-up,.022)
            if p is not None:hits.append((round((d-.002)*1000,4),name))
        gap,name=min(hits,default=(None,None))
        support.append(dict(local_xy_m=[round(x,5),round(y,5)],surface=name,gap_mm=gap))

    center=mw@Vector((0,-.015,.121))
    projections={}
    for name in ('BENCH_17','WORKSHOP_16','GARAGE'):
        x,y,z=world_to_camera_view(s,s.objects[name],center)
        projections[name]=dict(uv_bottom_left=[round(x,5),round(y,5)],depth_m=round(z,5))
    missing=[p for p in bpy.utils.blend_paths(absolute=True,packed=False) if not Path(p).is_file()]
    checks=dict(sha256=b['sha256'],source_sha256=a['sha256'],retained_cameras=len(a['cameras']),
                retained_stair_elements=len(b['stairs']),retained_roof_meshes=len(b['roof']),
                extra_cameras=sorted(extra),meshes=len(parts),triangles=count,
                size_m=[round(hi-lo,5) for lo,hi in extent],base_world_m=[round(v,5) for v in mw.translation],
                method='Frame 1 evaluated triangle intersections with external render meshes. Vertical support rays at center and inset corners. Camera projections do not test visibility.',
                support=support,projections=projections,overlaps=overlaps,missing_files=missing)
    checks['passed']=not overlaps and not missing and all(
        q['gap_mm'] is not None and -.01<=q['gap_mm']<=.5 for q in support)
    text=json.dumps(checks,indent=2,ensure_ascii=False)
    print(text)
    (base/'reports/verify_22.json').write_text(text+'\n')
    assert checks['passed']


if __name__=='__main__':run()
