"""Fourth-pass coastal vegetation and atmospheric perspective, in metres.
No camera cards. The headland itself and the existing palms stay untouched.
"""
import bpy
from math import sin,cos,exp,pi
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
import random
from array import array

_LABEL='54 / Dume • vegetation and relief'
_Z=Vector((0,0,1))

def _noise(x,y,z):
    return noise.noise(Vector((x,y,z)),noise_basis='PERLIN_NEW')

def _ramp(node,palette):
    for e,c in zip(node.color_ramp.elements,palette):
        e.color=(*c,1)

def _landscape():
    # The valley behind the house and the two shoulders measured on F003.
    ridge=bpy.data.objects['Distant hills | silhouette']
    for v in ridge.data.vertices:
        x,y,z=v.co
        if y<151 or abs(x)>430:
            continue
        lift=18*min(1,abs(x+24)/180)+14*exp(-((x-71)/54)**2)
        if x>15:
            lift-=8*exp(-((x-133)/49)**2)+9*exp(-((x-226)/19)**2)
        elif x< -90:
            lift+=8*min(1.,(-x-90)/160)
        weight=min(1,(y-151)/135)*min(1,(430-abs(x))/72)
        v.co.z+=weight*(lift+3.6*_noise(.053*x,.034*y,5)+1.65*_noise(.131*x,.066*y,7))
    ridge.data.update()
    # Cooler, less contrasty offshore atmosphere on the distant landscape.
    mat=ridge.data.materials[0].copy()
    mat.name='Dume IV | sage ridgeline'
    ridge.data.materials[0]=mat
    for n in mat.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            n.inputs['Emission Color'].default_value=(.633,.737,.783,1.)
        if n.type=='VALTORGB':
            _ramp(n,[(.008,.02,.019),(.029,.058,.045),(.083,.132,.078),(.178,.208,.133),(.382,.324,.238)])
        if n.type=='MAP_RANGE':
            n.inputs[4].default_value=.344
        if n.type=='BUMP':
            n.inputs['Distance'].default_value=.52
    # Break up a regular horizontal sandstone banding. More dry sage on
    # the rim, larger and lighter strata below the planting line.
    cliff=bpy.data.materials['Cliff | mass']
    for n in cliff.node_tree.nodes:
        if n.type=='TEX_NOISE':
            scl=n.inputs['Scale']
            if abs(scl.default_value-.91)<.002:
                scl.default_value=.933
                n.inputs['Distortion'].default_value=.915
            if abs(scl.default_value-.166)<.002:
                scl.default_value=.227
                n.inputs['Distortion'].default_value=.68
        if n.type=='VECT_MATH' and n.inputs[1].default_value[2]>2.72:
            n.inputs[1].default_value=(1.26,1.31,1.03)
        if n.type=='MAP_RANGE':
            if abs(n.inputs[1].default_value-.446)<.002:
                n.inputs[1].default_value=.447
                n.inputs[2].default_value=.507
            if abs(n.inputs[1].default_value+36)<.01:
                n.inputs[1].default_value=-30
                n.inputs[2].default_value=-6
        if n.type=='VALTORGB' and len(n.color_ramp.elements)==4:
            _ramp(n,[(.007,.009,.003),(.017,.024,.005),(.052,.053,.013),(.198,.13,.044)])
        if n.type=='VALTORGB' and abs(n.color_ramp.elements[0].position-.295)<.001:
            _ramp(n,[(.051,.024,.011),(.138,.053,.025),(.363,.161,.069),(.476,.273,.122),
                     (.68,.442,.219),(.843,.678,.488)])
        if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and abs(n.inputs[0].default_value-.73)<.001:
            n.inputs[0].default_value=.39
        if n.type=='BUMP':
            n.inputs['Strength'].default_value*=.79

class _Vegetation:
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.mats=array('i')
    def spray(self,p,r,h,m,rng,n):
        # All leaf fans grow from the same rooted point. Outer tips lean and
        # overlap, leaving a fine broken profile rather than detached stones.
        x,y,z=p
        u=rng.uniform
        phase=u(0,6.28)
        start=len(self.verts)
        self.verts.append((x,y,z-.16*h))
        for j in range(n):
            a=phase+j*2.39996+u(-.31,.31)
            c,s=cos(a),sin(a)
            rho=r*u(.46,1.15)
            up=h*u(.68,1.07)*(1.1-.34*rho/r)
            t=u(.31,.56)
            w=r*u(.22,.43)
            k=len(self.verts)
            self.verts.extend(((x+t*rho*c-w*s,y+t*rho*s+w*c,z+up*.57),
                               (x+t*rho*c+w*s,y+t*rho*s-w*c,z+up*.57),
                               (x+rho*c,y+rho*s,z+up),
                               (x+.86*rho*c-.714*w*s,y+.86*rho*s+.714*w*c,z+up*u(.79,1.28))))
            self.faces.extend(((start,k+1,k),(k,k+1,k+2),(k,k+2,k+3)))
            self.mats.extend((0,m,m if j%3 else 1))

    def oak(self,foot,r,h,rng):
        # One closed crown. A continuous outer skirt keeps profile fragments
        # from visually separating, even at a grazing camera angle.
        x,y,z=foot
        i=len(self.verts)
        self.verts.extend(((x+.081*r,y,z+h),(x,y,z-.78*h)))
        u=rng.uniform
        a0=u(0,6.28)
        m=rng.choice((1,2,2,3))
        for level,(radius,alt) in enumerate(((.75,-.13),(1.,.43),(.71,.834))):
            for j in range(12):
                a=a0+(j+u(-.14,.14)+level*.37)*pi/6.
                d=r*radius*u(.818,1.19)
                self.verts.append((x+d*cos(a),y+.913*d*sin(a),z+h*(alt+u(-.15,.15))))
                k=i+2+j+level*12
                q=i+2+(j+1)%12+level*12
                if level==0:
                    self.faces.append((i+1,q,k))
                    self.mats.append(0)
                else:
                    self.faces.append((k-12,q-12,q,k))
                    self.mats.append(1 if level==1 else m)
                if level==2:
                    self.faces.append((i,k,q))
                    self.mats.append(m)

    def finish(self,label,collection,palette):
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata(self.verts,[],self.faces,shade_flat=False)
        for m in palette:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.mats)
        mesh.update()
        ob=bpy.data.objects.new(label,mesh)
        collection.objects.link(ob)
        return ob

def _oaks(col):
    old=bpy.data.objects['Backshore | crowns']
    original=old.data.materials[0]
    colors=[]
    for i,c in enumerate([(.48,.60,.74),(.605,.71,.84),(.694,.774,.853),(.69,.748,.765)]):
        m=original.copy()
        m.name='Dume IV | backshore '+str(i)
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                n.inputs['Emission Color'].default_value=(*c,1.)
                n.inputs['Emission Strength'].default_value=(.064,.077,.084,.08)[i]
                n.inputs['Specular IOR Level'].default_value=.16
            elif n.type=='TEX_NOISE':
                if n.inputs['Scale'].default_value<1:
                    n.inputs['Scale'].default_value=1.893
            elif n.type=='VALTORGB':
                _ramp(n,[(.003,.005,.002),(.011,.018,.009),(.037,.043,.019),(.116,.116,.062)])
        t=m.node_tree
        bs=t.nodes.get('Principled BSDF')
        # Erode the furthest silhouettes only where the leaf mass thins.
        fres=t.nodes.new('ShaderNodeLayerWeight');fres.location=(-1130,925)
        jitter=t.nodes.new('ShaderNodeTexNoise');jitter.location=(-1130,665)
        jitter.inputs['Scale'].default_value=4.15
        jitter.inputs['Detail'].default_value=3.
        pos=t.nodes.new('ShaderNodeNewGeometry');pos.location=(-1350,665)
        t.links.new(pos.outputs['Position'],jitter.inputs['Vector'])
        mult=t.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.location=(-815,862)
        mult.inputs[1].default_value=.217
        t.links.new(fres.outputs['Facing'],mult.inputs[0])
        cut=t.nodes.new('ShaderNodeMath');cut.operation='ADD';cut.location=(-629,757)
        cut.inputs[1].default_value=.317
        t.links.new(mult.outputs[0],cut.inputs[0])
        mask=t.nodes.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.location=(-445,748)
        t.links.new(jitter.outputs[0],mask.inputs[0]);t.links.new(cut.outputs[0],mask.inputs[1])
        t.links.new(mask.outputs[0],bs.inputs['Alpha'])
        colors.append(m)
    rng=random.Random(204)
    u=rng.uniform
    batch=_Vegetation()
    base=old.data.vertices
    terrain=BVHTree.FromObject(bpy.data.objects['Low hills | strand'],bpy.context.evaluated_depsgraph_get())
    ridge=BVHTree.FromObject(bpy.data.objects['Distant hills | silhouette'],bpy.context.evaluated_depsgraph_get())
    for i in range(0,len(base),28):
        if rng.random()<.193:
            continue
        stem=sum((base[j].co for j in range(i,i+7)),Vector())/7
        x,y,z=stem
        r=max(1.,sum((base[j].co-stem).length for j in range(i,i+7))/5.58)
        r=min(3.6,r)
        # Keep both windows of negative space beneath the east eave open.
        if y<68 and abs(x)<78:continue
        foot,_,_,_=terrain.ray_cast(Vector((x,y,18)),-_Z,77)
        if foot is None:continue
        # Omit crowns that would protrude in slivers from the rising rear ridge.
        rear,_,_,_=ridge.ray_cast(Vector((x,y,112)),-_Z,176)
        if rear and rear.z>foot.z+.22:continue
        # At skyline height, connect all sub-crowns to the parent trunk.
        h=r*u(.74,1.48)
        batch.oak(foot,r*1.115,h*1.057,rng)
    ob=batch.finish('Dume IV | layered oak crowns',col,colors)
    old.hide_render=old.hide_viewport=True
    return ob

def _patches(col):
    palette=[]
    for i,base in enumerate([(.011,.016,.004),(.031,.036,.007),(.023,.035,.008),(.064,.056,.011),(.065,.032,.009)]):
        m=bpy.data.materials.new('Dume IV | dry leaves '+str(i))
        m.use_nodes=True
        m.diffuse_color=(*base,1.)
        t=m.node_tree
        bs=t.nodes.get('Principled BSDF')
        bs.inputs['Specular IOR Level'].default_value=.105
        bs.inputs['Emission Color'].default_value=(*base,1)
        bs.inputs['Emission Strength'].default_value=.322
        bs.inputs['Roughness'].default_value=.82
        g=t.nodes.new('ShaderNodeNewGeometry');g.location=(-1050,80)
        a=t.nodes.new('ShaderNodeTexNoise');a.location=(-825,80)
        a.inputs['Scale'].default_value=28.
        a.inputs['Detail'].default_value=3.4
        a.inputs['Roughness'].default_value=.66
        t.links.new(g.outputs['Position'],a.inputs['Vector'])
        tint=t.nodes.new('ShaderNodeValToRGB');tint.location=(-544,182)
        ramp=tint.color_ramp.elements
        ramp[0].position=.34
        ramp[1].position=.705
        ramp[0].color=(*(v*.19 for v in base),1.)
        ramp[1].color=(*(v*1.86 for v in base),1.)
        t.links.new(a.outputs['Fac'],tint.inputs['Fac'])
        t.links.new(tint.outputs[0],bs.inputs['Base Color'])
        bump=t.nodes.new('ShaderNodeBump');bump.location=(-434,-91)
        bump.inputs['Strength'].default_value=.65
        bump.inputs['Distance'].default_value=.049
        t.links.new(a.outputs['Fac'],bump.inputs['Height'])
        t.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
        palette.append(m)
    land=bpy.data.objects['Headland | erosion study']
    terrain=BVHTree.FromObject(land,bpy.context.evaluated_depsgraph_get())
    rng=random.Random(94127)
    u=rng.uniform
    batch=_Vegetation()
    for i in range(3500):
        x,y=u(-78,87),u(-27,12)
        if y>-.1 and -49<x<34:continue
        if 25<x<49 and y>1.8:continue
        if abs(x)<10.7 and y>-4.2:continue
        p,n,_,_=terrain.ray_cast(Vector((x,y,5)),-_Z,40)
        if p is None or n.z<.25 or p.z< -24:continue
        w=_noise(.123*x,.123*y,.067*p.z)+.286*_noise(.43*x,.51*y,.15*p.z)
        if w<-.14+.027*max(0,-p.z-7):continue
        for j in range(9):
            a,b=x+rng.gauss(0,.87),y+rng.gauss(0,.62)
            if b>0 and -50<a<47:continue
            p,n,_,_=terrain.ray_cast(Vector((a,b,6)),-_Z,39)
            if p is None or p.z>-.72 or n.z<.15:continue
            r=u(.139,.608)*min(1.2,1.05+w*.94)
            color=rng.choice((0,0,1,1,2,2,3,4))
            batch.spray(p,.943*r,.86*r,color,rng,16)
        if len(batch.faces)>257000:break
    # Local belts from the pool detail. Leave the centre of the stone footing
    # legible and cast again after site grading so roots follow the new slope.
    edge=random.Random(497)
    for x,y,w,d in [(-51.1,5.75,1.4,2.75),(-48.6,1.49,1.19,1.42),
                    (-43.97,-1.02,1.08,.61),(-35.17,-1.54,1.29,1.17),
                    (-31.25,.87,1.35,1.36),(-27.6,2.06,1.69,1.31)]:
        for _ in range(86):
            a,b=edge.gauss(x,w),edge.gauss(y,d)
            if -42<a<-36 and b>-1.27:continue
            p,n,_,_=terrain.ray_cast(Vector((a,b,12)),-_Z,30)
            if p is None or p.z>-.85 or n.z<.07:continue
            r=edge.uniform(.14,.57)
            hue=edge.choice((0,0,1,1,2,3))
            batch.spray(p,r*.91,r*.87,hue,edge,23)
    return batch.finish('Dume IV | salt scrub and sage',col,palette)

def build():
    if _LABEL in bpy.data.collections:
        return bpy.data.collections[_LABEL]
    col=bpy.data.collections.new(_LABEL)
    _landscape()
    _oaks(col)
    _patches(col)
    bpy.context.scene.collection.children.link(col)
    return col
