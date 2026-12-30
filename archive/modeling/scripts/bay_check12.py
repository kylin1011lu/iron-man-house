"""Read-only as-built sample, including the glass, reveals, and surrounding cut-back."""
import bpy,bmesh,json,hashlib
from pathlib import Path
from mathutils import Vector
from statistics import mean
root=Path(__file__).resolve().parents[1]
src=Path(bpy.data.filepath)
assert src.stem=='Malibu_12'
s=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
zone=bpy.data.collections['43 / Lounge • curved bay study']
report={'source':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
        'meshes':{},'viewpoints':{},'packed':sum(bool(x.packed_file) for x in bpy.data.images)}
assert all(x.packed_file for x in bpy.data.images if x.source=='FILE')
for ob in zone.objects:
    if ob.type=='CAMERA':
        report['viewpoints'][ob.name]={'preview_delta_ev':ob['preview_delta_ev'],'lens_mm':ob.data.lens}
        continue
    bm=bmesh.new()
    bm.from_object(ob,graph)
    report['meshes'][ob.name]=dict(nonmanifold=sum(not e.is_manifold for e in bm.edges),
                                   zero_area=sum(f.calc_area()<1e-11 for f in bm.faces))
    bm.free()
glass=s.objects['Bay | Curved glass • 16 mm']
vv=[glass.matrix_world@v.co for v in glass.data.vertices]
thickness=[1000*(a-b).length for a,b in zip(vv[::2],vv[1::2])]
assert len(thickness)==98 and max(abs(k-16) for k in thickness)<.005
assert set(report['viewpoints'])=={'BAY_RAKE','BAY_IN','BAY_OUT'}
assert all(not any(row.values()) for row in report['meshes'].values())
# At every head station, compare bottom of roof vs upper and lower
# faces of the channel in world coordinates before the small bevel.
roof=s.objects['Roof | continuous sweep'].evaluated_get(graph)
head=s.objects['Bay | Head']
seats=[]
for v in head.data.vertices:
    p=head.matrix_world@v.co
    ok,hit,n,_=roof.ray_cast((p.x,p.y,2.8),(0,0,1),distance=2.)
    assert ok and n.z<-.85
    seats.append(1000*(p.z-hit.z))
def span(xs):return [round(min(xs),4),round(max(xs),4)]
top=[k for k in seats if k>0]
bottom=[k for k in seats if k<=0]
report.update(glass_measurements_mm=dict(samples=len(thickness),range=span(thickness),mean=round(mean(thickness),5)),
              original_sheet_remaining_faces=len(s.objects['Panorama.Panes'].data.polygons),
              channel_top_inside_soffit_mm=span(top),channel_bottom_below_soffit_mm=span([-k for k in bottom]),
              channel_corners=len(seats),sill_arc_m=glass['arc_at_sill_m'],soffit_m=list(glass['soffit_m']),
              notes='Thickness between paired control cage vertices. Channel vs actual roof underside before edge bevel. Shadow transmission approximation. Neighbouring bays still use the earlier material.')
print('channel corners',len(top),len(bottom),span(top),span(bottom))
assert len(top)==len(bottom)==66 and report['original_sheet_remaining_faces']==95
assert len([n for n in report['meshes'] if n.startswith('Bay | Limestone inset')])==6
report['passed']=True
(root/'reports/bay_12.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(len(report['meshes']),report['glass_measurements_mm'],report['viewpoints'])
