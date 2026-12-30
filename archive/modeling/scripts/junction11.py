"""S2, read-only join checks. Run as a standalone Blender background job on 10 or later.

blender -b build/Malibu_10.blend --python-exit-code 1 -P scripts/junction11.py
"""
from array import array
from hashlib import sha256
import json
from math import cos, degrees, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import door05
import stair10

target = Path(bpy.data.filepath).resolve()
version = target.stem.removeprefix('Malibu_')
assert bpy.app.background and version.isdigit() and int(version) >= 10
main, gallery, garage = '01 | Main continuous slab', 'Upper gallery', 'Garage slab'
shell = ('Roof | continuous sweep', 'Approach | lower crescent', 'Lounge | intermediate visor')
groups = ['21'+suffix for suffix in 'abcdefgh'] + ['42']
Z = Vector((0, 0, 1))


def signature(obj, graph):
    """Compare geometry, world transform and parenting separately from photometry."""
    ob = obj.evaluated_get(graph)
    digest = sha256(repr((ob.type, obj.parent and obj.parent.name,
                          tuple(tuple(row) for row in ob.matrix_world))).encode())
    if ob.type in {'MESH', 'CURVE'}:
        mesh = ob.to_mesh()
        for seq, field, fmt, n in ((mesh.vertices, 'co', 'f', 3), (mesh.loops, 'vertex_index', 'i', 1),
                                   (mesh.polygons, 'loop_start', 'i', 1)):
            buf = array(fmt, [0]) * (len(seq) * n)
            seq.foreach_get(field, buf)
            digest.update(buf)
        ob.to_mesh_clear()
    if ob.type == 'LIGHT':
        digest.update(repr((ob.data.energy, ob.hide_render)).encode())
    return digest.hexdigest()


def snapshot(path):
    if path != Path(bpy.data.filepath).resolve():
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    s.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    data = {group: {} for group in groups}
    for c in bpy.data.collections:
        prefix = c.name.split(' / ')[0]
        if prefix in data:
            data[prefix] = {o.name: signature(o, graph) for o in c.objects}
    for key, names in [('decks', (main, gallery, garage)), ('roof', shell)]:
        data[key] = {name: signature(s.objects[name], graph) for name in names}
    return data


def compare(before, after):
    out = {}
    for group, a in before.items():
        b = after[group]
        common = a.keys() & b.keys()
        changed = sorted(n for n in common if a[n] != b[n])
        out[group] = dict(before=len(a), after=len(b), added=len(b.keys()-a.keys()),
                          removed=len(a.keys()-b.keys()), changed=len(changed), changed_examples=changed[:4])
    return out


base = snapshot(ROOT / 'build/Malibu_09.blend')
ten = snapshot(ROOT / 'build/Malibu_10.blend')
current = ten if version == '10' else snapshot(target)
s = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
assert all(current[k] for k in groups) and current['42'] == base['42']
report = dict(file=target.name, sha256=sha256(target.read_bytes()).hexdigest(),
              method='Frame 1 evaluated vertices, polygon loops, world transforms, parents and lamp power/visibility. '
                     'No material comparison. Discrete ray samples, not continuous collision tests.',
              from_09=compare(base, current))
if version != '10':
    report['from_10'] = compare(ten, current)
    assert all(ten[k] == current[k] for k in groups + ['decks']), report['from_10']


def cast(name, start, direction, distance):
    ob = s.objects[name].evaluated_get(dg)
    inv = ob.matrix_world.inverted()
    ray = inv.to_3x3() @ direction
    ok, p, _, _ = ob.ray_cast(inv @ start, ray.normalized(), distance=distance*ray.length)
    return ob.matrix_world @ p if ok else None


def deck_probe(name, point, z, expect_deck):
    hit = cast(name, Vector((*point, z+.15)), -Z, 1.1)
    assert (hit is not None) == expect_deck, (name, point, hit)
    if hit is not None:
        assert abs(hit.z-z) < .001, (name, point, hit)


# Check both sides of the longitudinal/lateral cut boundaries beyond the 24 mm bevel.
wells = {}
for name, low, high, inside, outside, z in (
        (main, -1.25, 4.35, -.876, 1.018, 0.),
        (gallery, 1.515, 6.666, -1.073, 1.018, 4.72)):
    for i in range(41):
        d = low+.07 + (high-low-.14)*i/40
        for side, sign in ((inside, -1), (outside, 1)):
            for delta in (-.05, .05):
                deck_probe(name, stair10.line(d, side + delta*sign), z, delta > 0)
    for edge, sign in ((low, -1), (high, 1)):
        for offset in (-.6, 0, .6):
            for delta in (-.05, .05):
                deck_probe(name, stair10.line(edge + delta*sign, offset), z, delta > 0)
    wells[name] = dict(line_station_m=[low, high], side_offsets_m=[inside, outside],
                       edge_probe_inset_m=.05, inside_void=88, outside_deck=88)
for i in range(64):
    a = tau*i/64
    for radius in (2.26, 2.37):
        deck_probe(gallery, (radius*cos(a), 18.5+radius*sin(a)), 4.72, radius > 2.316)
report['openings'] = dict(wells=wells, lightwell=dict(angles=64, clear_radius_m=2.26, solid_radius_m=2.37))

# Flush joins at the top of the short flight, gallery arrival and recessed final tread.
joints = []
for a, b, fn, d, delta, z in [
        ('Flight.SHORT.04', 'Landing | level turn', stair10.pool, 0., 1., .656),
        ('Flight.HIGH.22', gallery, stair10.line, 6.666, .05, 4.72),
        ('Flight.LOW.27', garage, stair10.line, -3.75, -.05, -4.68)]:
    errors = []
    for width in (-.55, 0, .55):
        levels = []
        for sign, name in [(-1, a), (1, b)]:
            start = Vector((*fn(d + sign*delta, width), z+.04))
            ok, pt, _, _, ob, _ = s.ray_cast(dg, start, -Z, distance=.08)
            assert ok and ob.name == name and abs(pt.z-z) < .001, (name, start, ob, pt)
            levels.append(pt.z)
        errors.append(abs(levels[0]-levels[1]))
    joints.append(dict(pair=[a,b], top_m=z, pairs=len(errors), max_sampled_level_error_m=round(max(errors),6)))
report['flush_joins'] = joints

# Project the actual target lines from the reference camera into the water mesh.
cam = s.objects['ATRIUM_TURN']
through = []
for i in range(1, 23):
    ob = s.objects[f'Flight.HIGH.{i:02d}']
    dest = Vector((*ob['walk_xy'], ob['level_m']))
    delta = dest-cam.location
    if cast('Water screen', cam.location, delta.normalized(), delta.length) is not None:
        through.append(i)
report['water'] = dict(camera=cam.name, high_stations_behind_film=through,
                       method='Camera to tread walking points, water mesh only. Includes points outside frame. '
                              'Visibility through the material requires the rendered view.')

pivot = s.objects[door05.HINGE]
children = [o for o in s.objects if o.name.startswith('Workshop door | ')]
assert set(children) == set(pivot.children) and len(children) == 19
pulls = [o for o in children if o.name.startswith('Workshop door | pull')]
assert len(pulls) == 2 and abs(degrees(pivot.rotation_euler.z)-90) < .001
opened = {ob.name:ob.matrix_world.copy() for ob in children}
door = dict(camera=s.objects['DOOR_MATCH'].name, leaf_children=len(children), pull_children=len(pulls))
try:
    for closed in (True, False):
        door05.closed(closed)
        hits = []
        for x in (5.16, 5.46, 5.76):
            for h in (.5, 1., 1.8):
                ok, _, _, _, ob, _ = s.ray_cast(dg, (x,20.7,-4.68+h), (0,-1,0), distance=.65)
                assert (ok and ob in children) if closed else not ok, (closed, x, h, ob)
                if ok:
                    hits.append(ob.name)
        door['closed' if closed else 'open'] = dict(angle_deg=round(degrees(pivot.rotation_euler.z),3),
                                                     doorway_rays=9, leaf_hits=len(hits))
finally:
    door05.closed(False)
assert all(o.matrix_world == opened[o.name] for o in children)
door['restored_open'] = True
report['workshop_door'] = door


def walker(name):
    cam = s.objects[name]
    ad = cam.animation_data
    channels = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    xyz = sorted((fc for fc in channels if fc.data_path == 'location'), key=lambda fc:fc.array_index)
    def feet(f):
        return Vector(tuple(fc.evaluate(f) for fc in xyz)) - Z*cam['eye_height_m']
    def sample(f):
        right = (feet(f+1)-feet(f-1)).cross(Z).normalized()
        return feet(f), right
    return sample


down = walker('WALK_GARAGE')
up = walker('WALK_SUITE')
sides = []
for f in range(690, 741):
    foot, right = down(f)
    for h in (.255,.53,.9,1.25,1.60,1.855):
        ok, pt, _, _, ob, _ = s.ray_cast(dg, foot+Z*h, -right, distance=2.)
        if ok:
            sides.append(((pt-foot-Z*h).length, f, ob.name, h))
distance, f, ob, h = min(sides)
assert distance > .3 and ob.startswith('Workshop door | pull') and f == 722
report['WALK_GARAGE'] = dict(frames=[690,740], min_left_frame=f, obstacle=ob, probe_height_m=h,
                              min_left_m=round(distance,5), spare_at_width_0_60_m=round(distance-.30,5))

overhead = {}
for f in range(780,961):
    foot, right = up(f)
    for offset in (-.30,-.15,0,.15,.30):
        ok, pt, _, _, ob, _ = s.ray_cast(dg, foot+right*offset+.242*Z, Z, distance=12)
        assert ok and pt.z-foot.z > 1.88, (f,offset,ob)
        overhead.setdefault(ob.name,[]).append((pt.z-foot.z, f, offset))


def summary(rows):
    h,f,x = min(rows)
    return dict(first_frame=rows[0][1],last_frame=rows[-1][1],samples=len(rows),
                min_height_m=round(h,5),frame_at_min=f,offset_at_min_m=x)


report['WALK_SUITE'] = dict(frames=[780,960], offsets_m=[-.30,-.15,0,.15,.30],
                            by_first_hit={name:dict(full_width=summary(rows),
                            centreline=summary([r for r in rows if r[2]==0]) if any(r[2]==0 for r in rows) else None)
                            for name, rows in overhead.items()})
assert min(overhead[gallery])[1] == 823 and shell[1] in overhead
report['passed'] = True
out = ROOT / 'reports' / f'junction_{version}.json'
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(out, report['WALK_GARAGE'], report['WALK_SUITE'])
