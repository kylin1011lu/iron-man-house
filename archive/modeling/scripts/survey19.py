"""Read back 18 and 19. Check the skyline and riser visibility in unchanged cameras."""
from pathlib import Path
from hashlib import sha256
import json,bpy,subprocess
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
ref=root/'references/frames/EXT_PULLBACK.jpg'
fit=[.21,.34,.414,.517,.64,.73,.786,.898]
other=[960,1146,1440,1665,1806,2100,2220,2346,2640,2895,3195,3606]
terrain=['Distant hills | silhouette','Dume V | outer ridge','Dume V | coastal ranges']

def read_edges():
    # Use the same 215 threshold in all 7-pixel strips across this pale sky.
    # Only the top 430 lines of EXT_PULLBACK have been visually checked.
    pixels=subprocess.check_output(['magick',str(ref),'-crop','3840x430+0+0','+repage',
                                      '-depth','8','-colorspace','Gray','gray:-'])
    assert len(pixels)==3840*430
    def sample(x):
        return next(y for y in range(430) if sum(pixels[y*3840+x-3:y*3840+x+4])<7*215)
    return {key:[(x,sample(x))for x in columns] for key,columns in
            [('fitted',[round(x*3840)for x in fit]),('independent',other)]}

def trees():
    dg=bpy.context.evaluated_depsgraph_get()
    cache={}
    def tree(o):
        if o not in cache:
            ev=o.evaluated_get(dg)
            me=ev.to_mesh()
            pts=[ev.matrix_world@v.co for v in me.vertices]
            cache[o]=(BVHTree.FromPolygons(pts,[v.vertices[:] for v in me.polygons]),min(v.z for v in pts),max(v.z for v in pts))
            ev.to_mesh_clear()
        return cache[o]
    return tree

def skyline(s,tree,edges):
    hills=[tree(s.objects[name])[0] for name in terrain]
    c=s.objects['EXT_PULLBACK']
    tr,br,bl,tl=c.data.view_frame(scene=s)
    q=c.matrix_world.to_quaternion()
    def top(x):
        origin=q@(tl+(tr-tl)*(x/3840))
        dy=q@((bl-tl)/1608)
        for i in range(430):
            ray=(origin+dy*i).normalized()
            if any(b.ray_cast(c.location,ray,9000)[0] is not None for b in hills):return i
        raise ValueError(x)
    res={}
    for k,pts in edges.items():
        rows=[dict(x=x,reference=y,projected=top(x))for x,y in pts]
        delta=[abs(r['reference']-r['projected'])for r in rows]
        res[k]=dict(cuts=rows,mae_px=round(sum(delta)/len(delta),3),max_px=max(delta))
    return res

def risers(s,c):
    dg=bpy.context.evaluated_depsgraph_get()
    tr,br,bl,tl=c.data.view_frame(scene=s)
    q=c.matrix_world.to_quaternion()
    xs=[]
    for i in range(150):
        x=.4+(i+.5)*.004
        for j in range(48):
            y=.52+(j+.5)*.009
            d=q@(tl+(tr-tl)*x+(bl-tl)*y).normalized()
            eye=c.location.copy()
            for repeat in range(30):
                hit,pt,n,_,ob,_=s.ray_cast(dg,eye,d,distance=28)
                if not hit:break
                if ob.hide_render:
                    eye=pt+d*.003
                    continue
                if ob.name.startswith(('Music platform ','Rostra | step ')) and abs(n.z)<.34:
                    xs.append(x)
                break
            else:raise RuntimeError('Hidden object loop')
    return dict(visible_riser_samples=len(xs),column_count=len(set(xs)),left_x=round(min(xs),4),
                right_x=round(max(xs),4),extent=round(max(xs)-min(xs)+.004,4))

def joinery(s,tree):
    deck=tree(s.objects['Rostra | oak deck'])
    contacts=[]
    for o in s.objects:
        if not o.name.startswith(('Piano.Caster.Wheel','Piano.Bench.Leg')):continue
        b,z,_=tree(o)
        contacts.append(dict(name=o.name,offset_mm=round(1000*(z-deck[2]),5),
                             contact_pairs=len(deck[0].overlap(b))))
    groups=[('Rostra | step ','Rostra | oak deck'),('Return | east sweep',),('Keys | soundboard','Keys | hem')]
    versus=[('Salon16.Hearth.','Lounge.Rug.Hide','Flight.','Landing |'),('Salon16.Bar.','Flight.','Landing |'),
            ('Salon16.Bar.','Alcove pier','Loggia | music')]
    bad=[]
    tests=0
    for src,target in zip(groups,versus):
        for o in [ob for ob in s.objects if ob.name.startswith(src) and not ob.hide_render]:
            for p in [ob for ob in s.objects if ob.name.startswith(target) and not ob.hide_render and ob.type in ('MESH','CURVE')]:
                tests+=1
                if tree(o)[0].overlap(tree(p)[0]):bad.append((o.name,p.name))
    c=s.objects['SALON_19']
    cam=[]
    for ob in s.objects:
        if ob.hide_render or ob.type not in ('MESH','CURVE'):continue
        box=list(zip(*[ob.matrix_world@Vector(v) for v in ob.bound_box]))
        if any(a<min(b)-.35 or a>max(b)+.35 for a,b in zip(c.location,box)):continue
        nearest=tree(ob)[0].find_nearest(c.location,.35)
        if nearest[0] is not None:cam.append((ob.name,nearest[3]))
    return dict(deck_z=deck[2],contacts=contacts,tests=tests,surface_overlaps=bad,camera_surfaces_within_35cm=cam)

def main():
    assert bpy.app.background
    edges=read_edges()
    result=dict(reference=str(ref.relative_to(root)),reference_sha256=sha256(ref.read_bytes()).hexdigest(),
                skyline_method='EXT_PULLBACK at 3840 x 1608. First row with mean gray < 215 over 7 pixels, vs first projected mountain surface. 8 columns used for fitting, 12 additional columns chosen after fitting. Discrete silhouette test only.',
                step_method='First visible steep riser normals on a 150 x 48 grid over [0.4,1] x [0.52,0.952], top left origin. Extent is a screen fraction including intervening occlusion. Compares two model revisions, not a film measurement.',
                contacts_method='Evaluated world-space triangles. Check deck contact for 6 casters and 4 legs, new steps against hearth, rugs, stair and landing, stone return vs cabinet, stair and landing, ceiling tray vs cabinet, pier and eyebrow. Excludes embedded lights and masonry joints.')
    for v in ('18','19'):
        src=root/f'build/Malibu_{v}.blend'
        bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
        s=bpy.context.scene
        s.frame_set(1)
        t=trees()
        entry=result[v]=dict(sha256=sha256(src.read_bytes()).hexdigest(),skyline=skyline(s,t,edges))
        if v=='19':entry['joinery']=joinery(s,t)
        entry['steps']={k:risers(s,s.objects[k]) for k in ('REVERSE_17','SOUTH_18')}
        print(v,{k:a['mae_px']for k,a in entry['skyline'].items()},entry['steps'],flush=True)
    g=result['19']['joinery']
    result['passed']=(len(g['contacts'])==10 and all(v['contact_pairs'] and abs(v['offset_mm'])<.05 for v in g['contacts'])
        and not g['surface_overlaps'] and not g['camera_surfaces_within_35cm'] and g['tests']>0)
    (root/'reports/survey_19.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('Passed',result['passed'],g['tests'],g['surface_overlaps'][:6],g['camera_surfaces_within_35cm'])
    assert result['passed']
if __name__=='__main__':main()
