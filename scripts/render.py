"""Render a saved camera without modifying the .blend file."""
import argparse
import json
import sys
from pathlib import Path
import bpy

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--camera', default='EXT_NEAR')
parser.add_argument('--device', choices=['CPU', 'METAL', 'CUDA', 'OPTIX', 'HIP', 'ONEAPI'], default='CPU')
parser.add_argument('--width', type=int, default=1920)
parser.add_argument('--samples', type=int, default=32)
parser.add_argument('--output', type=Path, default=Path('renders/preview.png'))
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
if args.width < 16 or args.samples < 1:
    parser.error('width must be >= 16 and samples must be >= 1')
scene = bpy.context.scene
camera = scene.objects.get(args.camera)
if camera is None or camera.type != 'CAMERA':
    parser.error('Unknown camera. Available: ' + ', '.join(sorted(o.name for o in scene.objects if o.type == 'CAMERA')))
scene.frame_set(1)
scene.camera = camera
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
if args.device != 'CPU':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = args.device
    prefs.get_devices()
    found = []
    for device in prefs.devices:
        device.use = device.type == args.device
        if device.use:
            found.append(device.name)
    if not found:
        raise RuntimeError(f'No {args.device} device found. Use --device CPU.')
    scene.cycles.device = 'GPU'
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu = False
scene.cycles.max_bounces = 8
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width * 1608 / 3840)
scene.render.resolution_percentage = 100
scene.render.use_border = False
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
output = args.output.resolve()
output.parent.mkdir(parents=True, exist_ok=True)
scene.render.filepath = str(output)
bpy.ops.render.render(write_still=True)
print(json.dumps({'camera': camera.name, 'device': args.device, 'output': str(output)}))
