"""Round east roof and a fair outer rail on the west return. Start at 13."""
from pathlib import Path
import sys
import bpy
import numpy as np
from math import tau, sin, cos
from mathutils import Vector,Matrix

root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))
from site13 import smooth
s=bpy.context.scene
CX,CY,R=22.45,22.65,14.75
N=256


def vertices(o):
    return o.data.vertices if o.type=='MESH' else [v for sp in o.data.splines for v in sp.points]


def circle():
    # A revolved section. Retain the eight levels and the original finish.
    o=s.objects['East roof | perimeter']
    def ring(radius,z):
        return [(CX+radius*cos(i*tau/N),CY+radius*sin(i*tau/N),z) for i in range(N)]
    levels=[(.935,8.003),(.987,8.094),(.998,8.17),(1.,8.214),
            (1.,8.348),(.998,8.401),(.991,8.437),(.935,8.5)]
    pts=[p for scale,z in levels for p in ring(R*scale,z)]
    faces=[]
    for j in range(len(levels)-1):
        for i in range(N):
            a,b=i+j*N,(i+1)%N+j*N
            faces.append((a,b,b+N,a+N))
    faces.extend([tuple(range(N-1,-1,-1)),tuple(range(len(pts)-N,len(pts)))])
    data=bpy.data.meshes.new('East | revolved mineral eave')
    data.from_pydata(pts,[],faces)
    data.update()
    for f in data.polygons:f.use_smooth=f.index<len(faces)-2
    finish=o.active_material.copy()
    finish.name='East | pearl mineral finish'
    for node in finish.node_tree.nodes:
        if node.type=='VALTORGB':
            for stop in node.color_ramp.elements:
                stop.color=(*[c*.74 for c in stop.color[:3]],1)
    data.materials.append(finish)
    o.data=data
    o['centre_xy']=[CX,CY]
    o['radius_m']=R
    seam=s.objects['East | recessed eave joint'].data
    seam.splines.clear()
    sp=seam.splines.new('POLY')
    sp.points.add(N-1)
    sp.use_cyclic_u=True
    for v,pt in zip(sp.points,ring(R*.982,8.04)):v.co=(*pt,1.)
    for name in ('Approach | lower crescent','Approach | fine drip','Approach | recessed joint'):
        ob=s.objects[name]
        for v in vertices(ob):
            x,y=v.co[:2]
            v.co.x+=2.23*smooth((x-6.5)/3.9)*smooth((y-27.7)/4.1)
        if ob.type=='MESH':ob.data.update()


def fit_returns():
    # Bring the short end of the gallery under the new circular coping.
    # Leave the lower joint and the part that meets the oculus untouched.
    for ob in s.objects:
        if not ob.name.startswith('Upper return.'):continue
        for v in vertices(ob):
            x,y,z=v.co[:3]
            if x>7 and y<22:
                v.co.x+=.85*smooth((x-7.0)/1.21)*smooth((22.-y)/3.8)
        if ob.type=='MESH':ob.data.update()
    # Keep the planted bases. Lean the two trees seaward so none of their
    # fronds have to be cut off where the old roof used to recede.
    for name in ('Palm | bole.003','Palm | bole.004'):
        line=vertices(s.objects[name])
        for i,v in enumerate(line):
            v.co.y-=3.15*smooth(i/(len(line)-1))
    for name in ('Palm | leaves.003','Palm | leaves.004','Dume • palm crowns'):
        ob=s.objects[name]
        for v in vertices(ob):
            if name!='Dume • palm crowns' or v.co.x>16:
                v.co.y-=3.15
        ob.data.update()


    # Set the side glazing back from the curving outer lip. Keep the
    # garden landing and the stair opening unchanged.
    for ob in s.objects:
        if not ob.name.startswith(('Upper ribbon.','Upper return.','Bedroom return')):continue
        for v in vertices(ob):
            x,y,z=ob.matrix_world@Vector(v.co[:3])
            if x<-31.0 and y<27:
                dy=2.15*smooth((-x-31)/6.8)*smooth((27-y)/6.8)
                v.co.xyz+=ob.matrix_world.to_3x3().inverted()@Vector((0,dy,0))
        if ob.type=='MESH':ob.data.update()

    # Bring the row of short roof lights into the open beyond the new eave.
    surface=s.objects['Roof | continuous sweep']
    for j,(x,y) in enumerate([(12.2,6.7),(11.58,8.02),(10.3,9.57)]):
        lamp=s.objects['Lounge clerestory.%03d'%(j+1)]
        ok,p,n,i=surface.ray_cast(Vector((x,y,10)),Vector((0,0,-1)))
        assert ok
        lamp.location=p+n*.039
        lamp.rotation_euler=(Vector((0,0,1)).rotation_difference(n).to_matrix() @
                             Matrix.Rotation(1.28-.14*j,3,'Z')).to_euler()
        lamp.scale.y=1.04


def fair_outer_edge():
    # Register the high rail in the existing SITE_13 camera, never moving
    # the camera or pushing the adjoining lower chart across its seam.
    shell=s.objects['Roof | continuous sweep']
    edging=s.objects['Roof | shaded edge']
    line=edging.data.splines[0].points
    orig=np.array([v.co[:3] for v in line])
    assert len(orig)==337
    cam=s.objects['SITE_13']
    mat=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=3840,y=1608)@cam.matrix_world.inverted())
    def project(p):
        q=np.c_[p,np.ones(len(p))]@mat.T
        return q[:,:2]/q[:,3:4]*[960,-402]+[960,402]
    def xy(p,z):
        a,b=p/[960,-402]-[1,-1]
        m=mat[:2]-np.outer([a,b],mat[3])
        return np.linalg.solve(m[:,:2],-m[:,2:]@[z,1])
    # Two tangent cubic spans. The shared tangent runs through the crown.
    def cubic(a,b,c,d):
        t=np.linspace(0,1,401)[:,None]
        return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
    top=orig.copy()
    top[:,2]+=.40
    guide=project(top)
    start,end=180,326
    desired=np.vstack([cubic(guide[end],[826,436],[891,417],[1018,417])[:-1],
                       cubic([1018,417],[1227,417],[1401,455],[1454,631])])[::-1]
    def fractions(p):
        path=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        return path/path[-1]
    us=fractions(guide[start:end+1])
    vs=fractions(desired)
    dst=np.stack([np.interp(us,vs,q) for q in desired.T],axis=1)
    goal=orig[:,:2].copy()
    goal[start:end+1]=[xy(p,z) for p,z in zip(dst,top[start:end+1,2])]
    for i in range(165,start):goal[i]+=smooth((i-165)/15)*(goal[start]-orig[start,:2])
    # Extend the boundary displacement smoothly into the sheet. Pin the
    # inboard edge, the region around both wells and the return fascia.
    indices=np.r_[np.arange(36,162,8),np.arange(162,336)]
    key=orig[indices,:2]
    anchor=np.array([[x,y] for x in (-1,2,6) for y in (10,13,16,19,22)])
    controls=np.vstack([key,anchor])
    rhs=np.vstack([goal[indices]-key,np.zeros((len(anchor)+3,2))])
    def kernel(q):
        d2=((q[:,None,:]-controls[None,:,:])**2).sum(2)
        return np.c_[d2*np.log(d2+1.e-12),q,np.ones(len(q))]
    w=kernel(controls)
    weights=np.linalg.solve(np.vstack([w,np.c_[w[:,-3:].T,np.zeros((3,3))]]),rhs)
    def offset(q):
        fac=np.clip((-q[:,0]-1.35)/2.,0,1)
        return (kernel(q)@weights)*(fac*fac*(3-2*fac))[:,None]
    def deform(ob):
        points=[v for v in vertices(ob) if v.co.x<-1.35 and v.co.z>6.5 and v.co.y>9.0]
        for i in range(0,len(points),1024):
            block=points[i:i+1024]
            q=np.array([v.co[:2] for v in block])
            for v,pos in zip(block,q+offset(q)):v.co.xy=pos
        if ob.type=='MESH':ob.data.update()
    deform(shell)
    deform(edging)
    shell['west_rail']='Fair sweep from lounge to gallery, fixed landward camera'
    bpy.context.view_layer.update()


def plan_camera():
    # Check the actual XY silhouette independent of perspective foreshortening.
    cam=s.objects['ROOF_PLAN'].copy()
    cam.data=cam.data.copy()
    cam.name=cam.data.name='PLAN_14'
    s.objects['ROOF_PLAN'].users_collection[0].objects.link(cam)
    cam.location=(-2.8,14.8,92)
    cam.rotation_euler=(0,0,tau/2)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=95.5
    cam.data.shift_x=cam.data.shift_y=0
    cam['Purpose']='Orthographic plan. Use a 1920 x 1120 gate to see both eaves.'
    bpy.context.view_layer.update()


def build():
    assert Path(bpy.data.filepath).stem=='Malibu_13' and bpy.app.background
    s.frame_set(1)
    circle()
    fit_returns()
    fair_outer_edge()
    plan_camera()
    s.camera=s.objects['SITE_13']
    s.name='Malibu • circular pavilion and west arc 14'
    s['Stage']='14 / East circle and continuous west arc. Retain 13 landward camera.'
    s.render.filepath='//../previews/revision14/'
    bpy.context.view_layer.update()


if __name__=='__main__':
    build()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_14.blend'),compress=True,relative_remap=False)
