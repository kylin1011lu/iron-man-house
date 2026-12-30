"""Produce comparison views, as well as matched alternate poses from the same saved 05 model."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
import door05,stair05
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
dst=Path(args[0]).resolve()
dst.mkdir(exist_ok=True,parents=True)
width=int(args[1])
r=s.render
r.resolution_x=width;r.resolution_y=round(width*1608/3840);r.resolution_percentage=100
r.use_border=False;r.use_persistent_data=True
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
s.cycles.samples=int(args[2]);s.cycles.use_denoising=True;s.cycles.max_bounces=5
for name in args[3:]:
    door05.closed(name=='GARAGE_DOOR')
    stair05.interior_light(s,name in ('STAIRS','GARAGE_DOOR','FLOATING_DETAIL'),atrium=name=='STAIRS')
    if name=='GARAGE_DOOR':s.view_settings.exposure=-1.08
    cam={'STAIRS':'ATRIUM_MATCH','GARAGE_DOOR':'DOOR_MATCH','EXT_SITE':'SITE_MATCH','core':'EXT_NEAR'}.get(name,name.removesuffix('_fixed'))
    s.camera=s.objects[cam]
    r.use_border=r.use_crop_to_border=name=='core'
    if r.use_border:
        assert width==3840
        r.border_min_x=1670.03/3840;r.border_max_x=3370.03/3840
        r.border_min_y=263.03/1608;r.border_max_y=1343.03/1608
    r.filepath=str(dst/(name+'.png'))
    bpy.ops.render.render(write_still=True)
door05.closed(False)
