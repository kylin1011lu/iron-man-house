"""Inspect the west court, core and east wing in matching 4K film coordinates. Runs in Blender, never saves the scene."""
import bpy,sys
from pathlib import Path
s=bpy.context.scene
bounds={'west':('EXT_NEAR',334,249,1450,865),'core':('EXT_NEAR',1670,265,1700,1080),'east':('F003',2280,404,500,310),'west_oblique':('F032',1390,85,970,555)}
a=sys.argv[sys.argv.index('--')+1:]
dest=Path(a[0]);dest.mkdir(exist_ok=True,parents=True)
s.render.engine='CYCLES'
s.cycles.samples=int(a[1]);s.cycles.max_bounces=4;s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.resolution_percentage=100
s.render.use_border=True;s.render.use_crop_to_border=True
for name in (a[2:] or bounds):
    camera,x,y,w,h=bounds[name]
    s.camera=s.objects[camera]
    s.render.border_min_x=(x+.03)/3840
    s.render.border_max_x=(x+w+.03)/3840 if x+w<3840 else 1.
    s.render.border_min_y=(1608-y-h+.03)/1608
    s.render.border_max_y=(1608-y+.03)/1608
    s.render.filepath=str(dest.resolve()/(name+'.png'))
    bpy.ops.render.render(write_still=True)
