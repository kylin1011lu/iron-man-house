"""Inspect the public scene and fail if a required external asset is present."""
import hashlib
import json
import sys
from pathlib import Path
import bpy

scene = bpy.context.scene
assert not bpy.data.libraries, 'Linked libraries present'
assert not bpy.data.sounds and not bpy.data.texts, 'Unexpected audio or embedded scripts'
assert not any(c.background_images for c in bpy.data.cameras), 'Reference backgrounds present'
assert not any(i.source in {'FILE', 'MOVIE', 'SEQUENCE'} for i in bpy.data.images), 'External or packed reference images present'
assert not [f for f in bpy.data.fonts if f.filepath != '<builtin>'], 'External fonts present'
cameras = sorted(o.name for o in scene.objects if o.type == 'CAMERA')
assert all(name in cameras for name in ['EXT_NEAR', 'F004', 'SUITE_17', 'GARAGE', 'DESK_22', 'HEART_22'])
path = Path(bpy.data.filepath)
report = {
    'file': path.name,
    'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
    'bytes': path.stat().st_size,
    'blender': bpy.app.version_string,
    'objects': len(bpy.data.objects),
    'meshes': len(bpy.data.meshes),
    'materials': len(bpy.data.materials),
    'camera_count': len(cameras),
    'cameras': cameras,
    'default_camera': scene.camera.name,
    'reference_images': len(bpy.data.images),
    'linked_libraries': len(bpy.data.libraries),
    'sounds': len(bpy.data.sounds),
    'embedded_scripts': len(bpy.data.texts),
    'passed': True,
}
if '--' in sys.argv:
    output = Path(sys.argv[sys.argv.index('--') + 1])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(report, ensure_ascii=False))
