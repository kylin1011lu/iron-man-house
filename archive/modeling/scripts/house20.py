"""Build the 20 water court, soffit and cliff on the verified 19 file."""
import bpy,sys,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
import soffit20,water20,rock20

def build():
    source=Path(bpy.data.filepath)
    assert bpy.app.background and source==root/'build/Malibu_19.blend'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha==json.loads((root/'reports/verify_19.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    soffit20.cameras()
    soffit20.apply()
    water20.apply()
    rock20.apply()
    s.name='Malibu • Water court and headland 20'
    s['Stage']='20 / Water curtain, open stair, lounge soffit, jointed cliffs. plates20.py supplies the night rig.'
    s['Source 19']=sha
    s.render.filepath='//../previews/revision20/'
    s.camera=s.objects['F004']
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for a in screen.areas:
                if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                    a.spaces.active.camera=s.camera
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_20.blend'),compress=True,relative_remap=False)
if __name__=='__main__':build()
