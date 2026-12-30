"""Run with blender -b --python scripts/roof_check05.py. Open 04 and 05 read-only.
Measure the saved geometry directly, independently of the roof generator.
"""
import json
from collections import Counter
from math import cos,sin,tau
from pathlib import Path

import bpy
import bmesh
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


ROOT=Path(__file__).resolve().parents[1]
FRACTIONS=(.01,.25,.50,.76,.872,.92,.98)
COUNT=144


def outline(scene,label):
    glass=scene.objects[label+'.Glass']
    points=[glass.matrix_world@v.co for v in glass.data.vertices]
    x,y,z=[(min(v[i] for v in points)+max(v[i] for v in points))/2 for i in range(3)]
    radius=max((v.xy-Vector((x,y))).length for v in points)
    return Vector((x,y,z)),radius


def probe(scene,graph,label,center,radius,cam=None,height=None,fractions=FRACTIONS):
    hits=Counter()
    for f in fractions:
        for k in range(COUNT):
            angle=tau*k/COUNT
            target=center+Vector((cos(angle)*f*radius,sin(angle)*f*radius,0))
            origin=cam.matrix_world.translation if cam else Vector((target.x,target.y,height))
            delta=target-origin
            ok,_,_,_,item,_=scene.ray_cast(graph,origin,delta.normalized(),distance=delta.length+.18)
            name=item.name if ok else 'no hit'
            if name.startswith(label+'.Spoke'):name=label+'.Spoke'
            if name.startswith(label+'.Ring'):name=label+'.Ring'
            hits[name]+=1
    n=sum(hits.values())
    assembly=sum(c for name,c in hits.items() if name.startswith(label))
    glass=hits[label+'.Glass']
    out=dict(samples=n,first_hit_skylight=assembly,first_hit_glass=glass,other_hits=n-assembly,
             skylight_hit_percent=round(100*assembly/n,2),first_hit_counts=dict(hits))
    if not cam:
        out.update(from_z_m=height,outer_sample_radius_m=round(max(fractions)*radius,4))
    return out


def projected(scene,graph,cam,label,center,r):
    def xy(v):
        p=world_to_camera_view(scene,cam,v)
        return [round(p.x*scene.render.resolution_x,2),round((1-p.y)*scene.render.resolution_y,2)]
    edge=[xy(center+Vector((r*cos(tau*k/COUNT),r*sin(tau*k/COUNT),0))) for k in range(COUNT)]
    x,y=zip(*edge)
    return dict(center_px=xy(center),rim_bounds_px=[min(x),min(y),max(x),max(y)],
                line_of_sight=probe(scene,graph,label,center,r,cam=cam))


def topology(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    result=dict(non_manifold_edges=sum(not e.is_manifold for e in bm.edges),
                zero_area_faces=sum(f.calc_area()<1e-9 for f in bm.faces),
                z_span_m=[round(fun((obj.matrix_world@v.co).z for v in bm.verts),4) for fun in (min,max)])
    bm.free()
    return result


def measure(version):
    path=ROOT/'build'/('Malibu_'+version+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    info=dict(file=path.name,resolution_px=[scene.render.resolution_x,scene.render.resolution_y],
              meshes={},skylights={},cameras={})
    for name in ['Lounge | swept canopy','West crescent | roof','Approach | portico canopy']:
        if name in scene.objects:
            info['meshes'][name]=topology(scene.objects[name])
    wells={}
    for label,height in [('Lounge oculus',3.7),('Atrium oculus',5.8)]:
        center,r=outline(scene,label)
        wells[label]=(center,r)
        item=dict(center_m=[round(v,4) for v in center],radius_m=round(r,4),
                  upwards=probe(scene,graph,label,center,r,height=height))
        if label=='Atrium oculus':
            item['through_upper_floor']=probe(scene,graph,label,center,r,height=1.7,fractions=FRACTIONS[:5])
        info['skylights'][label]=item
    for key in (['EXT_SITE'] if version=='04' else ['EXT_SITE','SITE_MATCH']):
        camera=scene.objects[key]
        views={label:projected(scene,graph,camera,label,c,r) for label,(c,r) in wells.items()}
        a=views['Lounge oculus']['center_px']
        b=views['Atrium oculus']['center_px']
        shift=[round(a[i]-b[i],2) for i in range(2)]
        info['cameras'][key]=dict(pose=dict(world_matrix=[[round(v,8) for v in row] for row in camera.matrix_world],
                                         lens_mm=round(camera.data.lens,5),shift=[round(camera.data.shift_x,8),round(camera.data.shift_y,8)]),
                                  lounge_minus_atrium_px=shift,skylights=views)
        print(version,key,shift,{key:v['line_of_sight']['skylight_hit_percent'] for key,v in views.items()})
    return info


if __name__=='__main__':
    assert bpy.app.background,'Open both saved files from a background process only'
    result=dict(method=dict(coordinates='Full frame, pixels from top-left. Projections use the saved glass bounding-box centre and nominal circular rim.',
                            sample_angles=COUNT,radial_fractions=FRACTIONS,
                            first_hit='Rays end 0.18 m beyond each target. First hit includes glazing bars and reveal. Glass count excludes bars.',
                            upwards='Vertical probes below each pane. The second atrium test starts at 1.7 m and uses the five inner rings to fit the narrower floor opening.',
                            limits='Geometric visibility samples, not area-weighted percentages, light transmission or illuminance.'))
    for version in ('04','05'):
        result[version]=measure(version)
    result['EXT_SITE_pose_unchanged']=result['04']['cameras']['EXT_SITE']['pose']==result['05']['cameras']['EXT_SITE']['pose']
    (ROOT/'reports'/'roof_05.json').write_text(json.dumps(result,indent=2)+'\n')
