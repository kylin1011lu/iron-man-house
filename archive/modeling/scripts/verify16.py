"""Read-only 14-to-16 and successive 16-to-20 preservation and curtain-wall checks.
blender -b --python-exit-code 1 -P scripts/verify16.py [-- 17|18|19|20]
"""
from pathlib import Path
from collections import Counter
from array import array
from hashlib import sha256
import sys, json
import bpy
from mathutils import Matrix
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from aerial_check13 import self_test

ROOF=['East roof | perimeter','Roof | continuous sweep','Approach | lower crescent',
      'Lounge | intermediate visor','Lounge oculus | cylinder','Atrium oculus | cylinder']
SOFFITS=['Roof | continuous sweep','Link soffit','East link soffit',
         'Bay | Stepped west transom','Bay | Stepped east transom']


def geometry(obj,dg):
    o=obj.evaluated_get(dg)
    h=sha256(repr([tuple(row) for row in o.matrix_world]).encode())
    for key,field,t,n in [('vertices','co','f',3),('loops','vertex_index','i',1),
                          ('polygons','loop_start','i',1)]:
        seq=getattr(o.data,key)
        buf=array(t,[0])*(len(seq)*n)
        seq.foreach_get(field,buf)
        h.update(buf)
    return h.hexdigest()


def animation(obj):
    ad=obj.animation_data
    if not ad or not ad.action:return None
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    h=sha256()
    for fc in sorted(bag.fcurves,key=lambda f:(f.data_path,f.array_index)):
        h.update(repr((fc.data_path,fc.array_index)).encode())
        for k in fc.keyframe_points:
            h.update(repr((tuple(k.co),k.interpolation,tuple(k.handle_left),tuple(k.handle_right))).encode())
    return h.hexdigest()


def snapshot(version):
    path=root/f'build/Malibu_{version}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=bpy.context.scene
    s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    cameras={}
    for o in s.objects:
        if o.type!='CAMERA':continue
        d=o.data
        cameras[o.name]=([list(row) for row in o.matrix_world],d.type,d.lens,d.ortho_scale,
                         d.shift_x,d.shift_y,d.sensor_fit,d.sensor_width,d.sensor_height,d.clip_start,
                         animation(o),animation(d))
    treads={o.name:geometry(o,dg) for o in s.objects if
            o.name.startswith('Flight.') or o.name=='Landing | level turn'}
    return dict(sha256=sha256(path.read_bytes()).hexdigest(),cameras=cameras,
                clip={n:s.objects[n].data.clip_end for n in cameras},stairs=treads,
                roof={name:geometry(s.objects[name],dg) for name in ROOF})


def bounds(values):
    return [round(min(values),4),round(max(values),4)] if values else None


def check_wall(s):
    dg=bpy.context.evaluated_depsgraph_get()
    panes=sorted([o.evaluated_get(dg) for o in s.objects if o.name.startswith('Bay | Laminated ')],
                 key=lambda o:o.name)
    head=s.objects['Bay | Continuous head'].evaluated_get(dg)
    covers=[s.objects[n].evaluated_get(dg) for n in SOFFITS]
    # The assembly is built in world coordinates. All rays below use that same frame.
    assert all(o.matrix_world==Matrix.Identity(4) for o in [head]+covers+panes)
    assert len(panes)==len(set(o.data.as_pointer() for o in panes))==19
    assert 'Panorama.Panes' not in s.objects
    hits=Counter()
    sections=[]
    distances=[]
    cover=[]
    glass_lap=[]
    roof_lap=[]
    failures=[]
    def delta(ob,p,sign=1):
        ok,q,_,_=ob.ray_cast((p.x,p.y,p.z-.20*sign),(0,0,sign),distance=.55)
        return (q.z-p.z)*1000 if ok else None
    for pane in panes:
        v=[a.co.copy() for a in pane.data.vertices]
        assert len(v)%4==0
        t=[(a-b).length*1000 for a,b in zip(v[::2],v[1::2])]
        distances.extend(t)
        # Each section is low outside, low inside, high inside, high outside.
        # Include midpoints on both top edges, independently of the channel sampling.
        rows=list(zip(v[2::4],v[3::4]))
        sections.append(dict(name=pane.name,sections=len(rows),thickness_mm=bounds(t),
                             **self_test(pane)))
        for i in range(2*len(rows)-1):
            a,b=rows[i//2],rows[(i+1)//2]
            for side,(u,w) in enumerate(zip(a,b)):
                pt=(u+w)*.5
                lo=delta(head,pt)
                hi=delta(head,pt,-1)
                rays=[(delta(k,pt),k.name) for k in covers]
                z,ob=min(((d,n) for d,n in rays if d is not None),default=(None,'uncovered'))
                hits[ob]+=1
                if z is not None:cover.append(z)
                if lo is not None:glass_lap.append(-lo)
                if z is not None and hi is not None:roof_lap.append(hi-z)
                if None in (lo,hi,z) or not lo<=0<z<=hi:
                    failures.append(dict(pane=pane.name,section=i/2,side=side,
                                         channel_bottom_mm=lo,channel_top_mm=hi,soffit_mm=z))
    return dict(method='Paired evaluated vertices at both sill and head. Vertical rays from both glass head edges and each segment midpoint. The head channel must meet both glass and first overhead layer. Discrete coverage only.',
                panes=sections,thickness_samples=len(distances),thickness_mm=bounds(distances),
                head_samples=sum(hits.values()),first_cover=hits,glass_to_soffit_mm=bounds(cover),
                glass_in_channel_mm=bounds(glass_lap),channel_in_soffit_mm=bounds(roof_lap),
                misses=len(failures),examples=failures[:12])


def main():
    assert bpy.app.background
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert args in ([],['17'],['18'],['19'],['20']), 'Expected no arguments, -- 17, -- 18, -- 19 or -- 20'
    current=args[0] if args else '16'
    lineage=('14','16','17','18','19','20')
    *ancestors,previous=lineage[:lineage.index(current)]
    a,b=snapshot(previous),snapshot(current)
    s=bpy.context.scene
    assert a['sha256']==s[f'Source {previous}']
    for v in ancestors:
        assert s[f'Source {v}']==sha256((root/f'build/Malibu_{v}.blend').read_bytes()).hexdigest()
    cams=sorted(a['cameras'])
    assert all(a['cameras'][c]==b['cameras'][c] and a['clip'][c]<=b['clip'][c] for c in cams)
    assert a['roof']==b['roof'] and a['stairs']==b['stairs'] and len(a['stairs'])==54
    wall=check_wall(s)
    invalid=[row['name'] for row in wall['panes'] if any(row[k] for k in
             ('open_or_nonmanifold','zero_area','nonadjacent_intersections'))]
    good=all(abs(t-16.)<.005 for t in wall['thickness_mm']) and not wall['misses'] and not invalid
    report=dict(source_sha256=a['sha256'],sha256=b['sha256'],
                unchanged='Evaluated mesh positions, topology and transforms at frame 1. Camera transforms, lenses, shifts, sensor, near clip and original animation keyframes. Materials and lights excluded.',
                roof_sha256=b['roof'],treads_and_turn=len(b['stairs']),original_cameras=cams,
                added_cameras=sorted(b['cameras'].keys()-a['cameras'].keys()),
                far_clip_m={v:sorted(set(q['clip'][c] for c in cams)) for v,q in [(previous,a),(current,b)]},
                glazing=wall,passed=good)
    for v in ancestors:report[f'source_{v}_sha256']=s[f'Source {v}']
    (root/f'reports/verify_{current}.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('Preserved:',len(cams),'cameras,',len(b['roof']),'roof solids,',len(b['stairs']),'stairs and landing.')
    print({k:v for k,v in wall.items() if k not in ('method','panes','examples')})
    assert good,(invalid,wall['thickness_mm'],wall['examples'])


if __name__=='__main__':main()
