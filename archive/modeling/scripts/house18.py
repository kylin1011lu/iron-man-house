"""Build the 18 court and headland on the verified 17 file."""
import bpy,sys,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
import court18,shore18

def build():
    source=Path(bpy.data.filepath)
    assert bpy.app.background and source==root/'build/Malibu_17.blend'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha==json.loads((root/'reports/verify_17.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    court18.cameras()
    court18.apply()
    shore18.apply()
    s.name='Malibu • Atrium and Pacific bluff 18'
    s['Stage']='18 / Gallery return, lanterns and stone, headland and terraces. plates18.py supplies the night rig.'
    s['Source 17']=sha
    s.render.filepath='//../previews/revision18/'
    s.camera=s.objects['HALL_18']
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for a in screen.areas:
                if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                    a.spaces.active.camera=s.camera
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_18.blend'),compress=True,relative_remap=False)
if __name__=='__main__':build()
