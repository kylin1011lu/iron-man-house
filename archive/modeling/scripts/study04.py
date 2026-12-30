"""Build on the connected 03 study. Keep source file and all camera transforms intact."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
assert bpy.app.background and Path(bpy.data.filepath).name=='Malibu_03.blend'
import west_court,seaward,coastal_detail,canopy04
west_court.build()
seaward.build()
canopy04.build()
bpy.context.view_layer.update()
coastal_detail.build()
s=bpy.context.scene
s.name='Malibu • pool court and sea facade 04'
s['Stage']='04 / West pool, garden, facade and coastal study. Interior geometry still in review.'
s.frame_set(1)
s.camera=s.objects['EXT_NEAR']
s.render.filepath='//../previews/audit/04/'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_04.blend'),compress=True,relative_remap=False)
