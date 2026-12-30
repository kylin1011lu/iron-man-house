"""Render the recovered pullback as a Cycles preview. Optional flags after -- are width and samples."""
import sys,bpy
from pathlib import Path
s=bpy.context.scene
s.camera=s.objects['SEA_PULLBACK']
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=Path(a[0]) if a else Path(__file__).resolve().parents[1]/'previews'/'frames'
out.mkdir(parents=True,exist_ok=True)
width=int(a[1]) if len(a)>1 else 960
s.render.resolution_percentage=100
s.render.resolution_x=width
s.render.resolution_y=round(width*1608/3840)
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=10
s.render.filepath=str(out.resolve())+'/sea_'
s.render.use_overwrite=False
s.cycles.samples=int(a[2]) if len(a)>2 else 4
s.cycles.use_denoising=True
s.cycles.max_bounces=4
s.frame_end=s.camera['end_frame']
bpy.ops.render.render(animation=True)
