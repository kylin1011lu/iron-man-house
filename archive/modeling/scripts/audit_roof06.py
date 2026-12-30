"""Measure the saved roofs in registered views. Uses the scene geometry, not construction coordinates."""
from pathlib import Path
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
from roof_check05 import topology
s=bpy.context.scene
assert Path(bpy.data.filepath).stem=='Malibu_06'
dg=bpy.context.evaluated_depsgraph_get()
def project(cam,v):
    p=world_to_camera_view(s,s.objects[cam],v)
    return [round(p.x*3840,2),round((1-p.y)*1608,2)]
names=['Lounge | swept canopy','Lounge | intermediate visor','West crescent | roof','Approach | portico canopy',
    'Lounge oculus | cylinder','Atrium oculus | cylinder','Garden | falling arris','Garden | triangular screen']
out=dict(meshes={k:topology(s.objects[k]) for k in names},wells={},spans={})
for label,z in [('Lounge oculus',3.91),('Atrium oculus',7.66)]:
    shell=s.objects[label+' | cylinder']
    glass=s.objects[label+'.Glass']
    c=glass.matrix_world@glass.data.vertices[0].co
    pts=[glass.matrix_world@v.co for v in glass.data.vertices[1:]]
    delta=max(abs(c[i]-shell['centre'][i]) for i in (0,1))
    hits={}
    for p in pts:
        for ratio in [.08,.25,.5,.74,.86,.94,.969]:
            q=c.lerp(p,ratio);q.z=z
            ok,point,n,ix,o,m=s.ray_cast(dg,q,Vector((0,0,1)),distance=7)
            key=o.name.split('.')[0] if ok else 'MISS'
            hits[key]=1+hits.get(key,0)
    out['wells'][label]=dict(centre=shell['centre'][:],axis_error_m=delta,first_hits=hits)
for cam in ('EXT_NEAR','F032','SITE_MATCH','EXT_SITE'):
    p,q=[project(cam,Vector(v['centre'])) for v in out['wells'].values()]
    out['spans'][cam]=dict(low=p,high=q,dx=round(q[0]-p[0],2),dy=round(q[1]-p[1],2))
cap=s.objects['Garden | falling arris']
tip=cap.data.vertices[-3].co
start=cap.data.vertices[1].co
out['edge']=dict(start=list(start),end=list(tip),length_m=sum((a.co-b.co).length for a,b in zip(list(cap.data.vertices)[1::4],list(cap.data.vertices)[5::4])))
for k,p in [('landing',start),('roof',tip)]:
    target=s.objects['01 | Main continuous slab' if k=='landing' else 'Lounge | swept canopy'].evaluated_get(dg)
    # Signed vertical overlap of the cap's top edge with the receiving slab.
    inv=target.matrix_world.inverted()
    ok,q,n,i=target.ray_cast(inv@Vector((p.x,p.y,12)),inv.to_3x3()@Vector((0,0,-1)))
    assert ok,k
    overlap=(target.matrix_world@q).z-p.z
    out['edge'][k+'_embed_m']=round(overlap,5)
    assert -.002<=overlap<.43,(k,overlap)
assert all(m['non_manifold_edges']==m['zero_area_faces']==0 for m in out['meshes'].values())
for name,well in out['wells'].items():
    assert well['axis_error_m']<.0001 and well['first_hits']=={name:1008},well
print(out)
(root/'reports/roof_06.json').write_text(json.dumps(out,indent=2)+'\n')
