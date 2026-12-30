"""Blender Workbench playblast. Render to an empty scratch directory; encode separately."""
import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
s.camera=bpy.data.objects[args[0]]
s.render.engine='BLENDER_WORKBENCH'
s.display.render_aa='5'
s.display.shading.light='STUDIO'
s.display.shading.color_type='MATERIAL'
s.display.shading.studio_light='paint.sl'
s.display.shading.show_object_outline=False
s.display.shading.show_cavity=True
s.display.shading.cavity_type='WORLD'
s.display.shading.curvature_ridge_factor=1.2
s.display.shading.cavity_ridge_factor=1.1
s.display.shading.cavity_valley_factor=1.5
s.display.matcap_ssao_distance=1.25
s.display.matcap_ssao_samples=12
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.render.resolution_percentage=100
s.render.resolution_x=1280
s.render.resolution_y=536
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=94
s.render.filepath=str(Path(args[1]).resolve())+'/frame_'
# Display only the thin framing of translucent surfaces in the solid review pass.
for o in s.objects:
    if o.type=='MESH' and o.active_material and o.active_material.name.startswith(('Clear panels','Outer glass')):
        o.hide_render=True
if len(args)>2:
    for f in map(int,args[2:]):
        s.frame_set(f)
        s.render.filepath=str(Path(args[1]).resolve())+'/pilot_%04d.jpg'%f
        bpy.ops.render.render(write_still=True)
else:
    s.frame_end=s.camera['end_frame']
    bpy.ops.render.render(animation=True)
