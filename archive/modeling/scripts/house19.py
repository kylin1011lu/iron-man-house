"""Build the 19 music terrace and foothills on the verified 18 file."""
import bpy,sys,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
import music19,range19

def build():
    source=Path(bpy.data.filepath)
    assert bpy.app.background and source==root/'build/Malibu_18.blend'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha==json.loads((root/'reports/verify_18.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    music19.camera()
    music19.apply()
    range19.apply()
    s.name='Malibu • Salon and mountain pass 19'
    s['Stage']='19 / Swept steps, curved jamb, piano, coastal valley and sandstone. plates19.py supplies the night rig.'
    s['Source 18']=sha
    s.render.filepath='//../previews/revision19/'
    s.camera=s.objects['SALON_19']
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for a in screen.areas:
                if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                    a.spaces.active.camera=s.camera
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_19.blend'),compress=True,relative_remap=False)
if __name__=='__main__':build()
