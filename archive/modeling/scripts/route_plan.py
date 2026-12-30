"""Export the saved spatial study's XY outlines and evaluated camera locations.

Run: blender -b build/Malibu_01.blend --python-exit-code 1 -P scripts/route_plan.py
No scene or camera data are saved. Array index zero corresponds to frame 1.
"""
import bpy
import json
from collections import Counter, defaultdict
from math import dist, isfinite
from pathlib import Path

SCENE = bpy.context.scene
NAMES = ('WALK_GARAGE', 'WALK_SUITE', 'DRIVE_IN')


def xy(ob, vertex):
    p = ob.matrix_world @ vertex.co
    return (round(p.x, 3), round(p.y, 3))


def rims(name):
    """Walk top-face boundary edges, excluding triangulation and Boolean bridges."""
    ob = SCENE.objects[name]
    vertices = ob.data.vertices
    z = max(v.co.z for v in vertices)
    top = [p for p in ob.data.polygons if all(abs(vertices[i].co.z-z) < .001
                                              for i in p.vertices)]
    edges = Counter(e for p in top for e in p.edge_keys)
    neighbors = defaultdict(list)
    for (a, b), count in edges.items():
        if count == 1:
            neighbors[a].append(b)
            neighbors[b].append(a)
    assert neighbors and all(len(n)==2 for n in neighbors.values()), name
    loops = []
    while neighbors:
        start = cur = min(neighbors)
        prev = None
        line = []
        while True:
            line.append(xy(ob, vertices[cur]))
            a, b = neighbors.pop(cur)
            prev, cur = cur, (a if a!=prev else b)
            if cur == start:
                break
        loops.append(line+[line[0]])
    # Outer perimeter precedes the stairwell or pool opening.
    def area(line):
        return abs(sum(a*d-b*c for (a,b),(c,d) in zip(line,line[1:])))
    return sorted(loops,key=area,reverse=True)


def foot(name):
    # These glazing and ramp strips are lofts with their lower rail first.
    ob = SCENE.objects[name]
    vertices = ob.data.vertices
    n = len(vertices)//2
    assert len(ob.data.polygons) == n-1 and len(vertices) == 2*n, name
    return [xy(ob,v) for v in vertices[:n]]


def plan():
    main, atrium = rims('01 | Main continuous slab')
    outer = foot('Ramp wall')
    inner = foot('Ramp wall.001')
    # The slab is continuous below the garage threshold. Remove the segment
    # spanning the vehicle entrance so the map shows the open passage.
    garage = rims('Garage slab')[0][:-1]
    start = min(range(len(garage)),key=lambda k:dist(garage[k],outer[0]))
    step = min((-1,1),key=lambda d:dist(garage[(start+d)%len(garage)],outer[0]))
    garage = [garage[(start+step*i)%len(garage)] for i in range(len(garage))]
    assert dist(garage[0],outer[0]) < .35 and abs(garage[-1][0]-inner[0][0]) < .35
    garage[0] = outer[0]
    garage.append(inner[0])
    # 0–3 platforms, 4–5 atrium, 6–9 ground glazing, 10–12 garage/ramp.
    return [main, rims('Infinity pool')[0], rims('Upper gallery')[0],
            rims('Guest terrace')[0], atrium, foot('Water screen'),
            foot('Panorama.Panes'), foot('Garden frontage.Panes'),
            foot('Garden side wing.Panes'), foot('Foyer.Panes'),
            garage, outer, inner]


def tracks():
    cams = {name:SCENE.objects[name] for name in NAMES}
    ends = {name:int(ob['end_frame']) for name,ob in cams.items()}
    assert SCENE.frame_start == 1 and max(ends.values()) <= SCENE.frame_end
    result = {name:[] for name in cams}
    initial = SCENE.frame_current
    try:
        for frame in range(1,max(ends.values())+1):
            SCENE.frame_set(frame)
            for name,ob in cams.items():
                if frame <= ends[name]:
                    point = ob.matrix_world.translation
                    assert all(isfinite(c) for c in point)
                    result[name].append([round(c,4) for c in point])
    finally:
        SCENE.frame_set(initial)
    for name,pts in result.items():
        length = sum(dist(a,b) for a,b in zip(pts,pts[1:]))
        assert len(pts)==ends[name] and abs(length-cams[name]['distance_m']) < .03
        print(name, len(pts), 'frames', round(length,3), 'm', pts[0], pts[-1])
    return result


def main():
    data = dict(lines=plan(),tracks=tracks())
    out = Path(__file__).resolve().parents[1]/'reports/route_plan.json'
    encoded = json.dumps(data,separators=(',',':'),allow_nan=False).encode()
    assert len(encoded)<200000
    out.write_bytes(encoded)
    print(out, len(encoded), 'bytes')


if __name__ == '__main__':
    main()
