"""Landward study. Start from the intact 11, retaining all its cameras."""
from pathlib import Path
from math import radians, sin, cos, ceil
import sys
import bpy, bmesh
from mathutils import Vector, Matrix


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'scripts'))
sys.dont_write_bytecode = True
def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)

def rail(x,points):
    # Hermite interpolation with averaged tangents in metres.
    if x<=points[0][0]:return points[0][1]
    if x>=points[-1][0]:return points[-1][1]
    def slope(i):
        return ((points[i+1][1]-points[i-1][1])/(points[i+1][0]-points[i-1][0])
                if 0<i<len(points)-1 else 0)
    for i,((a,b),(c,d)) in enumerate(zip(points,points[1:])):
        if x<=c:
            t=(x-a)/(c-a)
            return b+(d-b)*smooth(t)+(c-a)*t*(1-t)*(slope(i)*(1-t)-slope(i+1)*t)


s = bpy.context.scene


def camera():
    source = s.objects['SITE_MATCH']
    obj = source.copy()
    obj.data = source.data.copy()
    obj.name = obj.data.name = 'SITE_13'
    source.users_collection[0].objects.link(obj)
    # At the aim plane, metres and pixels are independent of focal distance.
    az, el, roll = map(radians, (12.7, 45.75, .6))
    distance, scale = 460, 30.5
    direction = Vector((sin(az)*cos(el), cos(az)*cos(el), sin(el)))
    point = Vector((0, 18.5, 9.51)) + distance*direction
    obj.matrix_world = (Matrix.Translation(point) @ (-direction).to_track_quat('-Z','Y').to_matrix().to_4x4()
                        @ Matrix.Rotation(roll,4,'Z'))
    obj.data.lens = obj.data.sensor_width*scale*distance/3840
    obj.data.shift_x = (1920-1497)/3840
    obj.data.shift_y = (1034-804)/3840
    obj.data.clip_end = max(obj.data.clip_end, 1800)
    obj['Purpose'] = 'Landward study from the rim centres and exterior silhouette. Inferred perspective.'
    bpy.context.view_layer.update()
    return obj


def extend(obj, controls, limit):
    """Continue the rim and soffit as one shell. Keep window heads and holes in place.

    The strip starts at the former exposed vertical faces. Guide the new
    arris along the oblique sightlines from the near sea camera. This
    constrains its elevation without flattening the two existing roofs.
    """
    eye = s.objects['EXT_NEAR'].location
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    sections, sides = {}, []
    for f in bm.faces:
        if len(f.verts)!=4 or abs(f.normal.z)>.01:
            continue
        mid = f.calc_center_median()
        if mid.y>limit(mid.x) or f.normal.y>-.05:
            continue
        top = sorted(f.verts,key=lambda v:v.co.z)[2:]
        if not any(controls[0][0]<v.co.x<controls[-1][0] for v in top):
            continue
        for v in top:
            bot = min(v.link_edges,key=lambda e:e.other_vert(v).co.z).other_vert(v)
            assert (bot.co.xy-v.co.xy).length<1.e-5
            sections[v] = bot
        sides.append((f,*top))
    assert len(sections)==len(sides)+1, (obj.name,len(sections),len(sides))
    rows = ceil(max(d for _,d in controls)/.55)
    runs = {}
    for upper,lower in sections.items():
        d = rail(upper.co.x,controls)
        for v in (upper,lower):
            if d<.009:
                runs[v]=[v]*(rows+1)
                continue
            delta=(eye-v.co)*(d/(v.co.y-eye.y))
            runs[v]=[v]+[bm.verts.new(v.co+delta*(j/rows)) for j in range(1,rows+1)]
    def join(seq,rounded=True):
        pts=list(dict.fromkeys(seq))
        if len(pts)>2:
            bm.faces.new(pts).smooth=rounded
    bmesh.ops.delete(bm,geom=[f for f,_,_ in sides],context='FACES_ONLY')
    for _,a,b in sides:
        c,d=sections[a],sections[b]
        for x,y in ((a,b),(c,d)):
            u,v=runs[x],runs[y]
            for i in range(rows):
                join([u[i],v[i],v[i+1],u[i+1]])
        join([runs[x][-1] for x in (a,b,d,c)],False)
    for e in list(bm.edges):
        if not e.link_faces:
            bm.edges.remove(e)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def refine():
    shell = s.objects['Roof | continuous sweep']
    edge = s.objects['Roof | shaded edge']
    visor = s.objects['Lounge | intermediate visor']
    eye = s.objects['EXT_NEAR'].location
    def shift(p,d):
        p.xyz = p.xyz+(eye-p.xyz)*(d/(p.y-eye.y))
    def recut(v):
        p=v.co
        x,y,z=p[:3]
        if -14<x<-9.7 and y<0:
            # Raise the turning radius before it meets the existing garden return.
            shift(p,.66*y*smooth((-x-9.7)/3.88))
        if x<-4 and 9<y<16.6 and z>6.6:
            depth=rail(x,[(-28,0),(-23,.55),(-19,2.05),(-15,2.94),(-10,2.43),(-5,0)])
            shift(p,depth*smooth((16.5-y)/2.3))
        if x<-24 and y>30:
            p.y-=rail(x,[(-42,-.18),(-41,.65),(-40,1.04),(-39,1.34),(-37,1.66),(-35,1.64),(-34,1.4),(-32,1.12),(-30,1.2),(-27,.64),(-24,0)])*smooth((y-30)/6.6)
    for v in shell.data.vertices:recut(v)
    for spline in edge.data.splines:
        for v in spline.points:recut(v)
    extend(shell, [(-10.69,0),(-9.45,1.09),(-8,3.05),(-6.8,4.23),(-4.8,5.96),
        (-2.7,7.35),(0,8.54),(2.6,9.1),(4.35,9.14),(6.3,8.92),(8.3,8.17),
        (10.25,7.1),(11.5,6.17),(12.6,4.98),(13.6,3.23),(14.7,1.05),(16.9,0)],
        lambda x:1.3)
    extend(visor, [(-20.65,0),(-19.45,.85),(-18.1,2.87),(-17,4.1),(-16,4.54),
        (-15,4.3),(-13.1,2.91),(-11.1,1.73),(-10.2,1.88),(-9.1,2.55),(-8.2,3.71),
        (-7,4.38),(-5.8,4.45),(-4.2,4.19),(-3.1,3.83),(-1.1,2.95),(1,1.39),(3.18,0)],
        lambda x:6.3+max(0,-x-12)*1.04)
    # Ease the return at the landward side while keeping the sea extremity.
    def east(v):
        x,y,z=v.co[:3]
        v.co.x+=.93*smooth((11.7-x)/4.9)*smooth((y-21.96)/6.29)
        v.co.y-=1.25*smooth((y-28)/9.3)
        v.co.y+=.73*smooth((19.4-y)/4.8)*smooth((35-x)/7.)*smooth((x-8)/5.)
    for v in s.objects['East roof | perimeter'].data.vertices:east(v)
    for curve in s.objects['East | recessed eave joint'].data.splines:
        for v in curve.points:east(v)
    for j,obj in enumerate(sorted((o for o in s.objects if o.name.startswith('West roof vents')),key=lambda o:o.name)):
        obj.rotation_euler.z=1.36-.099*j
        obj.location.x-=.88
        obj.location.y=34.32-1.45*j
    for j,obj in enumerate(sorted((o for o in s.objects if o.name.startswith('East slot')),key=lambda o:o.name)):
        obj.rotation_euler.z=-.8-.16*j
        obj.location.x-=1.06
        obj.location.y-=.8+.38*j
        obj.scale.y=.79
    def place(obj,x,y,angle,dz):
        # Meet the actual new surface. The original height formula no longer
        # describes the rolled visor and outer edges.
        ok,pt,n,_=shell.ray_cast(Vector((x,y,12)),Vector((0,0,-1)))
        assert ok
        obj.location=pt+n*dz
        obj.rotation_euler=(Vector((0,0,1)).rotation_difference(n).to_matrix() @ Matrix.Rotation(angle,3,'Z')).to_euler()
    for j,(x,y,angle) in enumerate([(12.31,8.87,1.30),(11.91,10.44,1.31),(10.67,11.78,1.19)]):
        obj=s.objects['Lounge clerestory.%03d'%(j+1)]
        obj.scale.y=1.14
        # Use a stable reference axis even on the shallow summit.
        place(obj,x,y,angle,.041)
    for j,(x,y,angle) in enumerate([(-3.55,-1.34,-.95),(-5.28,-2.06,-.72),(-7.69,-2.18,-.35)]):
        source=s.objects['Lounge clerestory']
        slot=source.copy()
        slot.name='Canopy | recessed slot %02d'%(j+1)
        slot.scale=(.55,1.04,.8)
        source.users_collection[0].objects.link(slot)
        place(slot,x,y,angle,.028)
    bpy.context.view_layer.update()


def save():
    s.name='Malibu • landward roof 13'
    s['Stage']='13 / Aerial study. Extended double eave, unchanged drum centres and stair 10.'
    s.camera=s.objects['SITE_13']
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for area in screen.areas:
                if area.type=='VIEW_3D' and not area.spaces.active.use_local_camera:
                    area.spaces.active.camera=s.camera
                    area.spaces.active.region_3d.view_perspective='CAMERA'
    s.render.filepath='//../previews/revision13/'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build'/'Malibu_13.blend'),compress=True,relative_remap=False)


if __name__=='__main__':
    assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_11'
    s.frame_set(1)
    camera()
    refine()
    save()
