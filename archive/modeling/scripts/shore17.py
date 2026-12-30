"""Coast study in scene metres. The sloping cove is visible from F032 and COAST_16."""
from math import sin,cos
from random import Random
import bpy
import numpy as np
from mathutils import Vector,noise
from studio import group,mesh,mat

def ease(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)

def bend(obj,fn):
    for vs in [obj.data.vertices]+([k.data for k in obj.data.shape_keys.key_blocks] if obj.data.shape_keys else []):
        pts=np.empty(3*len(vs),dtype='f')
        vs.foreach_get('co',pts)
        fn(*pts.reshape((-1,3)).T)
        vs.foreach_set('co',pts)
    obj.data.update()

def distant(s):
    # The old hills filled the entire western horizon. Leave a wedge of
    # open sea in front of a receding headland. The transform is continuous
    # across the hill skirts, beach and trees.
    def lower(x,y,z):
        k=ease((-x-90)/120)*ease((-x-.93*y+50)/192)
        z+=k*(np.minimum(z,-60)-z)
    for key in ['Low hills | strand','Distant hills | silhouette','Western strand',
                'Backshore | crowns','Dume IV | layered oak crowns']:
        ob=s.objects[key]
        assert ob.matrix_world.is_identity
        bend(ob,lower)
    # The westernmost background buildings stood on ground now in the cove.
    for ob in s.objects:
        if ob.name.startswith(('Backshore | cap','Backshore | terrace','Backshore | window')) and ob.location.x < -140:
            ob.hide_render=ob.hide_viewport=True
    # The projecting spur ends in a small bluff, then the sandy cove begins.
    def spur(x,y,z):
        a=ease((-x-51)/59)*ease((y+36)/30)
        z-=a*(7.6+7*ease((-x-116)/36))*ease((z+48)/31)
        x+=ease((-x-99)/52)*10*ease((y+38)/35)
    for key in ['Headland | erosion study','Shore outcrops','Coastal scrub','Dume • coastal chaparral',
                'Dume IV | salt scrub and sage','Dume | fractured bedding','Surf | break line']:
        bend(s.objects[key],spur)
    # A shallow crescent running several km up the coast, cut into the shelf.
    # Elevation 0 of the ocean is -48 in house coordinates.
    sand=bpy.data.materials['Strand | sand'].copy()
    sand.name='Cove | bleached sand'
    b=sand.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(.95,.734,.474,1)
    b.inputs['Emission Strength'].default_value=.51
    cliff=bpy.data.materials['Dume IV | sage ridgeline'].copy()
    cliff.name='Cove | marine terrace'
    t=cliff.node_tree
    t.nodes['Map Range'].inputs[4].default_value=.174
    t.nodes['Map Range'].inputs[2].default_value=1600.
    t.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.69,.75,.555,1.)
    surf=bpy.data.materials['Foam | wave edge']
    steps=465
    bank=[(86,32),(120,5),(153,2),(192,54),(291,153),(484,298),(717,437),
          (1070,638),(1640,924),(2510,1281),(3920,2014),(5900,2815)]
    d=np.geomspace(86,5900,steps)
    margins=np.interp(d,*zip(*bank))
    pts=[];faces=[];ids=[]
    rows=[(-30,-7),(-2,-.45),(0,-.06),(3,.16),(14,.79),(26,1.05),(42,1.6),(49,1.72),
          (56,2.),(64,3.)]+[(k,4+.277*(k-64))for k in range(73,978,11)]
    cols=len(rows)
    for i,(x,sill) in enumerate(zip(d,margins)):
        rng=1.6*sin(.11*x)+4*sin(.035*x)
        width=.89+min(3,x/396)
        for j,(d0,h) in enumerate(rows):
            t=min(1,max(0,(d0-40)/105))
            dx=sin(d0*.21+x*.017)*t
            y=sill+rng+d0*width+dx*width*8
            amp=noise.fractal(Vector((x*.008,y*.009,3.9)),.72,2,5,noise_basis='PERLIN_NEW')
            z=-48+h*min(2.2,width)+t*(51*amp+11*sin(.03*x))+max(0,d0-144)*.19
            # Feather both ends of the terrain under the sea and existing land.
            strength=(1-t)*ease((x-89)/30)+t*ease((x-110)/289)
            z+=ease((d0-180)/404)*ease((x-240)/778)*(.167*x+36*amp)
            z=-56+min(10+(.163+.024*amp)*x,z+56)*strength*ease((967-d0)/296)
            pts.append((-x+dx*2,y,z))
            if j and i:
                k=i*cols+j
                faces.append((k-cols-1,k-cols,k,k-1))
                ids.append(2 if j==3 else 0 if j<8 else 1)
    c=mesh('Cove | Point Dume strand',pts,faces,sand,smooth=True)
    c.data.materials.append(cliff);c.data.materials.append(surf)
    c.data.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    # Swash advances in thin tapered lines parallel to the curved sand bar.
    pts=[];faces=[]
    for row in range(4):
        for i,(x,sill) in enumerate(zip(d,margins)):
            width=.54+min(2,x/633)
            y=sill-(row*5+2.1)*width+3*sin(x*.043-row*.63)+1.31*sin(x*.089+row)
            w=(.35+2.9*max(0,sin(x*.054+row*1.76)))*width
            k=len(pts)
            if x<172:y+=28*min(1,(172-x)/34)
            pts.extend([(-x,y,-47.88+.015*row),(-x,y+w,-47.88+.015*row)])
            if i and x>182 and sin(x*.029+row)>.01:faces.append((k-2,k-1,k+1,k))
    mesh('Cove | swash fronts',pts,faces,surf)

def mineral(s):
    t=bpy.data.materials['Cliff | mass'].node_tree
    # More weathered pale bedding, pockets of dark foliage, sharper tide stain.
    for e,c in zip(t.nodes['Color Ramp'].color_ramp.elements,
                   [(.044,.021,.009),(.16,.074,.021),(.392,.179,.041),(.582,.294,.077),(.72,.411,.139),(.852,.663,.415)]):
        e.color=(*c,1.)
    t.nodes['Bump'].inputs['Distance'].default_value=.125
    t.nodes['Bump.001'].inputs['Distance'].default_value=.051
    t.nodes['Noise Texture'].inputs['Scale'].default_value=.332
    t.nodes['Noise Texture.003'].inputs['Scale'].default_value=.267
    t.nodes['Map Range'].inputs[1].default_value=.435
    t.nodes['Map Range'].inputs[2].default_value=.536
    t.nodes['Map Range.001'].inputs[1].default_value=-24.
    t.nodes['Map Range.001'].inputs[2].default_value=-4.5
    t.nodes['Map Range.002'].inputs[2].default_value=-43.
    t.nodes['Map Range.002'].inputs[1].default_value=-46.6
    t.nodes['Mix (Legacy).002'].inputs[2].default_value=(.022,.022,.017,1.)
    t.nodes['Vector Math.002'].inputs[1].default_value=(.412,.6,2.42)
    t.nodes['Noise Texture.004'].inputs['Scale'].default_value=.137
    t.nodes['Mix (Legacy).003'].inputs[0].default_value=.304
    t.nodes['Noise Texture.002'].inputs['Scale'].default_value=7.47
    t.nodes['Mix (Legacy).004'].inputs[0].default_value=.545
    # Shelf of chalky marine deposits at the lower third of the wall.
    n=t.nodes; L=t.links.new
    def node(kind,x,y):
        a=n.new('ShaderNode'+kind);a.location=(x,y);return a
    def math(op,a,b,x,y):
        o=node('Math',x,y);o.operation=op
        for pin,val in zip(o.inputs,[a,b]):
            if isinstance(val,(int,float)):pin.default_value=val
            else:L(val,pin)
        return o.outputs[0]
    def field(k,lo,hi,x,y):
        r=node('MapRange',x,y);L(k,r.inputs[0]);r.inputs[1].default_value=lo;r.inputs[2].default_value=hi
        return r.outputs[0]
    z=n['Separate XYZ'].outputs['Z']
    f=n['Noise Texture.004'].outputs['Fac']
    band=math('ADD',z,math('MULTIPLY',f,24,0,1560),200,1560)
    band=math('MULTIPLY',field(band,-27,-21,433,1700),field(band,-12,-19,433,1440),668,1570)
    patches=field(n['Noise Texture.003'].outputs['Fac'],.50,.677,680,1270)
    mask=math('MULTIPLY',patches,band,860,1540)
    mask=math('MULTIPLY',mask,field(n['Noise Texture.004'].outputs['Fac'],.512,.656,660,1000),1050,1560)
    shell=node('MixRGB',1120,1320)
    shell.inputs[2].default_value=(.658,.48,.282,1.)
    L(mask,shell.inputs[0]);L(n['Mix (Legacy).004'].outputs[0],shell.inputs[1])
    bs=n['Principled BSDF'];bs.location=(1460,920)
    L(shell.outputs[0],bs.inputs['Base Color']);L(shell.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.17
    n['Material Output'].location=(1810,900)
    # Blue-green shallows and layered ripples reduce the mirror effect.
    sea=bpy.data.materials['Sea | datum'].node_tree
    n=sea.nodes
    for e,c in zip(n['Color Ramp'].color_ramp.elements,[(.002,.023,.031),(.008,.104,.114),(.022,.214,.175)]):e.color=(*c,1)
    n['Principled BSDF'].inputs['Roughness'].default_value=.235
    n['Principled BSDF'].inputs['Metallic'].default_value=.24
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.36
    n['Bump'].inputs['Distance'].default_value=.29
    n['Bump.001'].inputs['Distance'].default_value=.051
    n['Noise Texture'].inputs['Scale'].default_value=.37
    n['Noise Texture.001'].inputs['Scale'].default_value=2.8
    n['Vector Math'].inputs[1].default_value=(.44,2.27,1.)
    n['Map Range'].inputs[1].default_value=310.
    n['Map Range'].inputs[2].default_value=2260.
    n['Color Ramp.001'].color_ramp.elements[0].color=(.128,.341,.311,1)
    n['Color Ramp.001'].color_ramp.elements[1].color=(1.42,1.625,1.456,1)
    # Warm the haze over the distant ridge only.
    t=bpy.data.materials['Dume IV | sage ridgeline'].node_tree
    t.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.67,.675,.563,1.)
    t.nodes['Map Range'].inputs[4].default_value=.299
    for m in s.objects['Dume IV | layered oak crowns'].data.materials:
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=(.489,.439,.358,1.)
        bs.inputs['Emission Strength'].default_value*=.78

def apply():
    s=bpy.context.scene
    group('56 / Dume • cove and shelf')
    distant(s)
    mineral(s)
    bluff()
    sandstone()
    planting(s)
    bpy.context.view_layer.update()

def planting(s):
    # Low clumps rooted on the evaluated rock, dense around both shoulders.
    rng=Random(1791)
    r=rng.uniform
    land=s.objects['Headland | erosion study']
    cols=[(.015,.019,.005),(.041,.046,.012),(.081,.074,.023),(.124,.116,.037),(.222,.173,.078)]
    palette=[mat('Littoral | sage %d'%i,c,.85) for i,c in enumerate(cols)]
    from coastal_detail import _Vegetation
    batch=_Vegetation()
    for k in range(1050):
        x=r(-94,105)
        y=r(-26,6)
        if abs(x)<12 or (abs(x)<46 and y>-4):continue
        if noise.noise((.082*x,.09*y,1.1),noise_basis='PERLIN_NEW')<-.11 and y<-10:continue
        if y<-15 and rng.random()>.25:continue
        size=r(.33,.96)*(1.15 if y>-10 else .76)
        c=rng.choice((1,1,1,2,2,3,4))
        for j in range(9):
            u=x+size*r(-1.62,1.62);v=y+size*r(-.99,.99)
            ok,q,n,_=land.ray_cast((u,v,7),(0,0,-1),distance=42)
            if not ok or n.z<.26 or q.z < -24 or (q.z < -17 and j>2):continue
            radius=size*r(.32,.79)
            batch.spray(q,radius,radius*r(.68,1.21),c,rng,rng.randint(7,12))
    batch.finish('Cove | cliff sage',group('56 / Dume • cove and shelf'),palette)
    # Keep the established trunks and the movement of each wind shape key.
    tree=s.objects['Dume • palm crowns']
    tips=np.array([list(p.matrix_world@p.data.splines[0].points[-1].co.xyz)
                  for p in s.objects if p.name.startswith('Palm | bole')])
    def widen(x,y,z):
        pts=np.column_stack((x,y,z))
        idx=((pts[:,None]-tips[None,:])**2).sum(axis=2).argmin(axis=1)
        x+=(x-tips[idx,0])*.43
        y+=(y-tips[idx,1])*.43
        z-=np.maximum(0,tips[idx,2]-z)*.35
    bend(tree,widen)

def bluff():
    # The stepped west tip changes the silhouette only in the two oblique
    # views. Continue the same rock shader and dark tidal zone under water.
    from math import tau
    rock=bpy.data.materials['Cliff | mass']
    foam=bpy.data.materials['Foam | wave edge']
    def mass(label,x,y,sx,sy,top,layers,n):
        pts=[];fs=[]
        for j in range(layers+1):
            t=j/layers
            r=np.interp(t,[0,.17,.53,.78,.9,1],[1.36,1.15,1,.966,.833,0])
            for k in range(n if j<layers else 1):
                a=tau*k/n
                u=x+r*sx*cos(a)+(t-.46)*5
                v=y+r*sy*sin(a)+(.5-t)*1.9
                z=-55+(top+55)*t
                f=noise.fractal((u*.112,v*.122,z*.062),.674,2.,5,noise_basis='PERLIN_NEW')
                u+=1.84*f
                v+=2.19*f
                z+=min(1,sy/6.)*(2.45*f+1.02*sin(u*.24+v*.21))
                pts.append((u,v,z))
                if 0<j<layers:
                    i=j*n+k;h=j*n+(k+1)%n
                    fs.append((i-n,h-n,h,i))
        for k in range(n):
            fs.append(((layers-1)*n+k,(layers-1)*n+(k+1)%n,len(pts)-1))
        fs.append(tuple(reversed(range(n))))
        mesh(label,pts,fs,rock,smooth=True)
    mass('Cove | west spur',-121,-.4,22,11,-20.2,45,96)
    mass('Cove | western bedding',-135,-1.2,11,8,-20.79,33,75)
    mass('Cove | wave-cut platform',-142,-3.1,17,11,-36,21,68)
    rng=Random(920)
    for i in range(16):
        x,y=rng.uniform(-173,-128),rng.uniform(-19,-10)
        mass('Cove | tidal rocks',x,y,rng.uniform(1,5),rng.uniform(1.3,4.1),rng.uniform(-47.9,-42.8),9,17)
    pts=[];fs=[]
    for k in range(380):
        a=tau*k/380
        for offset in [1.,1.091+.038*sin(11*a)+.017*sin(57*a)]:
            pts.append((-142+offset*23*cos(a),-4+offset*14*sin(a),-47.863))
        i=2*k
        if k and sin(a*18)+.34*sin(a*41)>-.6:fs.append((i-2,i-1,i+1,i))
    mesh('Cove | spray at waterline',pts,fs,foam)

def sandstone():
    # Beds exposed between the two shoulders below the ribs, well below
    # the retaining wall. Continuous dark joints lead into broken talus.
    from math import tau
    m=bpy.data.materials['Cliff | mass'].copy()
    m.name='Cove | bedded sandstone'
    n=m.node_tree.nodes
    n['Noise Texture'].inputs['Scale'].default_value=.196
    n['Noise Texture.001'].inputs['Scale'].default_value=.75
    n['Bump'].inputs['Distance'].default_value=.102
    n['Map Range.001'].inputs[1].default_value=-12.
    n['Map Range.001'].inputs[2].default_value=-5.
    for e in n['Color Ramp'].color_ramp.elements:
        e.color=tuple(v*.72 for v in e.color[:3])+(1.,)
    rng=Random(1799)
    r=rng.uniform
    pts=[];fs=[]
    for i,(x,y,w,z,h) in enumerate([(-27,-19.5,9.8,-13.94,18.4),(-20.3,-17.1,4.2,-14.06,16.7),
           (-13.9,-15.5,11.7,-13.45,19.3),(-7.6,-15.2,3.3,-15.2,16.3),
           (-.42,-15.4,13.4,-14.38,18.8),(8,-19.3,7.1,-17.6,14.7)]):
        first=len(pts)
        n=80
        levels=38
        dx=r(-2.3,3.1)
        for layer in range(levels+1):
            t=layer/levels
            radius=np.interp(t,[0,.23,.36,.45,.51,.74,.825,.94,1],[.77,.9,.93,.94,1.,1.02,1.,.96,.41])
            for j in range(n):
                a=tau*j/n
                def sq(v):return np.sign(v)*abs(v)**.31
                u=x+sq(cos(a))*.55*w*radius+dx*(t-.5)
                v=y+sq(sin(a))*5.5*radius+2.9*(t-.5)
                e=z+h*(t-1)-.055*(u-x)+.15*(v-y)
                f=noise.fractal((u*.314,v*.39,e*.184),.61,2.,5,noise_basis='PERLIN_NEW')
                pts.append((u+.53*f,v+.99*f,e+.62*f))
                if layer:
                    b=first+layer*n+j
                    d=first+layer*n+(j+1)%n
                    fs.append((b-n,d-n,d,b))
        fs.append(tuple(range(first+n-1,first-1,-1)))
        fs.append(tuple(range(len(pts)-n,len(pts))))
    mesh('Cove | exposed sandstone',pts,fs,m,smooth=True)
