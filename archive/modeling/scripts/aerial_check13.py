"""Compare projected geometry in the saved 11 and 13, without composited pixels."""
from pathlib import Path
import hashlib, sys, json
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
# Hand readings from the whole EXT_SITE luma plate at 1920 x 804.
# Keep the two centres independent from the silhouette intersections.
ridge=np.array([(440,408),(470,394),(490,358),(520,323),(550,305),
    (580,290),(610,283),(640,279),(670,278),(700,280),(730,284),(760,291),
    (790,301),(820,318),(850,342),(875,364),(900,368),(925,375),(950,388),
    (980,417),(1020,418),(1060,419),(1100,422),(1140,426),(1180,432),
    (1220,440),(1260,453),(1300,472),(1340,492),(1380,519),(1410,543)])*2
reference=np.array([420,1562,832,2942,556])
rim=np.array([[1398,854],[1378,1045]])
names=['East roof | perimeter','Roof | continuous sweep','Lounge | intermediate visor']
sea=['EXT_NEAR','EXT_PULLBACK','F003','F032']


def mesh(obj):
    verts=np.empty(3*len(obj.data.vertices),np.float32)
    obj.data.vertices.foreach_get('co',verts)
    edges=np.empty(2*len(obj.data.edges),np.int32)
    obj.data.edges.foreach_get('vertices',edges)
    q=verts.reshape(-1,3)
    return (np.c_[q,np.ones(len(q))] @ np.array(obj.matrix_world).T,edges.reshape(-1,2))


def self_test(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    out=dict(open_or_nonmanifold=sum(not e.is_manifold for e in bm.edges),
             zero_area=sum(f.calc_area()<1e-9 for f in bm.faces),
             nonadjacent_intersections=sum(i<j and set(bm.faces[i].verts).isdisjoint(bm.faces[j].verts)
                                           for i,j in tree.overlap(tree)))
    bm.free()
    return out


def station(projected,edges,x):
    start,end=edges.T
    u,v=projected[:,0],projected[:,1]
    sel=(u[start]<=x)!=(u[end]<=x)
    a,b=start[sel],end[sel]
    y=v[a]+(v[b]-v[a])*(x-u[a])/(u[b]-u[a])
    return float(min(y,default=np.inf))


def round_px(value):
    return np.round(value,2).tolist()


def inspect(number):
    path=root/'build'/f'Malibu_{number}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=bpy.context.scene
    s.frame_set(1)
    if number=='11':
        from site13 import camera
        camera()
    dg=bpy.context.evaluated_depsgraph_get()
    objects=[s.objects[name] for name in names]
    points=[mesh(ob.evaluated_get(dg)) for ob in objects]
    wells=np.array([list(s.objects[k+' oculus | cylinder']['centre'])+[1] for k in ['Lounge','Atrium']])
    output=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                topology={o.name:self_test(o) for o in objects},
                rim_centres_m=wells[:,:3].tolist(),views={})
    for key in ['SITE_MATCH','SITE_13','SITE_PITCH_05']+sea:
        cam=s.objects[key]
        mat=np.array(cam.calc_matrix_camera(dg,x=3840,y=1608) @ cam.matrix_world.inverted())
        def project(q):
            c=q@mat.T
            return c[:,:2]/c[:,3:4]*[1920,-804]+[1920,804]
        row=dict(camera_matrix=mat.tolist())
        output['views'][key]=row
        if key in sea:continue
        (east,_),(shell,es),(visor,ev)=[(project(q),e) for q,e in points]
        marks=project(wells)
        bounds=np.array([min(east[:,0]),max(east[:,1]),min(shell[:,0]),max(shell[:,0]),min(shell[:,1])])
        line=np.array([min(station(shell,es,x),station(visor,ev,x)) for x,y in ridge])
        assert np.isfinite(line).all()
        dy=line-ridge[:,1]
        row.update(rims=round_px(marks),rim_delta=round_px(marks-rim),rim_dy=round_px(marks[1,1]-marks[0,1]),
                   extrema=round_px(bounds),extrema_delta=round_px(bounds-reference),
                   extrema_mae=round_px(np.mean(abs(bounds-reference))),
                   crown=round_px(shell[shell[:,1].argmin()]),
                   upper_outline_y=round_px(line),upper_outline_delta=round_px(dy),
                   upper_outline_mae=round_px(np.mean(abs(dy))),
                   upper_outline_max=round_px(np.max(abs(dy))))
        print(number,key,{k:row[k] for k in ['rim_dy','rim_delta','extrema_delta','extrema_mae','crown','upper_outline_mae','upper_outline_max']})
    return output


if __name__=='__main__':
    assert bpy.app.background
    old,new=inspect('11'),inspect('13')
    for k,row in old['views'].items():
        assert np.allclose(row['camera_matrix'],new['views'][k]['camera_matrix'],rtol=0,atol=1.e-5)
    assert old['rim_centres_m']==new['rim_centres_m']
    print('topology',new['topology'])
    report=dict(reference='references/luma/EXT_SITE.jpg',unit='3840 x 1608, top left, model minus reference',
        method='Screen intersections with evaluated sweep and visor edges, excluding fixtures, terrain and pool. Manual silhouette estimates, partly used for fitting. Not a film-wide accuracy score. SITE_13 is temporarily reconstructed on 11. All projection matrices and both well positions cross-checked between files.',
        extrema_order=['east.left','east.bottom','sweep.left','sweep.right','sweep.top'],
        extrema=reference.tolist(),rim_xy=rim.tolist(),upper_outline=ridge.tolist(),versions={'11':old,'13':new})
    (root/'reports'/'aerial_13.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    assert not any(n for mesh in new['topology'].values() for n in mesh.values())
