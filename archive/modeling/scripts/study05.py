"""Rebuild 05 from the unchanged 04 scene, including walking cameras."""
from pathlib import Path
import sys,bpy
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
assert bpy.app.background and Path(bpy.data.filepath).name=='Malibu_04.blend'
import stair05,door05
stair05.build()
door05.build()
if '--stairs-only' not in sys.argv:
    import roof05
    roof05.build()
s=bpy.context.scene
s.frame_set(1)
s.camera=s.objects['ATRIUM_MATCH']
s.render.filepath='//../previews/revision05/'
s['Stage']='05 / Straight stacked flights. Door opens into workshop. Stored cameras retain their 04 poses.'
s.name='Malibu • suspended stair 05'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_05.blend'),compress=True,relative_remap=False)
