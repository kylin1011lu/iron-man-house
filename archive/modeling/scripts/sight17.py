"""Compare visible geometry on two fixed cameras. Counts are not image similarity scores."""
import bpy,sys,json
from collections import Counter
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
root=Path(__file__).resolve().parents[1]

def compare(s,key,box,nx,ny):
    cam=s.objects[key]
    dg=bpy.context.evaluated_depsgraph_get()
    tr,br,bl,tl=cam.data.view_frame(scene=s)
    x0,y0,x1,y1=box
    counts=Counter()
    for iy in range(ny):
        for ix in range(nx):
            dx=x0+(ix+.5)*(x1-x0)/nx
            dy=y0+(iy+.5)*(y1-y0)/ny
            p=tl+(tr-tl)*dx+(bl-tl)*dy
            d=cam.matrix_world.to_quaternion()@p.normalized()
            eye=cam.matrix_world.translation
            while True:
                hit,q,_,idx,o,m=s.ray_cast(dg,eye,d)
                if not hit:
                    counts['sky']+=1
                    break
                if o.hide_render:
                    eye=q+d*.003
                    continue
                ob=o.evaluated_get(dg)
                mesh=ob.data
                label=o.name
                if ob.type=='MESH' and 0<=idx<len(mesh.polygons) and ob.material_slots:
                    k=mesh.polygons[idx].material_index
                    if k<len(ob.material_slots) and ob.material_slots[k].material:
                        label=ob.material_slots[k].material.name
                counts[label]+=1
                break
    return dict(region_xyxy=box,grid=[nx,ny],samples=nx*ny,first_surface_counts=counts.most_common())

def main():
    assert bpy.app.background
    out={'method':'First rendered geometry on a regular frame-1 pixel grid, measured from top left in fractions of the full camera gate. Material counts before shading, excluding hidden objects. No film pixel metric.'}
    for version in ('16','17'):
        bpy.ops.wm.open_mainfile(filepath=str(root/f'build/Malibu_{version}.blend'),load_ui=False)
        s=bpy.context.scene
        s.frame_set(1)
        out[version]=dict(F032=compare(s,'F032',[.01,.32,.22,.55],100,50),
                          F004=compare(s,'F004',[.33,0,.57,.195],100,50))
        if version=='17':
            o=s.objects['Salon17 | Opal diffuser']
            p=world_to_camera_view(s,s.objects['F004'],o.matrix_world@o.data.vertices[0].co)
            out[version]['F004']['diffuser_center_xy']=[p.x,1-p.y]
    for key,name in [('F032','Cove | bleached sand'),('F004','Salon17 | Satin opal')]:
        assert dict(out['17'][key]['first_surface_counts']).get(name,0)>0
    print(json.dumps(out,ensure_ascii=False))
    (root/'reports/sight_17.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
