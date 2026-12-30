"""Audit the persisted building in Blender, independently of the fitting process.
Find explicit design anchors on the built control cages, and reproject through
the cameras actually stored in the blend. Excludes visibility/texture similarity.
"""
import bpy,json,math,statistics
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
fit=json.loads((root/'reports/camera_fit.json').read_text())
source={r['id']:r for r in json.loads((root/'references/index.json').read_text())['frames']}
assert s.render.resolution_x==3840 and s.render.resolution_y==1608 and s.render.resolution_percentage==100
assert all(x.packed_file for x in bpy.data.images if x.source=='FILE')
# Locations selected from the control cage dimensions, not inferred from image pixels.
targets={
 'lip':('01 | Main continuous slab',(0,0,0)),
 'finL':('Buttress.01',(-8.4,.94,-.72)),
 'finR':('Buttress.06',(8.75,1.03,-.72)),
 'toeL':('Buttress.01',(-7.15,2.28,-7.6)),
 'toeM':('Buttress.03',(-1.52,1.44,-10.8)),
 'toeR':('Buttress.06',(7.25,2.37,-8.2)),
 'pool':('Infinity pool',(-48.7,3.4,-.534)),
 'pool_end':('Infinity pool',(-31.2,3.95,-.534)),
 'stair':('Stair spandrel.001',(-44.25,16.28,3.5)),
 'west':('West crescent | roof',(-37.6,16.4,8.31)),
 'bed':('Upper ribbon.Panes',(-24.17,16.6,4.72)),
 'bridge':('01 | Main continuous slab',(-24.7,12.62,0)),
 'beak':('Lounge | swept canopy',(-13.72,-2.79,3.27)),
 'crown':('Crest | rising return',(7.93,17.62,10.66)),
 'rightRoof':('Lounge | swept canopy',(21.16,4.8,4.58)),
 'terrace':('01 | Main continuous slab',(29.4,8.3,0)),
 'wing':('East roof | perimeter',(37.52,20.73,8.58)),
 'wing_base':('Guest terrace',(35.2,21.3,4.2)),
 'palm':('Palm | bole',(-17.4,.39,-5.8)),
}
anchors={}
for key,(name,target) in targets.items():
    ob=s.objects[name]
    if name.startswith('Buttress'):
        v=list(ob.data.vertices)
        n=64 if key.startswith('toe') else 0
        p=ob.matrix_world@((v[n].co+v[n+1].co)/2)
    elif ob.type=='CURVE':
        p=ob.matrix_world@ob.data.splines[0].points[0].co.xyz
    else:
        p=min((ob.matrix_world@v.co for v in ob.data.vertices),key=lambda q:(q-Vector(target)).length)
    anchors[key]={'object':name,'position_m':[round(c,4) for c in p]}
def project(cam,p):
    p=world_to_camera_view(s,cam,Vector(p))
    return (p.x*3840,(1-p.y)*1608)
views={}
for i,name in enumerate(fit['cameras']):
    cam=s.objects[name]
    assert cam.data.background_images[0].image.packed_file
    pts={}
    for key,a in anchors.items():
        ref=fit['points'][key]['image'][i] if i<3 else fit['validation'][key]['image']
        ref=[x*8/3 for x in ref]
        pos=project(cam,a['position_m'])
        role='fit' if i<3 else fit['validation'][key]['role']
        pts[key]=dict(role=role,film=[round(x,1) for x in ref],model=[round(x,1) for x in pos],error_px=round(math.dist(pos,ref),2))
    selected=[d['error_px'] for d in pts.values() if d['role']!='pose']
    views[name]=dict(time=source[name]['time'],count=len(selected),median_px=round(statistics.median(selected),2),max_px=max(selected),landmarks=pts)
    print(name,views[name]['median_px'],max(selected),sorted(((k,d['error_px']) for k,d in pts.items()),key=lambda kv:-kv[1])[:4])
report={'source':Path(bpy.data.filepath).name,'method':'UHD 3840 x 1608. Compare hand-marked positions to control cage points in model. No visibility, outline, or surface comparison. EXT_PULLBACK fixed geometry; omit six pose correspondences from summary.','packed_plates':sum(bool(x.packed_file) for x in bpy.data.images),'cameras':sum(o.type=='CAMERA' for o in s.objects),'anchors':anchors,'views':views}
output='model_check_02.json' if report['source']=='Malibu_02.blend' else 'model_check.json'
(root/'reports'/output).write_text(json.dumps(report,indent=2)+'\n')
