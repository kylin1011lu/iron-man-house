"""Screen-coordinate checks on the evaluated eastern profiles, in the actual saved cameras.
Use silhouettes instead of a nearby control point. Pixel positions are approximate manual readings.
"""
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import json,bpy
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
stem=Path(bpy.data.filepath).stem
assert stem in ['Malibu_02','Malibu_03','Malibu_04','Malibu_05','Malibu_06','Malibu_07','Malibu_08','Malibu_09','Malibu_10','Malibu_11','Malibu_12','Malibu_13','Malibu_14','Malibu_16','Malibu_17','Malibu_18','Malibu_19','Malibu_20']
cams={
 # Upper roof tip, glass edge (x,y), slab tip, pedestal at (x,y), separate lower palm terrace.
 'F003':[(2653,None),(2565,533),(2619,None),(2516,605),(2553,None)],
 'EXT_NEAR':[(3729,None),(3509,487),(3645,None),(3409,681),(3575,None)],
 'EXT_PULLBACK':[(2946,None),(2820,568),(2897,None),(2748,683),(2814,None)],
 'F032':[(3165,None),(3059,251),(3126,None),(2996,350),(2869,None)]}
parts={'roof':['East roof | perimeter'],'glass':['Guest glazing.Panes'],'slab':['Guest terrace','East | radiused parapet'],
       'pedestal':['East | tapered haunch','East | core','East | concave return'],'palm_terrace':['01 | Main continuous slab','East | palm court cap']}
dg=bpy.context.evaluated_depsgraph_get()
def edge(cam,part,y):
    xs=[]
    for name in parts[part]:
        if name not in s.objects:continue
        obj=s.objects[name].evaluated_get(dg)
        me=obj.to_mesh()
        q=[world_to_camera_view(s,cam,obj.matrix_world@v.co) for v in me.vertices]
        pp=[(p.x*3840,(1-p.y)*1608) for p in q]
        if y is None:xs.extend(x for x,v in pp)
        else:
            for e in me.edges:
                (a,b),(c,d)=[pp[i] for i in e.vertices]
                if (b<=y<d) or (d<=y<b):xs.append(a+(c-a)*(y-b)/(d-b))
        obj.to_mesh_clear()
    return round(max(xs),2)
# Check that foreground objects also clear the two negative spaces. Cast through the saved camera.
def rays(cam,x1,y1,x2,y2):
    hits={}
    mat=cam.matrix_world
    hv=cam.data.sensor_width/(2*cam.data.lens)
    for x in range(x1,x2,3):
        for y in range(y1,y2,3):
            direction=mat.to_quaternion()@Vector(((x-1920)*hv/1920,(804-y)*hv/1920,-1)).normalized()
            ok,loc,normal,idx,ob,m=s.ray_cast(dg,mat.translation,direction,distance=550.)
            name=ob.name if ok and loc.y<65 else 'beyond'
            hits[name]=hits.get(name,0)+1
    return dict(rect=[x1,y1,x2,y2],rays=sum(hits.values()),beyond=hits.get('beyond',0),counts=hits)
report={'file':stem,'units':'3840x1608, x from left. Evaluated mesh profiles in isolation. Manually estimated reference. Rays omit objects beyond world y=65 m.','views':{}}
for key,pts in cams.items():
    row={}
    cam=s.objects[key]
    for part,(ref,y) in zip(parts,pts):
        x=edge(cam,part,y)
        row[part]=dict(reference_x=ref,at_y=y,model_x=x,delta_px=round(x-ref,2))
    report['views'][key]=row
    print(key,[(k,v['model_x'],v['delta_px']) for k,v in row.items()])
report['F003_openings']=[rays(s.objects['F003'],2571,522,2614,546),rays(s.objects['F003'],2536,588,2609,616)]
print(report['F003_openings'])
(root/'reports'/('east_'+stem[-2:]+'.json')).write_text(json.dumps(report,indent=2)+'\n')
