"""Small, metre-based Blender construction tools for the Malibu layout."""
import bpy, bmesh
from math import cos,sin,radians,pi,atan2,sqrt
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def group(name):
    global active
    active=bpy.data.collections.get(name)
    if not active:
        active=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(active)
    return active

def link(o):
    active.objects.link(o)
    return o

def mat(name,c,rough=.57,metal=0,transparent=0,glow=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*c,1-transparent)
    m.use_nodes=True
    t=m.node_tree
    bs=t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if glow:
        bs.inputs['Emission Color'].default_value=(*c,1)
        bs.inputs['Emission Strength'].default_value=glow
    if transparent:
        m.surface_render_method='BLENDED'
        clear=t.nodes.new('ShaderNodeBsdfTransparent')
        mix=t.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=transparent
        clear.location=(-200,-360)
        mix.location=(300,80)
        t.nodes['Material Output'].location=(540,80)
        t.links.new(bs.outputs[0],mix.inputs[1])
        t.links.new(clear.outputs[0],mix.inputs[2])
        t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs['Surface'])
    return m

def mesh(name,vs,fs,m=None,bev=0,smooth=False,recalc=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vs,[],fs)
    data.update()
    if recalc:
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
    if smooth:data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if m:data.materials.append(m)
    o=link(bpy.data.objects.new(name,data))
    if bev: bevel(o,bev)
    return o

def bevel(o,r):
    mod=o.modifiers.new('Edge finish','BEVEL')
    mod.width=r
    mod.segments=3 if r>.026 else 2
    mod.limit_method='ANGLE'
    mod.angle_limit=.30
    mod.harden_normals=True
    return o

def spline(points,n=6,loop=True):
    # Interpolating Catmull-Rom through section measurements.
    p=[Vector(v) for v in points]
    def at(i):return p[i%len(p)] if loop else p[max(0,min(i,len(p)-1))]
    result=[]
    for i in range(len(p) if loop else len(p)-1):
        a,b,c,d=[at(i+j) for j in [-1,0,1,2]]
        for k in range(n):
            t=k/n
            result.append(tuple((2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)*.5))
    if not loop:result.append(tuple(p[-1]))
    return result

def arc(x,y,r,a=0,b=360,n=64,ry=None):
    return [(x+r*cos(radians(a+(b-a)*i/n)),y+(r if ry is None else ry)*sin(radians(a+(b-a)*i/n))) for i in range(n+int(abs(b-a)!=360))]

def slab(name,xy,z1,z2,m,bev=0):
    n=len(xy)
    vs=[(x,y,z(x,y) if callable(z) else z) for z in [z1,z2] for x,y in xy]
    fs=[list(range(n-1,-1,-1)),list(range(n,n*2))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n))
    return mesh(name,vs,fs,m,bev,False,True)

def strip(name,path,lo,hi,m,t=0,bev=0,closed=False,top=None):
    a=list(path);b=list(top if top is not None else path)
    vs=[(x,y,z(x,y) if callable(z) else z) for v,z in [(a,lo),(b,hi)] for x,y in v]
    n=len(a)
    fs=[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n if closed else n-1)]
    o=mesh(name,vs,fs,m)
    if t:
        z=o.modifiers.new('Wall build-up','SOLIDIFY')
        z.thickness=t
        z.offset=0
        z.use_even_offset=True
    if bev:bevel(o,bev)
    return o

def box(name,xyz,dim,m,bev=0,rot=0):
    x,y,z=[s*.5 for s in dim]
    o=slab(name,[(-x,-y),(x,-y),(x,y),(-x,y)],-z,z,m,bev)
    o.location=xyz
    o.rotation_euler.z=rot
    return o

def disk(name,x,y,z,r,h,m,bev=0,n=48,ry=None):
    return slab(name,arc(x,y,r,n=n,ry=ry),z,z+h,m,bev)

def rod(name,path,r,m,loop=False,res=2):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=r
    data.bevel_resolution=res
    data.use_fill_caps=True
    sp=data.splines.new('POLY')
    sp.points.add(len(path)-1)
    for i,p in enumerate(path):sp.points[i].co=(*p,1)
    sp.use_cyclic_u=loop
    data.materials.append(m)
    return link(bpy.data.objects.new(name,data))

def cut(o,cutter):
    mod=o.modifiers.new('Open well','BOOLEAN')
    mod.operation='DIFFERENCE'
    if o.data.materials and not cutter.data.materials:cutter.data.materials.append(o.data.materials[0])
    mod.solver='EXACT'
    mod.object=cutter
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    assert len(o.data.vertices)>0,o.name
    bpy.data.objects.remove(cutter,do_unlink=True)

def ring(name,x,y,r1,r2,a,b,z,h,m,n=30,bev=.01):
    return slab(name,arc(x,y,r2,a,b,n)+arc(x,y,r1,b,a,n),z,z+h,m,bev)

def area(name,pos,target,power,w,h,col=(1,.92,.78)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.color=col
    data.shape='RECTANGLE'
    data.size=w
    data.size_y=h
    o=link(bpy.data.objects.new(name,data))
    o.location=pos
    o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return o
