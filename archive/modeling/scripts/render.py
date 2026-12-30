"""blender -b build/Malibu_01.blend -P scripts/render.py -- 35 4 EXT_NEAR GARAGE ..."""
import sys,bpy,time
from pathlib import Path
s=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:]
s.render.resolution_percentage=int(a[0])
s.cycles.samples=int(a[1])
s.cycles.use_denoising=True
s.cycles.max_bounces=4
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=22
root=Path(__file__).resolve().parents[1]
for key in a[2:]:
    s.camera=bpy.data.objects[key]
    s.render.filepath=str(root/'previews'/{'Malibu_01':'','Malibu_02':'coast','Malibu_03':'east/full','Malibu_04':'audit/full'}[Path(bpy.data.filepath).stem]/f'{key}.png')
    start=time.time()
    bpy.ops.render.render(write_still=True)
    print('COMPLETE',key,time.time()-start,flush=True)
