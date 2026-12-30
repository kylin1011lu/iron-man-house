"""Add the glass keepsake and two viewing positions without changing 21."""
import hashlib, json, sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
import heart22


def camera(scene,root,name,eye,point,lens,stop):
    data=bpy.data.cameras.new(name)
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    data.lens, data.clip_start=lens,.006
    matrix=root.matrix_world
    obj.location=matrix@Vector(eye)
    axis=matrix@Vector(point)-obj.location
    obj.rotation_euler=axis.to_track_quat('-Z','Y').to_euler()
    dof=data.dof
    dof.use_dof=True
    dof.focus_distance=(matrix@(heart22.PIVOT*.001)-obj.location).dot(axis.normalized())
    dof.aperture_fstop=stop
    dof.aperture_blades=9
    return obj


def bounce(scene,root):
    # A small reflection card for the brushed metal, linked only to the gift.
    key=bpy.data.lights.new('Heart | Bounce','AREA')
    key.shape='RECTANGLE'
    key.size,key.size_y=.176,.38
    key.color=(1.,.917,.807)
    key.energy=.245
    lamp=bpy.data.objects.new(key.name,key)
    scene.collection.objects.link(lamp)
    lamp.parent=root.parent
    lamp.location=root.matrix_basis@Vector((-.192,-.43,.364))
    lamp.rotation_euler=(root.matrix_basis@(heart22.PIVOT*.001)-lamp.location).to_track_quat('-Z','Y').to_euler()
    lamp.light_linking.receiver_collection=bpy.data.collections['Heart.22']


def build():
    src=Path(bpy.data.filepath)
    assert bpy.app.background and src==base/'build/Malibu_21.blend'
    sha=hashlib.sha256(src.read_bytes()).hexdigest()
    assert sha==json.loads((base/'reports/verify_21.json').read_text())['sha256']
    s=bpy.context.scene
    s.frame_set(1)
    root=heart22.build(s)
    bpy.context.view_layer.update()
    bounce(s,root)
    s.camera=camera(s,root,'HEART_22',(.176,-.833,.295),(.049,0,.102),43.5,2.5)
    camera(s,root,'DESK_22',(-.515,-1.54,.539),(.395,.275,.135),30.5,3.5)
    s.name='Malibu • Heart 22'
    s['Stage']='22 / Pepper’s gift on the books under the task lamp.'
    s['Source 21']=sha
    s.render.filepath='//../previews/revision22/'
    for screen in bpy.data.screens:
        if screen.name!='Layout':continue
        for a in screen.areas:
            if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                space=a.spaces.active
                space.camera=s.camera
                space.region_3d.view_perspective='CAMERA'
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'build/Malibu_22.blend'),compress=True,relative_remap=False)


if __name__=='__main__':build()
