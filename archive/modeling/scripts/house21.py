"""Swap the four old placeholder meshes in situ. Leave the housing and camera tracks intact."""
import hashlib, json, sys
from pathlib import Path
import bpy
from math import radians
from mathutils import Vector
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
import fleet21

def build():
    source=Path(bpy.data.filepath)
    assert bpy.app.background and source==base/'build/Malibu_20.blend'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha==json.loads((base/'reports/verify_20.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    m=fleet21.palette()
    for key,(style,name,*_) in fleet21.CARS.items():
        anchor=s.objects['Vehicles.'+style]
        assert anchor.parent==s.objects['Vehicles.Root']
        for obj in list(anchor.children):
            assert obj.type=='MESH' and not obj.children and (
                obj.name.startswith(anchor.name+'.') or obj.name=='Atelier | '+style+' lamps and hubs')
            data=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            if data.users==0:bpy.data.meshes.remove(data)
        # The first-film Roadster shows its front wheel past the workbench.
        anchor.rotation_euler.z=radians(dict(audi=-33,cobra=-31,saleen=-32,tesla=-41)[key])
        fleet21.assemble(key,anchor,m)
    # Step in front of the bench for a second, unobstructed view of the lineup.
    d=bpy.data.cameras.new('FLEET_21')
    cam=bpy.data.objects.new(d.name,d)
    s.collection.objects.link(cam)
    d.lens,d.clip_start=14.13,.019
    cam.location=(-1.628,11.22,-3.375)
    cam.rotation_euler=(Vector((-.34,5.42,-3.942))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.name='Malibu • Garage 21'
    s['Stage']='21 / R8, Cobra, S7 and Roadster. Daylight, garage low angle.'
    s['Source 20']=sha
    s.render.filepath='//../previews/revision21/'
    s.camera=s.objects['CARS_17']
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for a in screen.areas:
                if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                    space=a.spaces.active
                    space.camera=s.camera
                    space.region_3d.view_perspective='CAMERA'
                    space.overlay.show_overlays=False
                    space.shading.color_type='MATERIAL'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'build/Malibu_21.blend'),compress=True,relative_remap=False)
if __name__=='__main__':build()
