"""Reopen both versions, compare the upper rail and measure the east rim in plan."""
from pathlib import Path
import json,sys
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
from aerial_check13 import inspect,ridge,round_px,mesh


def geometry(version):
    out=inspect(version)
    scene=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    roof=scene.objects['East roof | perimeter']
    xyz=mesh(roof.evaluated_get(dg))[0][:,:3]
    xy=xyz[np.isclose(xyz[:,2],8.348,atol=.00001),:2]
    # Recover centre and radius from the actual outside arris without
    # using the generator parameters or the camera image.
    x,y,w=np.linalg.lstsq(np.c_[2*xy,np.ones(len(xy))],(xy*xy).sum(1),rcond=None)[0]
    radius=np.sqrt(w+x*x+y*y)
    deviations=np.abs(np.linalg.norm(xy-[x,y],axis=1)-radius)
    out['circle']=dict(points=len(xy),centre_m=[round(x,5),round(y,5)],radius_m=round(radius,5),
        worst_radial_fit_mm=round(float(max(deviations))*1000,4))
    proj=out['views']['SITE_13']
    mat=np.array(proj['camera_matrix'])
    line=scene.objects['Roof | shaded edge']
    pts=np.array([list(line.matrix_world@v.co.xyz)+[1.] for v in line.data.splines[0].points])
    pts[:,2]+=.40
    p=pts@mat.T
    uv=p[:,:2]/p[:,3:]*[1920,-804]+[1920,804]
    arc=uv[180:326][::-1]
    assert np.all(np.diff(arc[:,0])>0)
    # Fixed stations over the exposed west rail, from the wells to the wingtip.
    xs=np.arange(1500,2861,10)
    ys=np.interp(xs,arc[:,0],arc[:,1])
    peaks=[i for i in range(1,len(ys)-1) if ys[i-1]>ys[i]<=ys[i+1]]
    dips=[i for i in range(1,len(ys)-1) if ys[i-1]<ys[i]>=ys[i+1]]
    markers=ridge[ridge[:,0]>=1960]
    errors=np.interp(markers[:,0],arc[:,0],arc[:,1])-markers[:,1]
    out['west']=dict(crown_x=xs[peaks].tolist(),dip_x=xs[dips].tolist(),
        film_xy=markers.tolist(),difference_y_px=round_px(errors),mae_y_px=round_px(np.mean(abs(errors))))
    tree=BVHTree.FromObject(roof,dg)
    out['intersections_with_east_roof']={name:len(tree.overlap(BVHTree.FromObject(scene.objects[name],dg)))
        for name in ['Palm | bole.003','Palm | bole.004','Dume • palm crowns','Roof | continuous sweep',
                     'Atrium oculus | cylinder','Approach | lower crescent']}
    return out


assert bpy.app.background
a,b=geometry('13'),geometry('14')
report=dict(units='3840 x 1608, top left origin. Metres in plan.',
    method='Fitted circle at z=8.348 m. West upper arris follows the matching shadow joint plus 0.40 m. Projected extrema sampled every 10 px from 1500 to 2860. Film picks are manual and informed the fit.',
    versions={'13':a,'14':b})
for k,row in a['views'].items():
    assert np.allclose(row['camera_matrix'],b['views'][k]['camera_matrix'],rtol=0,atol=1e-5)
assert a['rim_centres_m']==b['rim_centres_m']
for d in (a,b):
    print(d['circle'], d['west'],d['intersections_with_east_roof'])
(root/'reports'/'outline_14.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
assert not any(n for detail in b['topology'].values() for n in detail.values())
assert b['circle']['worst_radial_fit_mm']<.01
assert not any(b['intersections_with_east_roof'].values())
assert len(b['west']['crown_x'])==1 and not b['west']['dip_x']
