"""Read-only collision samples for Malibu_01.blend.

blender -b build/Malibu_01.blend --python-exit-code 1 -P scripts/check_routes.py
Uses the actual baked camera location channels, not routes.py control points.
"""
import bpy
import json
from collections import Counter
from math import ceil, degrees
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

SCENE = bpy.context.scene
Z = Vector((0,0,1))
FPS = SCENE.render.fps/SCENE.render.fps_base


def geometry():
    verts, faces, names = [], [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for inst in dg.object_instances:
        ob = inst.object
        if ob.type not in ('MESH','CURVE','SURFACE','FONT'):
            continue
        mw = inst.matrix_world.copy()
        # Keep all evaluated physical geometry, including handrails, steps and glass.
        me = ob.to_mesh()
        if me:
            offset = len(verts)
            verts.extend(mw @ v.co for v in me.vertices)
            me.calc_loop_triangles()
            faces.extend(tuple(offset+i for i in t.vertices) for t in me.loop_triangles)
            names.extend([ob.name]*len(me.loop_triangles))
        ob.to_mesh_clear()
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),names


def vec(p):
    return [round(v,4) for v in p]


def check(name,tree,names):
    ob = SCENE.objects[name]
    assert not ob.constraints and ob.parent is None
    ad = ob.animation_data
    curves = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    xyz = sorted([fc for fc in curves if fc.data_path=='location'],key=lambda fc:fc.array_index)
    angles = sorted([fc for fc in curves if fc.data_path=='rotation_euler'],key=lambda fc:fc.array_index)
    end = int(ob['end_frame'])
    assert end <= SCENE.frame_end and len(xyz) == len(angles) == 3
    drive = name=='DRIVE_IN'
    eye = ob['eye_height_m']
    half_width = 1. if drive else .3
    height = 1.55 if drive else 1.88
    # Sample every baked frame and subframes so that centre spacing stays < 7.5 cm.
    subdiv = ceil(ob['speed_m_s']/FPS/.072)
    times = [1+i/subdiv for i in range((end-1)*subdiv+1)]
    pts = [Vector(tuple(fc.evaluate(t) for fc in xyz)) for t in times]
    dist = [(a-b).length for a,b in zip(pts,pts[1:])]
    rot = [Euler(tuple(fc.evaluate(t) for fc in angles)).to_quaternion() for t in times]
    turns = [degrees(a.rotation_difference(b).angle)*FPS*subdiv for a,b in zip(rot,rot[1:])]
    metrics = dict()
    problems = Counter()
    examples = {}
    ray_count = 0
    supports = set()

    def cast(base,direction,maxlen=6.):
        nonlocal ray_count
        ray_count += 1
        p,n,j,d = tree.ray_cast(base,direction,maxlen)
        return (d,names[j]) if p is not None else (maxlen,None)

    def track(tag,val,obstacle,maximum=False):
        if tag not in metrics or (val>metrics[tag]['m'] if maximum else val<metrics[tag]['m']):
            metrics[tag] = dict(m=val,frame=round(t,3),object=obstacle)

    def issue(kind,obj):
        msg=kind+' / '+str(obj)
        problems[msg]+=1
        if msg not in examples:
            examples[msg] = dict(frame=round(t,3),position=vec(foot))

    for i,(pos,t) in enumerate(zip(pts,times)):
        foot = pos-Z*eye
        fwd = pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]
        slope = fwd.z/fwd.xy.length
        fwd.z = 0
        fwd.normalize()
        right=fwd.cross(Z)

        # Independent foot / road contact rays, not the smoothed camera height.
        # Include both tire tracks at the front and rear axles.
        contacts = [(0.,0.)]+([(x,y) for x in (-.83,.83) for y in (-1.35,1.35)]
                              if drive else [(-.13,0),(.13,0)])
        for x,y in contacts:
            contact=foot+right*x+fwd*y+Z*(slope*y)
            d,hit=cast(contact+Z*.31,-Z,.64)
            err=abs(d-.31)
            if hit is not None:
                supports.add(hit)
            track('largest_support_error',err,hit,True)
            if hit is None or err > (.13 if drive else .228):
                issue('support',hit)

        # The automotive proxy is 4.70 x 2.00 x 1.55 m. At grade changes the
        # tangent plane represents its longitudinal pitch; test underbody clearance.
        lengths = (-2.35,-1.8,-1.2,-.6,0.,.6,1.2,1.8,2.35) if drive else (0.,)
        heights = (.18,.44,.80,1.17,1.51) if drive else (.255,.53,.9,1.25,1.60,1.855)
        for y in lengths:
            base=foot+fwd*y+Z*(slope*y)
            for h in heights:
                for sign,side in ((-1,'left'),(1,'right')):
                    d,hit=cast(base+Z*h,right*sign)
                    track('min_'+side,d,hit)
                    if d < half_width:
                        issue('side_'+side,hit)
            for x in (-half_width,-half_width/2,0.,half_width/2,half_width):
                offset=.154 if drive else .242
                d,hit=cast(base+right*x+Z*offset,Z)
                track('min_top_clearance',d+offset,hit)
                if d+offset < height:
                    issue('body',hit)
                if drive:
                    d,hit=cast(base+right*x+Z*.28,-Z,.69)
                    track('min_underbody_clearance',d-.28+offset,hit)
                    if d-.28+offset<0:
                        issue('underbody',hit)
    if max(dist)>.075 or min(dist)*FPS*subdiv < .97*ob['speed_m_s'] or max(dist)*FPS*subdiv > 1.03*ob['speed_m_s']:
        problems['motion continuity']+=1
    if max(turns)>90:
        problems['angular velocity exceeds 90 deg/s']+=1
    for item in metrics.values():
        item['m']=round(item['m'],4)
    return dict(camera=name,frames=[1,end],duration_s=round((end-1)/FPS,3),
                distance_m=round(sum(dist),3),speed_range_m_s=[round(k*FPS*subdiv,3) for k in (min(dist),max(dist))],
                start_eye=vec(pts[0]),end_eye=vec(pts[-1]),eye_m=eye,width_m=2*half_width,height_m=height,
                sample_count=len(pts),ray_count=ray_count,max_spacing_m=round(max(dist),4),
                peak_rotation_deg_s=round(max(turns),2),supporting_surfaces=sorted(supports),
                **metrics,issues=dict(problems),first_examples=examples,passed=not problems)


def main():
    tree, names=geometry()
    result = dict(file=Path(bpy.data.filepath).name, fps=round(FPS,6),
                  evaluated_triangles=len(names),
                  method='Static evaluated surfaces, both sides. Min left/right are centreline distances, capped at 6 m. Top clearance measured from nominal foot/road plane. Stair footfall tolerance 0.228 m; wheel support tolerance 0.13 m. Side and vertical rays use a 0.6 x 1.88 m pedestrian and 4.70 x 2 x 1.55 m car proxy, wheelbase 2.70 m. Discrete sampling, not a swept volume proof or a driving simulation.',
                  routes=[check(n,tree,names) for n in ('WALK_GARAGE','WALK_SUITE','DRIVE_IN')])
    result['passed']=all(item['passed'] for item in result['routes'])
    revision=Path(result['file']).stem.removeprefix('Malibu_')
    assert result['file']==f'Malibu_{revision}.blend' and revision in {f'{i:02d}' for i in range(1,15)} | {"16","17","18","19","20","21","22"}
    output=Path(__file__).resolve().parents[1]/'reports'/('routes.json' if revision=='01' else f'routes_{revision}.json')
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=1))
    if not result['passed']:
        raise RuntimeError('Route intersections detected, see '+str(output))


if __name__=='__main__':
    main()
