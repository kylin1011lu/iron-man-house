"""Measure the unchanged full gates on the two saved projects."""
import bpy,bmesh,sys,json,subprocess
from pathlib import Path
from hashlib import sha256
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
from survey19 import trees,skyline,ref,read_edges

def read_trim(file):
    # Only these columns in this crop have been visually checked against the
    # white trim. Keep the search above the head and the picture frame.
    buf=subprocess.check_output(['magick',str(file),'-colorspace','Gray','-depth','8','gray:-'])
    assert len(buf)==3840*1608
    def at(x,y):
        return sum(buf[3840*y+x-7:3840*y+x+8])
    return [(x,max(range(465,668),key=lambda y:at(x,y-6)-at(x,y+5))) for x in range(2360,3530,120)]

def project(s,t,ob,edge):
    c=s.objects['F004']
    tr,br,bl,tl=c.data.view_frame(scene=s)
    q=c.matrix_world.to_quaternion()
    trim=t(s.objects[ob])[0]
    step=q@((bl-tl)/1608)
    pts=[]
    for x,ref_y in edge:
        first=q@(tl+(tr-tl)*(x/3840))
        y=next((y for y in range(890,200,-1) if trim.ray_cast(c.location,(first+step*y).normalized())[0] is not None),None)
        pts.append(dict(x=x,reference=ref_y,projected=y))
    assert all(r["projected"] is not None for r in pts)
    err=[abs(r['reference']-r['projected']) for r in pts if r['projected'] is not None]
    return dict(cuts=pts,mae_px=round(sum(err)/len(err),2),max_px=max(err))

def steps(s,t,key):
    # Count individual treads whose projected surfaces reach the gate, across
    # the transparent screen. No lighting/occlusion or film score implied.
    c=s.objects[key]
    tr,br,bl,tl=c.data.view_frame(scene=s)
    q=c.matrix_world.to_quaternion()
    high=[o for o in s.objects if o.name.startswith('Flight.HIGH.')]
    rays=[(q@(tl+(tr-tl)*((x+.5)/480)+(bl-tl)*((y+.5)/201))).normalized()
          for x in range(170) for y in range(201)]
    return [o.name for o in sorted(high,key=lambda o:o.name)
            if any(t(o)[0].ray_cast(c.location,d)[0] is not None for d in rays)]

def joinery(s,t):
    def bounds(o):
        return [(min(c),max(c)) for c in zip(*[o.matrix_world@Vector(v) for v in o.bound_box])]
    def overlap(a,b):
        return all(max(x,v)<=min(y,w) for (x,y),(v,w) in zip(a,b))
    obs={o:bounds(o) for o in s.objects if o.type in ('MESH','CURVE') and not o.hide_render}
    count=0
    hits=[]
    for o,a in obs.items():
        if not o.name.startswith('Sweep |'):continue
        for e,b in obs.items():
            if e.name.startswith('Sweep |') or not overlap(a,b):continue
            count+=1
            if t(e)[0].overlap(t(o)[0]):hits.append([o.name,e.name])
    p=s.objects['LOUNGE_20'].matrix_world.translation
    near=[o.name for o,b in obs.items() if overlap([(x-.35,x+.35)for x in p],b)
          and t(o)[0].find_nearest(p,.35)[0] is not None]
    return dict(tests=count,intersections=hits,camera_surfaces_within_35cm=near)

def stone(s,t):
    land=t(s.objects['Headland | erosion study'])[0]
    o=s.objects['Dume VII | jointed sandstone']
    b=bmesh.new()
    b.from_mesh(o.data)
    b.faces.ensure_lookup_table()
    report=dict(open_edges=sum(not e.is_manifold for e in b.edges),faces=len(b.faces),blocks=[])
    pts=[o.matrix_world@v.co for v in b.verts]
    # Each closed block finishes with two cap polygons.
    caps=[f.index+1 for f in b.faces if len(f.verts)>10]
    assert len(caps)==32 and caps[-1]==len(b.faces)
    start=0
    for end in caps[1::2]:
        faces=list(b.faces)[start:end]
        sub=BVHTree.FromPolygons(pts,[[v.index for v in f.verts]for f in faces])
        crossings=sum(i<j and set(faces[i].verts).isdisjoint(faces[j].verts) for i,j in sub.overlap(sub))
        report['blocks'].append(dict(ground_contacts=len(land.overlap(sub)),self_crossings=crossings))
        start=end
    b.free()
    return report

def main():
    front=root/'references/frames/F004.jpg'
    edge=read_trim(front)
    hills=read_edges()
    result=dict(references={str(f.relative_to(root)):sha256(f.read_bytes()).hexdigest() for f in (front,ref)},
        trim_method='F004 3840x1608. Largest luminance drop across 11 rows averaged over 15 columns, y 465..667. Model lower silhouette of white fascia only, excluding other objects. Local projection, not a similarity score.',
        step_method='Intersect each high tread separately with rays through the left 170 columns of a 480 x 201 gate. Ignores occlusion and transmission. Not a count of visible steps.',
        checks='Evaluated Sweep surfaces against other rendered meshes and curves. Camera proximity to surfaces. Closed rock shells, non-adjacent self crossings per block and contacts with headland. Inter-block overlap is intentional.')
    for v,trim in [('19','Salon17.Gallery.White fascia'),('20','Sweep | gallery fascia')]:
        src=root/f'build/Malibu_{v}.blend'
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
        s=bpy.context.scene
        s.frame_set(1)
        t=trees()
        a=result[v]=dict(sha256=sha256(src.read_bytes()).hexdigest(),skyline=skyline(s,t,hills),
                          fascia=project(s,t,trim,edge),treads={k:steps(s,t,k) for k in (['REVERSE_17','SALON_19']+(['LOUNGE_20'] if v=='20' else []))})
        print(v,a['fascia'],{k:len(x) for k,x in a['treads'].items()},flush=True)
    j=a['joinery']=joinery(s,t)
    r=a['rocks']=stone(s,t)
    result['passed']=bool(j['tests'] and not j['intersections'] and not j['camera_surfaces_within_35cm']
        and not r['open_edges'] and all(x['ground_contacts'] and not x['self_crossings'] for x in r['blocks'])
        and result['19']['skyline']==result['20']['skyline'])
    (root/'reports/survey_20.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Passed',result['passed'],j,r['open_edges'],flush=True)
    assert result['passed']
if __name__=='__main__':main()
