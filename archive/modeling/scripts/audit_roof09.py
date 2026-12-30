"""Geometry and camera checks on the saved 09. Visible widths are model measurements only."""
from pathlib import Path
import sys,json,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
from roof_check05 import topology
s=bpy.context.scene
revision=Path(bpy.data.filepath).stem.removeprefix('Malibu_')
assert revision in ('09','10','11','12','13','14','16','17','18','19','20')
dg=bpy.context.evaluated_depsgraph_get()
shell=s.objects['Roof | continuous sweep']
moon=s.objects['Approach | lower crescent']
drums=[s.objects[name+' | cylinder'] for name in ('Lounge oculus','Atrium oculus')]
assert 'Twin wells | continuous shell' not in s.objects
names=[shell.name,moon.name,'Court | foyer transom','East | shoulder lap',
       'Lounge | intermediate visor','Garden | falling arris']+[d.name for d in drums]
report={'meshes':{n:topology(s.objects[n]) for n in names},'wells':{},'spans':{}}
# Count connected surfaces and handles, independent of object grouping.
bm=bmesh.new()
bm.from_mesh(shell.data)
todo=set(bm.verts)
islands=0
while todo:
    islands+=1
    stack=[todo.pop()]
    while stack:
        v=stack.pop()
        for e in v.link_edges:
            q=e.other_vert(v)
            if q in todo:
                todo.remove(q);stack.append(q)
chi=len(bm.verts)-len(bm.edges)+len(bm.faces)
report['shell']={'connected_components':islands,'euler_characteristic':chi,'through_holes':islands-chi/2}
bm.faces.ensure_lookup_table()
tree=BVHTree.FromBMesh(bm)
report['shell']['intersecting_non_adjacent_faces']=sum(1 for i,j in tree.overlap(tree)
    if i<j and set(bm.faces[i].verts).isdisjoint(bm.faces[j].verts))
bm.free()
def upward_hits(pane,center,h,radius=None):
    hits={}
    for v in pane.data.vertices[1:]:
        end=pane.matrix_world@v.co
        if radius is not None:
            offset=end-(pane.matrix_world@pane.data.vertices[0].co)
            offset.z=0
            end=center+offset.normalized()*radius
        for ratio in (.08,.25,.50,.74,.86,.94,.969):
            pos=center.lerp(end,ratio)
            pos.z=h
            ok,pt,n,i,obj,m=s.ray_cast(dg,pos,Vector((0,0,1)),distance=8)
            k=obj.name.split('.')[0] if ok else 'MISS'
            hits[k]=hits.get(k,0)+1
    return hits

centres=[]
for name,h in [('Lounge oculus',3.91),('Atrium oculus',7.66)]:
    pane=s.objects[name+'.Glass']
    center=pane.matrix_world@pane.data.vertices[0].co
    centres.append(Vector(s.objects[name+' | cylinder']['centre']))
    well=report['wells'][name]={'first_hits_from_below':upward_hits(pane,center,h),'centre':list(center)}
    if revision=='20' and name=='Lounge oculus':
        # Keep the raw room-side readings. The inset tapers to a second,
        # offset aperture, so test the full roof above it and the smaller
        # opening from below at the design location in soffit20.shaft.
        throat=center+Vector((-.926,.224,0))
        well['above_lining']={'z_m':4.72,'hits':upward_hits(pane,center,4.72)}
        well['clear_throat']={'z_m':h,'centre_xy_m':list(throat.xy),'radius_m':1.12,
                              'hits':upward_hits(pane,throat,h,1.12)}
# Across the plan, test the first visible surface, not just the object bounding box.
lo,hi=centres
gap=(hi.xy-lo.xy).length-sum(d['radius'] for d in drums)
report['shell']['clear_span_between_cylinder_walls_m']=round(gap,4)
report['shell']['sections']=[]
neck=[]
overhang_gaps=[]
for y in (12.55,13.0,13.55,14.0):
    zs=[];nz=[]
    for i in range(-50,141):
        p=Vector((i/10,y,15))
        ok,pt,n,ix,o,m=s.ray_cast(dg,p,Vector((0,0,-1)),distance=12)
        neck.append(o.name if ok else 'MISS')
        if revision in ('14','16','17','18','19','20') and ok and o.name=='East roof | perimeter':
            # The new circle cantilevers over the lower sheet. Record both
            # layers and keep the original step and normal limits on the sheet.
            under,soffit,_,_=o.ray_cast(Vector((p.x,p.y,7.9)),Vector((0,0,1)))
            assert under
            ok,pt,n,ix=shell.ray_cast(p,Vector((0,0,-1)))
            assert ok and soffit.z>pt.z+.6
            overhang_gaps.append(soffit.z-pt.z)
        zs.append(pt.z)
        nz.append(n.z)
    report['shell']['sections'].append(dict(y_m=y,x_interval_m=[-5,14],step_m=.1,
         count=len(zs),min_normal_z=round(min(nz),5),heights_at_1m=[round(z,4) for z in zs[::10]],
         max_z_step_m=round(max(abs(u-v) for u,v in zip(zs,zs[1:])),5)))
report['shell']['section_first_hits']={k:neck.count(k) for k in sorted(set(neck))}
if overhang_gaps:
    report['shell']['circular_eave_overlap']={
        'samples':len(overhang_gaps),'min_clear_m':round(min(overhang_gaps),4),
        'method':'First hits are recorded verbatim. Where covered, sample the lower roof independently and measure to the circular soffit.'}
def pixel(cam,v):
    p=world_to_camera_view(s,cam,v)
    return (round(p.x*3840,2),round((1-p.y)*1608,2))
baseline=json.loads((root/'reports/west_08.json').read_text())['cameras']
for name in ('SITE_MATCH','EXT_SITE','EXT_NEAR','F032','EXT_BUTTRESS'):
    cam=s.objects[name]
    prev=baseline[name]
    assert max(abs(a-b) for row,p in zip(prev['matrix_world'],cam.matrix_world) for a,b in zip(row,p))<1e-5
    assert max(abs(cam.data.shift_x-prev['shift_x']),abs(cam.data.shift_y-prev['shift_y']),abs(cam.data.lens-prev['lens_mm']))<1e-5
    a,b=[pixel(cam,v) for v in centres]
    report['spans'][name]=dict(measured_at='rim centres',low=a,high=b,dx=round(b[0]-a[0],2),dy=round(b[1]-a[1],2))
cam=s.objects['SITE_MATCH']
def hit(x,y):
    v=cam.matrix_world.to_quaternion()@Vector((36*(x/3840-.5+cam.data.shift_x),36*((804-y)/3840+cam.data.shift_y),-cam.data.lens))
    ok,q,n,i,o,m=s.ray_cast(dg,cam.location,v)
    return o.name if ok else 'MISS'
# Width of the actual visible strip under the two roofs, not its plan depth.
spans=[]
for x in [1190,1210,1235,1260,1280,1300,1320,1340,1370,1430,1500,1580,1640,1720,1790,1840,1870,1910,1950]:
    points=[y for y in range(1000,1540) if hit(x,y).startswith(('Approach | lower crescent','Approach | fine drip','Approach | recessed joint'))]
    spans.append(dict(x=x,top=min(points,default=None),bottom=max(points,default=None),visible_px=len(points)))
report['crescent']={'camera':'SITE_MATCH','unit':'pixels in 3840 x 1608','vertical_spans':spans}
# A vertical pick through each end must meet the overlying roof before the crescent.
overlaps={}
xs=[v.co.x for v in moon.data.vertices]
for side,x in [('east',max(xs)-.55),('west',min(xs)+.55)]:
    # Use the midpoint of each actual end section so that trimming a horn
    # cannot move a stale test point into empty space.
    ys=[j/100 for j in range(1900,3400) if moon.ray_cast(Vector((x,j/100,15)),Vector((0,0,-1)))[0]]
    assert ys,side
    y=(min(ys)+max(ys))*.5
    origin=Vector((x,y,15))
    ok,q,n,i,o,m=s.ray_cast(dg,origin,Vector((0,0,-1)))
    below,p,_,_=moon.ray_cast(origin,Vector((0,0,-1)))
    overlaps[side]=dict(probe_xy=[round(x,3),round(y,3)],above=o.name,layer_gap_m=round(q.z-p.z,3) if below else None)
report['crescent']['overlaps']=overlaps
print(report['meshes']);print(report['shell'],report['wells'],overlaps)
print([(row['x'],row['visible_px']) for row in spans])
(root/'reports'/f'roof_{revision}.json').write_text(json.dumps(report,indent=2)+'\n')
assert islands==1 and chi==2
assert report['shell']['intersecting_non_adjacent_faces']==0
assert gap>3.6
assert all(p['min_normal_z']>.85 and p['max_z_step_m']<.06 for p in report['shell']['sections'])
assert all(v['non_manifold_edges']==v['zero_area_faces']==0 for v in report['meshes'].values())
for k,w in report['wells'].items():
    if revision=='20' and k=='Lounge oculus':
        raw=w['first_hits_from_below']
        assert sum(raw.values())==1008 and set(raw)=={k,'Sweep | deep cove','Sweep | throat','Sweep | inner glint'}
        assert w['above_lining']['hits']==w['clear_throat']['hits']=={k:1008}
    else:
        assert w['first_hits_from_below']=={k:1008}
if revision in ('14','16','17','18','19','20'):
    assert set(neck)=={shell.name,'East roof | perimeter'} and overhang_gaps
else:
    assert set(neck)=={shell.name}
assert overlaps['west']['above']==shell.name and overlaps['east']['above']=='East roof | perimeter'
assert all(e['layer_gap_m'] and e['layer_gap_m']>.6 for e in overlaps.values())
