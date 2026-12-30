"""Render the revision 09 comparison cameras, preserving the 08 registration."""
import bpy,sys
from pathlib import Path
from mathutils import Vector

def colors(scene):
    # Only the supplementary inspection view receives overrides in memory.
    # Never save the altered materials back to the architectural model.
    changes=[]
    sleeves=('Lounge oculus | cylinder','Atrium oculus | cylinder')
    sheets=('Roof | continuous sweep',)
    paints=[(name,(.72,.266,.049)) for name in sleeves]
    paints.extend((name,(.028,.441,.395)) for name in sheets)
    paints.append(('Approach | lower crescent',(.72,.16,.28)))
    for name,base in paints:
        obj=scene.objects[name]
        changes.append((obj,obj.data.materials[0]))
        m=obj.data.materials[0].copy()
        socket=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        for link in list(socket.links):m.node_tree.links.remove(link)
        socket.default_value=(*base,1)
        obj.data.materials[0]=m
    return changes

def render():
    s=bpy.context.scene
    assert Path(bpy.data.filepath).stem in ('Malibu_09',)
    args=sys.argv[sys.argv.index('--')+1:]
    dst=Path(args[0]).resolve();dst.mkdir(exist_ok=True,parents=True)
    w=int(args[1]);r=s.render
    r.resolution_x=w;r.resolution_y=round(w*1608/3840);r.resolution_percentage=100
    r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    s.cycles.samples=int(args[2]);s.cycles.use_denoising=True;s.cycles.max_bounces=5
    crops={'SITE_DETAIL':(805,675,1570,921),'F032':(1700,110,1100,320),'EXT_BUTTRESS':(1280,120,1460,858),'core':(1670,265,1700,1080)}
    crops['COLOR_DETAIL']=crops['SITE_DETAIL']
    crops['SITE_LIGHT08']=crops['SITE_DETAIL']
    crops['CORE_LIGHT08']=crops['core']
    sun=s.objects['Sun.WEST']
    lighting=sun.rotation_euler.copy(),sun.data.energy,sun.data.angle
    for key in args[3:]:
        if key.endswith('_LIGHT08'):
            # Original Sun.WEST transform and settings from exterior.py.
            sun.rotation_euler=Vector((.92,.94,-.93)).to_track_quat('-Z','Y').to_euler()
            sun.data.energy=5.21
            sun.data.angle=.033
        cam={'SITE_LIGHT08':'SITE_MATCH','CORE_LIGHT08':'EXT_NEAR','SITE_DETAIL':'SITE_MATCH','COLOR':'SITE_MATCH','COLOR_DETAIL':'SITE_MATCH','PLAN':'ROOF_PLAN','core':'EXT_NEAR','EXT_SITE':'SITE_MATCH','EXT_SITE_fixed':'EXT_SITE'}.get(key,key)
        s.camera=s.objects[cam]
        r.use_border=r.use_crop_to_border=key in crops
        if key in crops:
            x,y,a,b=crops[key]
            r.border_min_x=(x+.03)/3840;r.border_max_x=(x+a+.03)/3840
            r.border_min_y=(1608-y-b+.03)/1608;r.border_max_y=(1608-y+.03)/1608
        r.filepath=str(dst/(key+'.png'))
        restore=colors(s) if key in ('COLOR','COLOR_DETAIL') else []
        bpy.ops.render.render(write_still=True)
        sun.rotation_euler,sun.data.energy,sun.data.angle=lighting
        for obj,original in restore:obj.data.materials[0]=original

if __name__=='__main__':render()
