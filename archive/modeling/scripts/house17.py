"""Build the day scene and study cameras without touching the 16 source."""
import bpy,sys,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
import shore17,salon17,suite17,atelier17,after17

def build():
    source=Path(bpy.data.filepath)
    assert bpy.app.background and source==root/'build/Malibu_16.blend'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha==json.loads((root/'reports/verify_16.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    for module in [shore17,salon17,suite17,atelier17,after17]:
        if hasattr(module,'cameras'):module.cameras()
        module.apply()
    s.name='Malibu • Cove and salon 17'
    s['Stage']='17 / Cove, salon, atrium, suite and workshop. See plates17.py for the night rig.'
    s['Source 16']=sha
    s.render.filepath='//../previews/revision17/'
    s.camera=s.objects['F004']
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_17.blend'),compress=True,relative_remap=False)

if __name__=='__main__':build()
