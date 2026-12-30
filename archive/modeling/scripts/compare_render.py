"""Render consistent paired camera views from a saved file. No camera or exposure overrides."""
import bpy,time,sys
from pathlib import Path
s=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:]
dst=Path(a[0]).resolve()
dst.mkdir(exist_ok=True,parents=True)
s.render.resolution_percentage=100
s.render.resolution_x=int(a[1]);s.render.resolution_y=round(int(a[1])*1608/3840)
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=20
s.cycles.use_denoising=True
s.cycles.max_bounces=4
s.cycles.samples=int(a[2])
s.render.use_persistent_data=True
s.render.use_border=False
for k in a[3:]:
    s.camera=s.objects[k]
    s.render.filepath=str(dst/(k+'.png'))
    bpy.ops.render.render(write_still=True)
    print(k,'done',flush=True)
