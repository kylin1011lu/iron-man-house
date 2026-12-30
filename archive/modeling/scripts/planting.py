"""Geometry-only planting pass for the saved Malibu blockout.

Scatter footprints and palm tips are read from the existing models. No external
libraries, texture files, context-sensitive operators or scene-wide changes.
"""
from array import array
from math import sin, cos, pi, sqrt
import random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


_GROUP = '52 / Coast • botanical silhouettes'
_Z = Vector((0,0,1))
_GOLDEN = 2.39996323
_PALETTE = [
    ('Shade', (.023,.031,.010)),
    ('Olive', (.064,.076,.019)),
    ('Sage', (.109,.117,.041)),
    ('Sunlit', (.187,.174,.051)),
    ('Ochre', (.225,.128,.040)),
    ('Thatch', (.099,.058,.024)),
    ('Cypress', (.021,.041,.013)),
    ('Bay', (.051,.081,.022)),
    ('Palm', (.082,.105,.022)),
    ('Spear', (.169,.173,.034)),
    ('Bark', (.057,.030,.014)),
]


def _materials():
    out=[]
    for name,base in _PALETTE:
        m=bpy.data.materials.new('Dume | '+name)
        m.diffuse_color=(*base,1)
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*base,1)
        p.inputs['Roughness'].default_value=.78
        p.inputs['Specular IOR Level'].default_value=.23
        out.append(m)
    return out


class _Batch:
    """Batch disconnected leaves into one mesh per planting zone."""
    def __init__(self):
        self.v=[]
        self.f=[]
        self.ids=array('i')

    def strips(self,rows,mat):
        # Each row stores a pair or a triple (left, folded ridge, right).
        prev=None
        for row in rows:
            if prev is not None:
                for j in range(len(prev)-1):
                    self.f.append((prev[j],prev[j+1],len(self.v)+j+1,len(self.v)+j))
                    self.ids.append(mat)
            prev=range(len(self.v),len(self.v)+len(row))
            self.v.extend(row)

    def blade(self,start,mid,tip,width,mat):
        # Two triangular forks form a low-cost spray with an irregular crown.
        i=len(self.v)
        self.v.extend((start,mid-width,tip,mid+width))
        self.f.extend(((i,i+1,i+2),(i,i+2,i+3)))
        self.ids.extend((mat,mat))

    def stem(self,p,q,r,s,mat=10):
        z=(q-p).normalized()
        x=z.orthogonal().normalized()
        y=z.cross(x)
        i=len(self.v)
        for k in range(6):
            a=k*pi/3
            d=x*cos(a)+y*sin(a)
            self.v.extend((p+r*d,q+s*d))
            j=i+k*2
            f=i+(k+1)%6*2
            self.f.append((j,f,f+1,j+1))
            self.ids.append(mat)

    def finish(self,label,col,mats):
        m=bpy.data.meshes.new(label)
        m.from_pydata(self.v,[],self.f,shade_flat=True)
        for mat in mats:
            m.materials.append(mat)
        m.polygons.foreach_set('material_index',self.ids)
        m.update()
        o=bpy.data.objects.new(label,m)
        col.objects.link(o)
        return o


def _axis(a):
    return Vector((cos(a),sin(a),0)),Vector((-sin(a),cos(a),0))


def _palm(batch,tip,rng):
    """Descending tiers of pinnate fronds, drying skirts and short leaf boots."""
    u=rng.uniform
    twist=u(0,6.28)
    for j in range(38):
        a=twist+j*_GOLDEN+u(-.18,.18)
        unit,side=_axis(a)
        layer=j/37
        curl=u(-.56,.56)
        age=layer**1.35
        reach=(1.0+1.94*sin(pi*layer)**.8)*u(.78,1.13)
        rise=u(2.58,3.3)-1.80*age
        drop=u(.48,.82)+age*u(3.25,4.40)
        root=tip-_Z*(.44*layer)+.075*unit
        color=rng.choice((3,8,9) if j<7 else (1,7,8,8,2) if j<26 else
                         (1,2,5,4) if j<31 else (5,5,4,0))

        def spine(t):
            return root+unit*(reach*t)+side*(curl*t*t)+_Z*(rise*t-drop*t*t)
        stalk=[]
        for k in range(17):
            t=k/16
            c=spine(t)
            w=(1-t)*.056+.004
            stalk.append((c-side*w,c+_Z*w*.65,c+side*w))
        batch.strips(stalk,5 if j>27 else 1)
        # A row on each side, with unequal lengths, gaps and a scalloped tip.
        n=32 if j<28 else 19
        for sign in (-1,1):
            for k in range(n):
                t=.102+.89*(k+u(.08,.9))/n
                if rng.random() < (.028 if j<28 else .21):
                    continue
                pos=spine(t)
                tangent=(unit*reach+side*(2*curl*t)+_Z*(rise-2*drop*t)).normalized()
                d=side*sign
                # Offsets are measured in metres from the primary rib.
                span=(.093+.532*sin(pi*t)**.69)*u(.76,1.09)
                sag=u(.21,.69)+age*.76
                end=pos+span*(d*.76+tangent*u(.23,.69)-_Z*sag)
                mid=pos+span*(d*.42+tangent*.15+_Z*(.126-sag*.25))
                width=tangent*u(.026,.058)
                tint=color if rng.random()<.82 else (5 if j>28 else rng.choice((1,2,8)))
                i=len(batch.v)
                batch.v.extend((pos-width*.6,pos+width*.6,mid-width,mid+width,end))
                batch.f.extend(((i,i+1,i+3,i+2),(i+2,i+3,i+4)))
                batch.ids.extend((tint,tint))
    for j in range(55):
        unit,side=_axis(twist+j*_GOLDEN)
        p=tip-_Z*u(.25,.86)
        batch.blade(p,p+.245*unit-_Z*.22,p+.256*unit-_Z*u(.52,1.08),
                    side*.105,rng.choice((4,5,10)))


def _centres(proxy):
    # Each proxy in residence.coast is six rings of nine vertices. The small
    # end rings define its axis; the height pivot is at 41 percent of its span.
    verts=proxy.data.vertices
    if len(verts)%54:
        raise ValueError('Unexpected planting proxy layout: '+proxy.name)
    for i in range(0,len(verts),54):
        vs=[proxy.matrix_world@verts[i+j].co for j in range(54)]
        lower=sum(vs[:9],Vector())/9
        upper=sum(vs[-9:],Vector())/9
        pivot=lower.lerp(upper,.41)
        radius=max(abs(p.x-pivot.x) for p in vs[18:36])*.925
        yield pivot,radius,upper.z-lower.z


def _scrub(batch,base,r,rng,count,tint):
    # Multiple fans of overlapping, folded blades, rather than one closed mass.
    u=rng.uniform
    phase=u(0,6.28)
    width=u(.61,1.08)
    h=u(.71,1.13)
    for j in range(count):
        a=phase+j*_GOLDEN+u(-.29,.29)
        radial,side=_axis(a)
        radial.y*=width
        s=(j+.5)/count
        tip=base+r*(radial*(sqrt(s)*u(.69,1.09))+_Z*(h*(1.01-.61*s)*u(.66,1.32)))
        middle=base.lerp(tip,.684)+_Z*(r*.131)
        shade=tint if rng.random()<.74 else rng.choice((0,1,2,3,5))
        batch.blade(base,middle,tip,side*r*u(.145,.32),shade if j%3 else 0)
        # Bifurcating sprays give a broken silhouette against the bare rock.
        for sign in (-1,1):
            fork=tip+r*(sign*side*u(.07,.28)+_Z*u(-.17,.13)+radial*u(-.13,.11))
            batch.blade(base.lerp(middle,.6),middle.lerp(fork,.42)+_Z*(.065*r),
                        fork,(side+radial*(.78*sign))*(.109*r),shade)


def _cypress(batch,base,h,r,rng):
    u=rng.uniform
    batch.stem(base,base+_Z*(h*.92),.139,.033)
    lean,_=_axis(u(0,6.28))
    for i in range(570):
        t=(i+.18)/570
        main=base+_Z*(h*(.065+.875*t))+lean*(.235*t*t)
        d,side=_axis(_GOLDEN*i+u(-.15,.15))
        width=r*(.115+sin(pi*t**.82)**.59)*(1-.36*t)*u(.75,1.21)
        crown=main+d*width+_Z*u(.22,.57)
        batch.blade(main,main.lerp(crown,.725),crown,side*.196,6)
        hue=rng.choice((0,6,6,7,1)) if t<.8 else rng.choice((6,7,1,2))
        for j in range(6):
            tip=crown+side*u(-.228,.228)+_Z*u(.07,.54)+d*u(-.24,.117)
            batch.blade(main.lerp(crown,.58),crown.lerp(tip,.34),tip,
                        (side+d*u(-.8,.8))*u(.046,.108),hue)


def _planter(batch,base,r,h,rng):
    u=rng.uniform
    for i in range(18):
        d,side=_axis(_GOLDEN*i)
        rise=h*(1-.66*i/18)*u(.75,1.19)
        end=base+d*(r*(.072+.724*i/18))+_Z*(rise*.76)
        elbow=base.lerp(end,.46)+side*r*u(-.105,.105)
        batch.stem(base,elbow,.033,.022)
        batch.stem(elbow,end,.022,.009)
        for j in range(5):
            a,b=_axis(_GOLDEN*j+i)
            bud=end+a*u(.078,.273)*r+_Z*u(-.18,.21)*rise
            batch.stem(end,bud,.009,.003)
            _scrub(batch,bud,r*u(.094,.207),rng,18,rng.choice((7,1,8,2)))
    for i in range(13):
        d,_=_axis(_GOLDEN*i)
        _scrub(batch,base+r*.579*d,.41*r,rng,26,rng.choice((1,2,7)))


def build():
    """Return the generated collection, leaving all input proxies recoverable."""
    if _GROUP in bpy.data.collections:
        return bpy.data.collections[_GROUP]
    src=bpy.data.collections['51 / Boulder and planting proxies'].objects
    palms=[obj for obj in src if obj.name.startswith('Palm | bole')]
    targets=[src[n] for n in ('Coastal scrub','Cypress','Planter crowns')]
    leaves=[obj for obj in src if obj.name.startswith('Palm | leaves')]
    if len(leaves)!=len(palms) or not palms:
        raise ValueError('Palm positions missing in source')
    rng=random.Random(1327)
    col=bpy.data.collections.new(_GROUP)
    mats=_materials()
    batch=_Batch()
    for trunk in palms:
        tip=trunk.matrix_world@trunk.data.splines[0].points[-1].co.xyz
        _palm(batch,tip,rng)
    batch.finish('Dume • palm crowns',col,mats)
    batch=_Batch()
    for pivot,r,h in _centres(targets[1]):
        _cypress(batch,pivot-_Z*(.41*h),h,min(r,1.18),rng)
    batch.finish('Dume • cypress sprays',col,mats)
    batch=_Batch()
    for pivot,r,h in _centres(targets[2]):
        _planter(batch,Vector((pivot.x,pivot.y,1.062)),r,h*.66,rng)
    batch.finish('Dume • terrace planting',col,mats)
    # Re-seat the old scattered centres on the actual displaced triangles.
    terrain=bpy.data.objects['Headland | erosion study']
    surface=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
    batch=_Batch()
    for pivot,r,h in _centres(targets[0]):
        x,y,z=pivot
        if 12<x<32.9 and 5<y<14:
            continue
        if abs(x)<10 and 1<y<6:
            continue
        p,_,_,_=surface.ray_cast(Vector((x,y,z+2.6)),-_Z,5.3)
        if p is None or p.z>-.235:
            continue
        r=min(r,.76)
        tint=rng.choice((0,1,1,1,2,2,3,5))
        _scrub(batch,p-_Z*(.12*r),r,rng,19 if abs(x)<49 else 12,tint)
    batch.finish('Dume • coastal chaparral',col,mats)
    bpy.context.scene.collection.children.link(col)
    for obj in targets+leaves:
        obj.hide_render=True
        obj.hide_viewport=True
    return col
