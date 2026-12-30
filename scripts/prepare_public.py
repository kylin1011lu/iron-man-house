"""Create a standalone public copy. Run on the original file with Blender."""
import json
import sys
from pathlib import Path
import bpy

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
scene = bpy.context.scene
before = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes)}
removed = []
for camera in bpy.data.cameras:
    camera.background_images.clear()
for image in list(bpy.data.images):
    if image.source == 'FILE':
        assert not bpy.data.user_map().get(image), f"Image is still used by the scene: {image.name}"
        removed.append(image.name)
        bpy.data.images.remove(image)
# Appended camera data can retain provenance paths without being linked libraries.
for camera in bpy.data.cameras:
    if camera.library_weak_reference:
        camera.library_weak_reference.filepath = '//Malibu_12.blend'
scene.frame_set(1)
scene.camera = scene.objects['EXT_NEAR']
scene.render.filepath = '//renders/'
scene.cycles.device = 'CPU'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.use_local_camera = False
            space.camera = scene.camera
            space.shading.type = 'SOLID'
            space.shading.color_type = 'MATERIAL'
            space.region_3d.view_perspective = 'CAMERA'
            space.region_3d.view_camera_zoom = 0
assert before == {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes)}
assert not bpy.data.libraries and not bpy.data.sounds and not bpy.data.texts
out.parent.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
print('PUBLIC_COPY', json.dumps({**before, 'removed_reference_images': len(removed), 'camera': scene.camera.name}))
