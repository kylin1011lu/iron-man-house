"""Local east-wing revision on a separate copy of the coastal study. Run on 02 only."""
import sys,bpy,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
s=bpy.context.scene
assert bpy.app.background and Path(bpy.data.filepath).name=='Malibu_02.blend'
def obj(n):return s.objects[n]
def material(n):return bpy.data.materials[n]
def remove(o):bpy.data.objects.remove(o,do_unlink=True)
def sat(t):return min(1.,max(0.,t))
def soft(t):
    q=sat(t)
    return q*q*(3-2*q)
ivory=material('Ivory | roof')
stone=material('Warm white | concrete')
shadow=material('Travertine | mass')
metal=material('Brushed aluminium')
smoke=material('Outer glass | preview').copy()
smoke.name='East | grey blue curved glass'
bs=smoke.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.027,.056,.064,1)
bs.inputs['Metallic'].default_value=.245
bs.inputs['Roughness'].default_value=.304
dark=mat('East | anodized dark bronze',(.084,.099,.095),.37,.54)
# Replace the 02 alignments only in this new file. Same optics and sea-level origin.
for o in list(s.objects):
    if o.name.startswith(('Guest glazing','Guest terrace','East roof | perimeter','East | tapered haunch','Edge shadow | East roof','Edge shadow | Guest terrace')):
        remove(o)
group('32 / East wing over ramp')
# Distinct outlines for the thin cornice, the ribbon glass and the deep outer fascia.
roof=spline([(6.7,20.5),(12,16.3),(22.3,14.2),(32.8,15.9),(37.79,20.91),(35.27,27.24),(30.47,34.5),(22,37.64),(13,35.4),(7.2,30.2)],14)
def shrink(path,cx,cy,f):
    return [(cx+f*(x-cx),cy+f*(y-cy)) for x,y in path]
def loft(name,rings,m,smooth=True):
    n=len(rings[0]);assert all(len(r)==n for r in rings)
    faces=[]
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(n*(len(rings)-1),n*len(rings)))])
    o=mesh(name,[v for ring in rings for v in ring],faces,m,smooth=smooth)
    for p in list(o.data.polygons)[-2:]:p.use_smooth=False
    return o
def rings(path,x,y,layers):
    return [[(u,v,z) for u,v in shrink(path,x,y,fac)] for fac,z in layers]
loft('East roof | perimeter',rings(roof,21,25,[(.935,8.003),(.987,8.094),(.998,8.17),(1,8.214),(1,8.348),(.998,8.401),(.991,8.437),(.935,8.50)]),ivory)
for o in s.objects:
    if o.name.startswith(('East roof hatch','East slot')):o.location.z-=.08
rod('East | recessed eave joint',[(x,y,8.04) for x,y in shrink(roof,21,25,.982)],.024,dark,True)
deck=spline([(8.5,20.8),(13.27,17.0),(22.53,15.48),(31.35,16.67),(35.63,21.35),(33.39,27.39),(29.1,32.7),(22,35.89),(14.47,34.28),(8.92,29.54)],14)
loft('Guest terrace',rings(deck,21,25,[(.906,3.955),(.97,4.009),(.994,4.054),(1,4.133),(1,4.715)]),stone)
# A parapet around the slab. Floor remains level with the adjoining upper floor.
def parapet_z(x,y):return 4.725+.695*soft((x-11)/6)
outer=shrink(deck,21,25,.999)
# A single uninterrupted outside face runs past the interior slab level.
fascia=obj('Guest terrace')
for v in fascia.data.vertices:
    if v.co.z>4.70:v.co.z=parapet_z(v.co.x,v.co.y)
# Remove the top cap and return inwards, preserving a walkable floor at +4.72 m.
import bmesh
bm=bmesh.new();bm.from_mesh(fascia.data)
bm.faces.ensure_lookup_table()
bm.faces.remove(max(bm.faces,key=lambda f:f.calc_center_median().z))
bm.to_mesh(fascia.data);bm.free()
edge=shrink(deck,21,25,.986)
n=len(deck)
mesh('East | parapet reveal',[(x,y,parapet_z(x,y)) for x,y in deck]+[(x,y,parapet_z(x,y)) for x,y in edge],[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],stone)
strip('East | radiused parapet',edge,4.714,parapet_z,stone,closed=True)
slab('East | floor finish',edge,4.616,4.72,shadow,.008)

rod('East | metal coping',[(x,y,parapet_z(x,y)+.005) for x,y in outer],.034,dark,True)
glassline=spline([(9.65,21.2),(14.33,17.90),(22.4,16.54),(29.49,17.98),(32.00,22.04),(30.08,26.67),(26.0,31.53),(20.8,33.68),(14.4,32.83),(9.22,28.3)],14)
pane=strip('Guest glazing.Panes',glassline,4.72,8.026,smoke,.019,closed=True)
for p in pane.data.polygons:p.use_smooth=True
for z in [4.757,7.96]:rod('Guest glazing.Sill',[(x,y,z) for x,y in glassline],.043,dark,True)
# Reflections vary around the curved facade. Individual tinted panels follow the joint positions.
blue=smoke.copy();blue.name='East | low-iron panel'
bs=blue.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.042,.096,.121,1.)
bs.inputs['Metallic'].default_value=.38
pane.data.materials.append(blue)
# Vertical joints distributed by arc length.
lengths=[0.]
for i,(x,y) in enumerate(glassline):
    a,b=glassline[(i+1)%len(glassline)]
    lengths.append(lengths[-1]+math.hypot(a-x,b-y))
for j,poly in enumerate(pane.data.polygons):
    angle=lengths[j]*29/lengths[-1]
    if round(angle)%4 in (1,2):poly.material_index=1
for i in range(29):
    d=lengths[-1]*i/29
    j=max(j for j,l in enumerate(lengths[:-1]) if l<=d)
    u=Vector(glassline[j]).lerp(Vector(glassline[(j+1)%len(glassline)]),(d-lengths[j])/(lengths[j+1]-lengths[j]))
    rod('Guest glazing.Mullion',[(*u,4.743),(*u,8.0)],.035,metal)
# Narrow pedestal at the return of the ramp. The rear sits on the tunnel roof,
# with an eased radius into the cantilevered floor and a clear channel beneath.
group('35 / East cantilever and palm court')
pier=spline([(20.7,18.97),(21.17,17.05),(24.04,16.9),(26.6,17.12),(28.09,18.4),(28.18,22.29),(27.42,25.61),(24.49,29.34),(21,29.34),(20.42,26.84)],12)
layers=[(-.835,.965),(.06,.986),(1.0,1.002),(1.91,1.031),(2.45,1.056),(2.97,1.093),(3.33,1.13),(3.62,1.191),(3.825,1.269),(3.925,1.338),(4.017,1.389)]
basalt=mat('East | shaded pier',(.074,.076,.078),.78)
wall=loft('East | concave return',rings(pier,23.8,22.5,[(k,z) for z,k in layers]),basalt)
# Bridge over the curved approach. The outboard wall is above the tunnel.
slab('East | concealed bearing',spline([(19.1,17.72),(24.7,16.4),(28.16,18.07),(28.34,23.2),(27.3,26.41),(24.2,29.42),(19.38,27.4)],9),-1.076,-.77,basalt,.035)

# Palm terrace is in front of the undercroft. Keep the lower garden distinct from the upper deck.
for o in list(s.objects):
    if o.name.startswith(('Planter infill','Terrace planter')) and o.data.vertices[0].co.x>21:remove(o)
for o in list(s.objects):
    if o.name.startswith('Balcony.Clip') and o.location.x>21:remove(o)
    elif o.name in ('Balcony.Glass','Balcony.Cap'):
        remove(o)
slab0=obj('01 | Main continuous slab')
# A level cut keeps the large main-floor polygons planar.
for modifier in list(slab0.modifiers):
    if modifier.type=='BEVEL':slab0.modifiers.remove(modifier)
cut(slab0,box('East | trim court',(37.34,9.3,-.51),(34.,14.,1.82),None))
bevel(slab0,.065)
for o in list(s.objects):
    if o.name.startswith('Edge shadow | 01 | Main continuous slab'):
        for sp in o.data.splines:
            for pt in sp.points:
                if pt.co.x>20.28:pt.co.x=20.28
# The transparent guard terminates at the palm court.
main=[(-17,8.5),(-13,3.2),(-8.4,.92),(-4,.18),(0,0),(5,.24),(9,1.14),(14,3.8),(19,5.5),(21.42,5.95)]
front=spline(main,9,False)
strip('Balcony.Glass',front,.045,.95,material('Clear panels | preview'))
rod('Balcony.Cap',[(x,y,.95) for x,y in front],.031,metal)
court=spline([(19.33,5.66),(22.64,6.13),(26.52,6.79),(29.38,7.89),(29.52,9.15),(27.88,10.65),(24.56,11.67),(22.33,12.24),(19.35,13.21)],14)
def rise(x,y):return .018+.598*soft((x-19.75)/4.8)
rings_c=[[(x,y,z) for x,y in shrink(court,24.,9.15,k)] for z,k in [(-.888,.932),(-.85,.984),(-.81,.999),(-.775,1.),(-.044,1.),(-.013,.998),(0,.992)]]
platform=loft('East | palm court cap',rings_c,ivory)
# Conform the top and underside to the local rise. Tessellate long faces before bending.
bm=bmesh.new();bm.from_mesh(platform.data)
for k in range(17):
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        plane_co=Vector((19.75+k*.30,0,0)),plane_no=Vector((1,0,0)),dist=.00001)
for v in bm.verts:v.co.z+=rise(v.co.x,v.co.y)
bm.normal_update()
bm.to_mesh(platform.data);bm.free()
# Bearing under the court joins the tunnel roof. Leave the outermost soffit cantilevered.
bearing=shrink(court,23.,9.1,.844)
slab('East | court base',bearing,-.882,lambda x,y:rise(x,y)-.814,basalt,.025)
for i,(x,y) in enumerate([(25.47,9.6),(25.15,9.03)]):
    disk('East | palm sleeve',x,y,rise(x,y),.284,.021,dark,.01)
    disk('East | palm bed',x,y,rise(x,y)+.02,.244,.01,material('Planting | mass'))
# Separate the two tall background cypresses from the silhouette. Leave western trees untouched.
# Retain the existing palm meshes. Adjust only the foreground pair and their own fronds.
crowns=obj('Dume • palm crowns')
for i,d in enumerate([(-1.05,-.11,-.24),(-.95,.14,-1.51)]):
    stem=obj('Palm | bole.%03d'%(3+i))
    sp=stem.data.splines[0]
    tip=sp.points[-1].co.xyz.copy()
    shift=Vector(d)
    for j,pt in enumerate(sp.points):
        u=j/(len(sp.points)-1)
        pt.co.xyz+=shift*u+Vector(((.37,1.45)[i],(0.,-.07)[i],-.433))*(1-u)
    for v in obj('Palm | leaves.%03d'%(3+i)).data.vertices:v.co=tip+shift+(v.co-tip)*.72
    stem.data.bevel_depth=.103
# Mesh batches are deterministic. Recover the split indices without re-creating any scene objects.
import planting,random
rng=random.Random(1327)
offset=0
for idx in range(6):
    stem=obj('Palm | bole'+('.%03d'%idx if idx else ''))
    tip=stem.data.splines[0].points[-1].co.xyz.copy()
    b=planting._Batch();planting._palm(b,tip,rng)
    n=len(b.v)
    if idx in (3,4):
        for k,pt in enumerate(b.v):crowns.data.vertices[offset+k].co=tip+(pt-tip)*.70
    offset+=n
assert offset==len(crowns.data.vertices)
crowns.data.update()
# Reduce the high shoulder behind the cantilever in the eastern valley.
for n in ['Headland | erosion study','Backshore | crowns','Low hills | strand']:
    o=obj(n)
    for v in o.data.vertices:
        x,y,z=v.co
        if x<33.5 or y<47.:continue
        k=soft((x-33.5)/5)*soft((y-47)/14)*soft((95-x)/27)
        if n=='Headland | erosion study':v.co.z-=3.96*k
        else:v.co.z-=4.25*k
    o.data.update()
# Anchor the tree pairs on the evaluated cliff. Keep a common transform for each
# entire tree to avoid drawing leaves across the empty space between them.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
ground=BVHTree.FromObject(obj('Headland | erosion study'),bpy.context.evaluated_depsgraph_get())
for name in ['Dume • cypress sprays','Cypress']:
    trees=obj(name)
    stride=len(trees.data.vertices)//6
    assert stride*6==len(trees.data.vertices)
    for j,(x1,y1,x2,y2) in enumerate([(35,35,37.92,32.48),(37.5,38,41.12,35.63)],4):
        points=[trees.data.vertices[i] for i in range(stride*j,stride*(j+1))]
        z0=min(v.co.z for v in points)
        q,_,_,_=ground.ray_cast(Vector((x2,y2,20)),Vector((0,0,-1)),60)
        assert q is not None
        for v in points:
            x,y,z=v.co
            v.co=(x2+.705*(x-x1),y2+.705*(y-y1),q.z-.29+(z-z0)*.345)
    trees.data.update()
# Shade the coastal face of the ramp and soften its exposed lip.
for part in ('Curve ceiling','Tunnel ceiling'):
    obj(part).data.materials[0]=basalt
s['Stage']='03 / east wing profile study. Same cameras and routes as 02.'
s.name='Malibu • eastern cantilever 03'
s.camera=obj('F003')
s.frame_set(1)
s.render.filepath='//../previews/east/03/'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/Malibu_03.blend'),compress=True,relative_remap=False)
