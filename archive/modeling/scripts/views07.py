"""Render the revision 07 comparison cameras, preserving the 06 registration."""
import bpy,sys
from pathlib import Path

def colors(scene):
    # Only the supplementary inspection view receives overrides in memory.
    # Never save the altered materials back to the architectural model.
    changes=[]
    for name,base in [('Twin wells | continuous shell',(.72,.266,.049)),
                      ('Approach | lower crescent',(.028,.441,.395))]:
        obj=scene.objects[name]
        changes.append((obj,obj.data.materials[0]))
        m=obj.data.materials[0].copy()
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*base,1)
        obj.data.materials[0]=m
    return changes

def render():
    s=bpy.context.scene
    assert Path(bpy.data.filepath).stem in ('Malibu_06','Malibu_07')
    args=sys.argv[sys.argv.index('--')+1:]
    dst=Path(args[0]).resolve();dst.mkdir(exist_ok=True,parents=True)
    w=int(args[1]);r=s.render
    r.resolution_x=w;r.resolution_y=round(w*1608/3840);r.resolution_percentage=100
    r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    s.cycles.samples=int(args[2]);s.cycles.use_denoising=True;s.cycles.max_bounces=5
    crops={'SITE_DETAIL':(805,675,1570,921),'F032':(1700,110,1100,320),'EXT_BUTTRESS':(1280,120,1460,858),'core':(1670,265,1700,1080)}
    for key in args[3:]:
        cam={'SITE_DETAIL':'SITE_MATCH','COLOR':'SITE_MATCH','PLAN':'ROOF_PLAN','core':'EXT_NEAR','EXT_SITE':'SITE_MATCH','EXT_SITE_fixed':'EXT_SITE'}.get(key,key)
        s.camera=s.objects[cam]
        r.use_border=r.use_crop_to_border=key in crops
        if key in crops:
            x,y,a,b=crops[key]
            r.border_min_x=(x+.03)/3840;r.border_max_x=(x+a+.03)/3840
            r.border_min_y=(1608-y-b+.03)/1608;r.border_max_y=(1608-y+.03)/1608
        r.filepath=str(dst/(('06-' if Path(bpy.data.filepath).stem=='Malibu_06' else '')+key+'.png'))
        restore=colors(s) if key=='COLOR' else []
        bpy.ops.render.render(write_still=True)
        for obj,original in restore:obj.data.materials[0]=original

if __name__=='__main__':render()
