"""Check SITE_MATCH with separate control and validation features. No camera changes saved."""
from pathlib import Path
from statistics import median
import bpy, json, math
from mathutils import Vector, Matrix
import numpy as np

root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
cam=s.objects['SITE_MATCH']
assert s.render.resolution_x==3840
# EXT_SITE brightened plate, half-size readings x2. Compare per-axis extrema
# rather than treating silhouettes as static points on the object.
features={'east.left':420,'east.bottom':1562,'sweep.left':832,'sweep.right':2942,'sweep.top':556}
film=[[1398,854],[1378,1045]]
bodies=['Lounge oculus | cylinder','Atrium oculus | cylinder']
def coords(o):
    ev=o.evaluated_get(dg)
    a=np.empty(3*len(ev.data.vertices),dtype=np.float32)
    ev.data.vertices.foreach_get('co',a)
    return np.c_[a.reshape(-1,3),np.ones(len(a)//3)]@np.array(ev.matrix_world).T
points={'east':coords(s.objects['East roof | perimeter']),'sweep':coords(s.objects['Roof | continuous sweep']),
        'wells':np.array([list(s.objects[k]['centre'])+[1.] for k in bodies])}
def test(change):
    pivot=Vector((0.,18.5,9.51))
    radial=cam.location-pivot
    axis=Vector((radial.y,-radial.x,0.)).normalized()
    pose=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(change),4,axis)@Matrix.Translation(-pivot)@cam.matrix_world
    mat=np.array(cam.calc_matrix_camera(dg,x=3840,y=1608)@pose.inverted())
    def project(q):
        c=q@mat.T
        return c[:,:2]/c[:,3:4]*[1920,-804]+[1920,804]
    east,sweep,wells=map(project,points.values())
    vals=[min(east[:,0]),max(east[:,1]),min(sweep[:,0]),max(sweep[:,0]),min(sweep[:,1])]
    errs=np.array(vals)-list(features.values())
    shift=-np.array([median(errs[[0,2,3]]),median(errs[[1,4]])])
    corrected=errs+shift[[0,1,0,0,1]]
    return dict(tilt_change_degrees=change,outline_errors_px=dict(zip(features,np.round(errs,2).tolist())),
                outline_translation_xy_px=shift.round(2).tolist(),outline_mae_px=round(float(np.mean(abs(errs))),2),
                after_translation_mae_px=round(float(np.mean(abs(corrected))),2),
                wells=wells.round(2).tolist(),errors_after_translation_px=(wells+shift-film).round(2).tolist(),
                separation_y_px=round(float(wells[1,1]-wells[0,1]),2))
report={'file':Path(bpy.data.filepath).name,'camera':cam.name,'reference':'references/luma/EXT_SITE.jpg',
    'unit':'3840 x 1608 pixels, y down. Model minus film. Outer plan extrema of evaluated roofs, independent of wells.',
    'limits':'Manual readings. Roof silhouettes may not match shape. Perturbation rotates the camera about the original aim with lens and shifts fixed. No unique position or depth solution.',
    'outline_estimates':features,'well_estimates':film,'original':test(0),'pitch_trials':[test(c) for c in (-5,3,5,7)]}
# Locate the visible transition, not the buried end of the narrow fascia.
report['arc_join']={}
for key,x,y in [('EXT_NEAR',1877,696),('EXT_PULLBACK',1824,670)]:
    camera=s.objects[key]
    q=camera.data
    def hit(i,j):
        v=Vector((q.sensor_width*((i+.5)/3840-.5+q.shift_x),
                  q.sensor_width*((804-j-.5)/3840+q.shift_y),-q.lens))
        ok,pt,n,face,o,m=s.ray_cast(dg,camera.location,camera.matrix_world.to_quaternion()@v)
        return o.name if ok else ''
    for i in range(x-22,x+23):
        rows=[j for j in range(y-35,y+18) if hit(i,j)=='Roof | continuous sweep']
        if len(rows)>=5:
            assert any(hit(i-2,j)=='Garden | falling arris' for j in range(y-35,y+18))
            report['arc_join'][key]=dict(film=[x,y],model=[i,max(rows)],delta_px=[i-x,max(rows)-y],
                method='First column of at least 5 roof hits after the narrow fascia, bottom of the visible roof. Manual film picks.')
            break
    assert key in report['arc_join']
print(json.dumps(report,indent=1))
(root/'reports'/('site_'+Path(bpy.data.filepath).stem[-2:]+'.json')).write_text(json.dumps(report,indent=2)+'\n')
