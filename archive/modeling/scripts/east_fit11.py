"""Read-only A1 horizontal registration test. Blender -b build/Malibu_10.blend -P scripts/east_fit11.py"""
import hashlib
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
src = Path(bpy.data.filepath)
assert bpy.app.background and src.stem == 'Malibu_10'
scene = bpy.context.scene
W, H = scene.render.resolution_x, scene.render.resolution_y
assert (W, H, scene.render.resolution_percentage) == (3840, 1608, 100)
graph = bpy.context.evaluated_depsgraph_get()
ref = json.loads((ROOT/'reports/east_09.json').read_text())['views']
old = json.loads((ROOT/'reports/model_check_02.json').read_text())['anchors']
pb = 'EXT_PULLBACK'

# Existing reference locations from east_check.py. These are silhouette positions,
# not the 3D markers selected when the first cameras were solved.
parts = {'roof': ['East roof | perimeter'], 'glass': ['Guest glazing.Panes'],
         'slab': ['Guest terrace', 'East | radiused parapet'],
         'pedestal': ['East | tapered haunch','East | core','East | concave return'],
         'palm_terrace': ['01 | Main continuous slab', 'East | palm court cap']}

# Independent manual x readings on the original 3840 x 1608 frames, in order:
# pool left/right stop, outer stair, low canopy left and right, then the
# projected face-centres of three feet on the garage. The oblique stair is
# obscured. Two bright upper ribbon strips are uncertain; never use for fitting.
checks = ['pool_L','pool_R','garden_stair','front_L','front_R','toe_1','toe_3','toe_4']
film = {'EXT_NEAR':     [488,1198,787,1877,3294,2146,2368,2495],
        'EXT_PULLBACK': [1022,1436,1179,1824,2636,1977,2103,2175],
        'F003':         [1329,1614,1430,1877,2426,1980,2065,2115],
        'F032':         [1485,1776,None,1948,2670,2131,2225,2285]}
strips = {'EXT_NEAR': [1156,1345], pb: [1405,1518], 'F003': [1590,1666]}


def foot(obj, i):
    vs = obj.data.vertices
    return obj.matrix_world @ ((vs[i].co + vs[i+1].co) / 2)


def legacy():
    audit = {}
    for label, entry in old.items():
        name = entry['object']
        obj = scene.objects.get(name)
        if obj is None:
            audit[label] = {'object': name, 'status': 'removed'}
            continue
        anchor = Vector(entry['position_m'])
        if name.startswith('Buttress'):
            q = foot(obj, 64 if label.startswith('toe') else 0)
        elif obj.type == 'CURVE':
            q = obj.matrix_world @ obj.data.splines[0].points[0].co.xyz
        else:
            q = min((obj.matrix_world @ v.co for v in obj.data.vertices), key=lambda v:(v-anchor).length)
        audit[label] = dict(object=name, status='retained' if (q-anchor).length<.001 else 'changed',
                            distance_m=round((q-anchor).length,4))
    return audit


def mesh(name):
    obj = scene.objects[name].evaluated_get(graph)
    data = obj.to_mesh()
    try:
        p = np.array([obj.matrix_world @ v.co for v in data.vertices], dtype=float)
        e = np.array([edge.vertices[:] for edge in data.edges], dtype=int)
        return p, e
    finally:
        obj.to_mesh_clear()


east = {part: [mesh(n) for n in names if n in scene.objects] for part,names in parts.items()}
roof = mesh('Roof | continuous sweep')[0]
front = roof[(roof[:,2] < 4) & (roof[:,1] < 4)]
anchors = [mesh(n)[0] for n in ['Pool | end stop','Pool | end stop.001','Stair spandrel']]
anchors += [front, roof] + [np.array([foot(scene.objects[f'Buttress.{i:02}'],64)]) for i in (1,3,4)]
mullions = [mesh(f'Upper ribbon.Mullion.{n:03}')[0].mean(axis=0) for n in (1,2)]


def camera(key):
    cam = scene.objects[key].evaluated_get(graph)
    assert cam.data.type == 'PERSP' and cam.data.sensor_width == 36 and not cam.data.shift_x and not cam.data.shift_y
    inverse = np.asarray(cam.matrix_world.normalized().inverted(), dtype=float)
    def project(pts, dx=0., slide=0., shift=0., scale=1.):
        # dx changes the model in world X. slide moves the camera along camera
        # right. shift is a horizontal image translation in pixels.
        eye = pts @ inverse[:3,:3].T + inverse[:3,3] + dx * inverse[:3,0]
        k = -(W * cam.data.lens / cam.data.sensor_width * scale) / eye[:,2]
        return np.column_stack((W/2 + shift + (eye[:,0]-slide)*k, H/2 - eye[:,1]*k))
    # Check the vectorised convention against Blender, independent of any crop.
    sample = roof[::1500]
    uv = [world_to_camera_view(scene,cam,Vector(p)) for p in sample]
    assert np.max(np.abs(project(sample)-[(p.x*W,(1-p.y)*H) for p in uv])) < .01
    def controls(**params):
        return np.array([fn(project(p, **params)[:,0]) for p,fn in zip(anchors, [min,max,min,min,max,min,min,min])])
    def outlines(**params):
        result = []
        for part, objects in east.items():
            row = ref[key][part]['at_y']
            maxima = []
            for points,edges in objects:
                screen = project(points, **params)
                if row is None:
                    maxima.append(screen[:,0].max())
                    continue
                a,b = screen[edges[:,0]],screen[edges[:,1]]
                mask = (a[:,1] > row) != (b[:,1] > row)
                if mask.any():
                    u,v = a[mask],b[mask]
                    maxima.append((u[:,0]+(v[:,0]-u[:,0])*(row-u[:,1])/(v[:,1]-u[:,1])).max())
            result.append(max(maxima))
        return np.array(result)
    return project, controls, outlines


def score(diff):
    return dict(mean_abs_px=round(float(np.abs(diff).mean()),2), median_signed_px=round(float(np.median(diff)),2),
                max_abs_px=round(float(np.abs(diff).max()),2), delta_x_px=diff.round(2).tolist())


cams = {name:camera(name) for name in film}
expected = {k: np.array([ref[k][part]['reference_x'] for part in parts]) for k in cams}
# Common shift selected on the east at EXT_PULLBACK only. Test on the rest of
# the house. For a physical alternative, find one world-X translation on that
# camera and re-evaluate all silhouettes (including the two fixed scan lines).
pb_shift = -np.median(cams[pb][2]()-expected[pb])
move = 0.
for _ in range(4):
    response = cams[pb][2](dx=move)
    derivative = (cams[pb][2](dx=move+.01)-response)/.01
    move += np.median((expected[pb]-response)/derivative)

views = {}
for key,(project,control,outline) in cams.items():
    other = np.array(film[key], dtype=float)
    valid = np.isfinite(other)
    x = control()[valid]
    error = other[valid]-x
    # Fit using no east-wing targets. Focal scale changes both axes. Recompute
    # the glass/pier intersections at their original image y after scaling.
    shift = np.median(error)
    zoom,offset = np.linalg.lstsq(np.column_stack([x-W/2,np.ones_like(x)]),error,rcond=None)[0]
    rates = control(slide=1.)[valid]-x
    slide,comp = np.linalg.lstsq(np.column_stack([rates,np.ones_like(x)]),error,rcond=None)[0]
    trials = {'saved': {}, 'shift_from_other': dict(shift=shift),
              'zoom_shift_from_other': dict(scale=1+zoom,shift=offset),
              'slide_shift_from_other': dict(slide=slide,shift=comp)}
    if key==pb:
        trials['shift_from_east'] = dict(shift=pb_shift)
        # Test sensitivity to the three related feet. Their positions depend on
        # modelling the returns to the cliff and should not count as three
        # independent confirmations of a camera change.
        count = checks.index('toe_1')
        z,b = np.linalg.lstsq(np.column_stack([x[:count]-W/2,np.ones(count)]),error[:count],rcond=None)[0]
        trials['zoom_shift_without_feet'] = dict(scale=1+z,shift=b)
    tests = {}
    for variant, params in trials.items():
        tests[variant] = dict(parameters={n:round(float(v),6) for n,v in params.items()},
                              other=score(control(**params)[valid]-other[valid]),
                              east=score(outline(**params)-expected[key]))
    checks_here = {n:int(x) for n,x in zip(checks,film[key]) if x is not None}
    result = dict(other_reference_x=checks_here, other_model_x=control()[valid].round(2).tolist(),
                  east_reference_x=expected[key].tolist(), east_at_y=[ref[key][p]['at_y'] for p in parts],
                  east_model_x=outline().round(2).tolist(), tests=tests,
                  east_after_pb_world_x_move=score(outline(dx=move)-expected[key]))
    if key in strips:
        m = project(np.array(mullions))[:,0]
        result['uncertain_upper_ribbon'] = dict(film_x=strips[key], model_x=m.round(2).tolist(),
                                                delta_px=(m-strips[key]).round(2).tolist())
    views[key] = result
    print(key, 'before', tests['saved']['east']['delta_x_px'], 'world x trial',result['east_after_pb_world_x_move']['mean_abs_px'])
    for n,d in tests.items():
        print(n,d['parameters'],'MAE other/east:',d['other']['mean_abs_px'],d['east']['mean_abs_px'])

report = dict(file=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),frame=scene.frame_current,
    resolution=[W,H], east_order=list(parts), pb_world_x_move_m=round(float(move),5),
    method=[
        'Model minus film x at 3840x1608. East references and scan rows from reports/east_09.json. Other x values manually read in references/frames, top-left origin. Delta arrays follow the listed order, skipping missing references.',
        'Evaluated isolated profiles. Garden stair = outer left edge. Front L = low sweep left end at z<4,y<4 world m. Front R = right end of sweep. Toe marks use front edge midpoints from the 10 control cages. No pixel-visibility or materials test.',
        'Upper ribbon mullions .001 and .002 compared only provisionally to bright vertical strips. These may be reflections or different uprights. Excluded from all fits. No correspondence assumed for F032.',
        'shift: +right pixels. scale: focal ratio about image centre. slide: metres along camera right. Translation alone minimises absolute errors. Two-parameter diagnostics use least squares on non-east controls only. Tests stay in memory. No camera saved.',
        'For EXT_PULLBACK zoom_shift_without_feet excludes the three toe points from fitting, then scores all other targets and east. Do not infer a camera error if this variant and the eight-point fit disagree.',
        'World move is a hypothetical common X offset for east profiles only, fitted on EXT_PULLBACK. The largest palm terrace x belongs to its cap. Do not translate the shared main slab.',
        'Control selection is independent of east points for these tests, but existing cameras and model were already informed by the plates. Not a new blind validation. No unique inference of 3D camera pose or shape from horizontal fits.',
        'Legacy distances compare available 10 control vertices to reports/model_check_02.json. For buttresses and palm use original midpoint and spline convention. Retained under 1 mm does not establish visibility or reference identity. No legacy film picks used in fits.'],
    legacy=legacy(), views=views)
(ROOT/'reports/east_fit_10.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
