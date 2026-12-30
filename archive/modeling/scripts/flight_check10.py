"""Measure the saved 10 stair meshes and probe their walking surfaces in Blender."""
from math import atan2, cos, degrees, radians, sin
from pathlib import Path
import json

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
revision = Path(bpy.data.filepath).stem.removeprefix('Malibu_')
assert bpy.app.background and revision in ('10','11','12','13','14','16','17','18','19','20')
scene.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
tracks = (-.55, 0., .55)
out = dict(file=Path(bpy.data.filepath).name, track_offsets_m=tracks,
           method='World-space evaluated geometry. Three vertical probes per tread and '
                  'landing station. Riser gaps probed horizontally at mid-height. '
                  'Point samples only. Headroom search limited to 12 m.')


def surface(ob, xy, normal, top):
    """Verify the first surface below each point and measure free space above it."""
    free = []
    for offset in tracks:
        x, y = xy + normal * offset
        ok, hit, _, _, support, _ = scene.ray_cast(
            dg, (x, y, top+.04), (0, 0, -1), distance=.08)
        assert ok and support == ob and abs(hit.z-top) < .002, (
            ob.name, offset, (x, y, top), support and support.name, hit.z)
        ok, hit, _, _, over, _ = scene.ray_cast(
            dg, (x, y, top+.008), (0, 0, 1), distance=12)
        headroom = min(12., hit.z-top) if ok else 12.
        assert headroom > 1.88, (ob.name, offset, over.name, headroom)
        free.append(headroom)
    return min(free)


def vertices(ob):
    ev = ob.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]


def turn(points):
    """Signed heading changes from measured tread centres, in plan."""
    steps = [b-a for a, b in zip(points, points[1:])]
    return [degrees(atan2(a.cross(b), a.dot(b))) for a, b in zip(steps, steps[1:])]


def span(values):
    return [round(min(values), 5), round(max(values), 5)]


def flight(label, count, start, end):
    prefix = 'Flight.' + label + '.'
    names = sorted(o.name for o in scene.objects if o.name.startswith(prefix))
    assert names == [prefix + '%02d' % i for i in range(1, count+1)], names
    centres, levels, widths, depths, head, gaps = [], [], [], [], [], []
    for name in names:
        ob = scene.objects[name]
        v = vertices(ob)
        bottom, top = min(p.z for p in v), max(p.z for p in v)
        # Use the actual top outline for centres, rather than the authored route.
        face = [p.xy for p in v if top-p.z < .0001]
        width = Vector(ob['normal_xy']).normalized()
        axes = (width, Vector((-width.y, width.x)))
        centre = Vector((0., 0.))
        for axis in axes:
            projections = [p.dot(axis) for p in face]
            centre += axis * ((max(projections)+min(projections))*.5)
        station = Vector(ob['walk_xy'])
        assert (station-centre).length < .15, (name, station, centre)
        extent = [p.xy.dot(width) for p in v]
        widths.append(max(extent)-min(extent))
        head.append(surface(ob, station, width, top))
        if label == 'HIGH':
            gap = bottom-(levels[-1] if levels else start)
            assert gap > 0., (name, gap)
            gaps.append(gap)
        if label == 'HIGH' and levels:
            # Cross the open riser from the previous tread to this one.
            delta = centre-centres[-1]
            for offset in tracks:
                x, y = centres[-1]+width*offset
                ok, _, _, _, hit, _ = scene.ray_cast(
                    dg, (x, y, bottom-gap/2), delta.to_3d().normalized(), distance=delta.length)
                assert not ok, (name, offset, hit.name)
        depths.append(top-bottom)
        centres.append(centre)
        levels.append(top)
    rises = [z-prev for z, prev in zip(levels, [start]+levels[:-1])]
    goings = [(a-b).length for a, b in zip(centres, centres[1:])]
    assert abs(levels[-1]-end) < .001, (label, levels[-1], end)
    assert max(rises)-min(rises) < .001, (label, rises)
    assert min(goings) > .20 and max(goings) < .45, (label, goings)
    out[label] = dict(count=count, width_range_m=span(widths), thickness_range_m=span(depths),
                      going_range_m=span(goings), signed_rise_range_m=span(rises),
                      support_samples=count*len(tracks), min_sampled_headroom_m=round(min(head), 4),
                      xyz_centres_at_top=[[round(c, 5) for c in (*p, z)]
                                          for p, z in zip(centres, levels)])
    if gaps:
        out[label].update(vertical_gap_range_m=span(gaps), open_riser_probes=(count-1)*len(tracks))
    return centres, levels[-1]


short, landing_z = flight('SHORT', 4, 0., .656)
landing = scene.objects['Landing | level turn']
assert abs(max(v.z for v in vertices(landing))-landing_z) < .001
head = []
for i in range(30):
    a = radians(1.5+3*i)
    normal = Vector((cos(a), sin(a)))
    head.append(surface(landing, Vector((0., 18.5))+normal*3.42, normal, landing_z))
out['LANDING'] = dict(level_m=round(landing_z, 5), support_samples=len(head)*len(tracks),
                      min_sampled_headroom_m=round(min(head), 4))
high, _ = flight('HIGH', 22, landing_z, 4.72)
low, _ = flight('LOW', 27, 0., -4.68)
for label, points in [('SHORT', short), ('HIGH', high), ('LOW', low[:15])]:
    angles = turn(points)
    sign = -1 if label == 'LOW' else 1
    assert all(sign*a > .1 for a in angles), (label, angles)
    out[label]['curved_centreline_heading_change_deg'] = round(sum(angles), 3)
tail = low[15:]
assert all(a.x < b.x for a, b in zip(tail, tail[1:]))
# The clear walk line is offset from the geometric centre by the depth
# allowed at the handrail and wall sockets. Test both, independently.
axis = sum(p.y for p in tail)/len(tail)
deviation = max(abs(p.y-axis) for p in tail)
assert abs(axis-22.0025) < .002
walk_error = max(abs(scene.objects['Flight.LOW.%02d' % i]['walk_xy'][1]-21.92) for i in range(16,28))
assert walk_error < .002
join = max(abs(a) for a in turn(low[13:17]))
assert deviation < .002 and join < 6, (deviation, join)
out['LOW'].update(curved_count=15, straight_axis_y_m=round(axis,5), walk_axis_error_m=round(walk_error,6), straight_count=len(tail), max_straight_y_error_m=round(deviation, 6),
                  max_heading_step_at_join_deg=round(join, 3))
# All three edited decks must still be closed solids, including the recessed last tread.
import bmesh
out['nonmanifold_edges']={}
for name in ('01 | Main continuous slab','Upper gallery','Garage slab'):
    bm=bmesh.new()
    bm.from_object(scene.objects[name],dg)
    bad=sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    assert not bad, (name,bad)
    out['nonmanifold_edges'][name]=bad
out['door_pivot_deg']=round(degrees(scene.objects['Workshop | door pivot'].rotation_euler.z),3)
assert out['door_pivot_deg']==90
out['passed'] = True
dest = root/'reports'/f'flight_{revision}.json'
dest.write_text(json.dumps(out, indent=2)+'\n')
print(dest, {k: out[k]['min_sampled_headroom_m'] for k in ('SHORT', 'LANDING', 'HIGH', 'LOW')})
