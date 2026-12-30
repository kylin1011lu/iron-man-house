"""Read-only audit: Blender -b build/Malibu_03.blend -P scripts/west_check.py (03–14 and 16–20)."""
from pathlib import Path
from itertools import groupby
import json
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
stem = Path(bpy.data.filepath).stem
assert stem in ('Malibu_03', 'Malibu_04', 'Malibu_05','Malibu_06','Malibu_07','Malibu_08','Malibu_09','Malibu_10','Malibu_11','Malibu_12','Malibu_13','Malibu_14','Malibu_16','Malibu_17','Malibu_18','Malibu_19','Malibu_20')
s = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
r = s.render
W, H = r.resolution_x, r.resolution_y
assert (W, H) == (3840, 1608)
left, top = 334, 249
# Hand readings from previews/audit/film/west.png. Local x -> first white,
# first non-white after front wall, approximate first foreground pixel below stone.
reference = {300: (593, 683, 752), 430: (607, 695, 780), 535: (615, 702, 798)}


def camera_record(ob):
    c = ob.data
    proj = ob.calc_matrix_camera(dg, x=W, y=H, scale_x=r.pixel_aspect_x, scale_y=r.pixel_aspect_y)
    return dict(type=c.type, lens_mm=c.lens, sensor_fit=c.sensor_fit,
                sensor_width_mm=c.sensor_width, sensor_height_mm=c.sensor_height,
                shift_x=c.shift_x, shift_y=c.shift_y, ortho_scale=c.ortho_scale,
                clip_start=c.clip_start, clip_end=c.clip_end,
                matrix_world=list(map(list, ob.matrix_world)), projection_matrix=list(map(list, proj)))


cameras = {ob.name: camera_record(ob.evaluated_get(dg))
           for ob in sorted(s.objects, key=lambda o: o.name) if ob.type == 'CAMERA'}
cam = s.objects['EXT_NEAR'].evaluated_get(dg)
assert cam.data.type == 'PERSP'
frame = cam.data.view_frame(scene=s)
xmin, xmax = min(p.x for p in frame), max(p.x for p in frame)
ymin, ymax = min(p.y for p in frame), max(p.y for p in frame)
origin = cam.matrix_world.translation
rotation = cam.matrix_world.to_quaternion()


def first_hit(x, y):
    u = xmin + (x + left + .5) / W * (xmax - xmin)
    v = ymax - (y + top + .5) / H * (ymax - ymin)
    ray = rotation @ Vector((u, v, frame[0].z)).normalized()
    ok, _, _, _, ob, _ = s.ray_cast(dg, origin, ray, distance=cam.data.clip_end)
    if ok and ob.name.startswith('Infinity pool'):
        return 'wall'
    if ok and ob.name.startswith('Pool stone'):
        return 'stone'
    return 'other'


def measure(x, ref):
    spans = []
    for part, rows in groupby(range(450, 865), key=lambda y: first_hit(x, y)):
        ys = list(rows)
        spans.append((part, ys[0], ys[-1] + 1))
    # The rear edge can also have the pool object ID. Use the largest uninterrupted band.
    _, a, b = max((span for span in spans if span[0] == 'wall'), key=lambda span: span[2]-span[1])
    stone = sum(stop-start for name,start,stop in spans if name == 'stone' and start >= b)
    target = dict(wall_top_y=ref[0], wall_bottom_y=ref[1], visible_stone_px=ref[2]-ref[1])
    model = dict(wall_top_y=a, wall_bottom_y=b, visible_stone_px=stone)
    return dict(x=x, reference=target, model=model, delta_px={k:model[k]-v for k,v in target.items()},
                spans=spans, stone_truncated=spans[-1][0] == 'stone')


cuts = [measure(x, ref) for x, ref in reference.items()]
mae = {k: round(sum(abs(row['delta_px'][k]) for row in cuts)/len(cuts), 2) for k in cuts[0]['delta_px']}
report = dict(file=stem, camera=cam.name, frame=s.frame_current, resolution=[W,H],
              pixel_aspect=[r.pixel_aspect_x, r.pixel_aspect_y], crop_xywh=[left,top,1450,865],
              reference_image='previews/audit/film/west.png',
              notes='原片为人工估读，石基下缘受植被和阴影影响，误差较大。坐标相对裁剪图左上角，向下为正。'
                    '按像素中心投射，记录最近几何体，忽略材质。白墙取最长连续段，区间含上缘、不含下缘。'
                    '石基厚度为白墙以下可见石基像素合计。差值为模型减原片。相机矩阵按行记录，世界坐标单位为米。',
              cuts=cuts, mae_px=mae, cameras=cameras)
(root/'reports'/('west_'+stem[-2:]+'.json')).write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
for row in cuts:
    print(row)
print('MAE',mae,'cameras',len(cameras),'frame',s.frame_current)
