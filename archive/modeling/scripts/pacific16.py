"""West coast daylight, submerged shelf, sea drift and coastal breeze."""
import bpy,sys
import numpy as np
from mathutils import Vector
from math import sin,cos,tau
from random import Random
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import group,mesh,link,mat


def new(tree,kind,xy):
    n=tree.nodes.new('ShaderNode'+kind)
    n.location=xy
    return n


def fog_and_sky(s):
    # Preserve daylight for diffuse transport. Let sky seen through two
    # refracting interfaces use the marine horizon, as direct views do.
    w=s.world.node_tree
    path=next(n for n in w.nodes if n.type=='LIGHT_PATH')
    mix=next(n for n in w.nodes if n.type=='MIX_RGB')
    see=new(w,'Math',(-620,680));see.operation='MAXIMUM'
    w.links.new(path.outputs['Is Camera Ray'],see.inputs[0])
    w.links.new(path.outputs['Is Transmission Ray'],see.inputs[1])
    w.links.new(see.outputs[0],mix.inputs[0])
    normal=new(w,'TexCoord',(-1270,0))
    xyz=new(w,'SeparateXYZ',(-1070,0))
    w.links.new(normal.outputs['Generated'],xyz.inputs[0])
    z=new(w,'Math',(-850,0));z.operation='ABSOLUTE'
    w.links.new(xyz.outputs['Z'],z.inputs[0])
    sky=new(w,'ValToRGB',(-560,0))
    for ele,t,col in zip(sky.color_ramp.elements,(.0,.37),((3.78,3.87,3.86,1),(.61,1.38,2.53,1))):
        ele.position=t
        ele.color=col
    sky.color_ramp.elements.new(.095).color=(2.43,3.19,3.71,1.)
    w.links.new(z.outputs[0],sky.inputs[0])
    w.links.new(sky.outputs[0],mix.inputs[2])

    # Keep the surf datum and the world-space normal map in metres.
    sea=s.objects['Pacific datum']
    sea.scale.xy=(10.,10.)
    for o in s.objects:
        if o.type=='CAMERA':o.data.clip_end=max(o.data.clip_end,12000)
        if o.type=='LIGHT' and o.name.startswith(('Bounce','West suite | Morning bounce')):
            o.visible_glossy=False
            o.visible_transmission=False
    t=sea.active_material.node_tree
    position=next(n for n in t.nodes if n.type=='NEW_GEOMETRY' and n.outputs['Position'].is_linked)
    dist=new(t,'VectorMath',(110,780));dist.operation='LENGTH'
    t.links.new(position.outputs['Position'],dist.inputs[0])
    mask=new(t,'MapRange',(310,780))
    mask.inputs[1].default_value=220
    mask.inputs[2].default_value=5250
    t.links.new(dist.outputs['Value'],mask.inputs[0])
    col=new(t,'ValToRGB',(490,720))
    col.color_ramp.elements[0].color=(.096,.27,.34,1.)
    col.color_ramp.elements[1].color=(1.31,1.62,1.76,1.)
    t.links.new(mask.outputs[0],col.inputs[0])
    a=new(t,'Emission',(800,680));a.name='Marine layer'
    t.links.new(col.outputs[0],a.inputs[0])
    bs=t.nodes['Principled BSDF']
    out=t.nodes['Material Output']
    fog=new(t,'MixShader',(1000,250))
    t.links.new(mask.outputs[0],fog.inputs[0])
    t.links.new(bs.outputs[0],fog.inputs[1])
    t.links.new(a.outputs[0],fog.inputs[2])
    out.location=(1260,240)
    t.links.new(fog.outputs[0],out.inputs[0])


def current(material,frequency,speed):
    # Advect the two ripple normals in different directions. Static world-space
    # tint avoids moving large patches of water under the building.
    t=bpy.data.materials[material].node_tree
    for n in list(t.nodes):
        if n.type!='TEX_NOISE' or n.inputs['Scale'].default_value<frequency:continue
        src=n.inputs['Vector'].links[0]
        ad=new(t,'VectorMath',(n.location.x-235,n.location.y-70));ad.operation='ADD'
        t.links.new(src.from_socket,ad.inputs[0]);t.links.new(ad.outputs[0],n.inputs[0])
        dy=speed/(1+.17*n.inputs['Scale'].default_value)
        for f in (1,801):
            v=(f-1)/24*dy
            ad.inputs[1].default_value=(v*(.32 if n.inputs['Scale'].default_value>2 else -.17),-v,0)
            ad.inputs[1].keyframe_insert(data_path='default_value',frame=f)
    if t.animation_data:
        for layer in t.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for point in fc.keyframe_points:point.interpolation='LINEAR'


def breeze(s):
    o=s.objects['Dume • palm crowns']
    tips=np.array([list(p.matrix_world@p.data.splines[0].points[-1].co.xyz)
                   for p in s.objects if p.name.startswith('Palm | bole')])
    q=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',q)
    q=q.reshape(-1,3)
    dist=np.linalg.norm(q[:,None,:]-tips[None,:,:],axis=2)
    origin=dist.argmin(axis=1)
    delta=q-tips[origin]
    strength=np.minimum(dist.min(axis=1)/3.45,1.)**1.7
    phase=.68*delta[:,0]+.41*delta[:,1]+origin*1.99
    o.shape_key_add(name='Rooted crowns')
    for k,(interval,angle) in enumerate([(98,0),(63,1.87),(41,3.92)]):
        key=o.shape_key_add(name='Coastal breeze %d'%(k+1))
        f=phase*(.6+k*.35)+angle
        drag=strength*(.10-.022*k)
        xyz=np.column_stack((np.cos(f),.6*np.sin(f),.52*np.sin(f+.8)))
        key.data.foreach_set('co',np.ascontiguousarray(q+drag[:,None]*xyz,dtype='f').ravel())
        key.slider_min=-1.
        for i in range(0,821,4):
            key.value=sin(tau*i/interval+angle)*(.69+.28*sin(i*.038+angle))
            key.keyframe_insert(data_path='value',frame=i+1)
    # Add slight variations to the wetted width of the existing surf strips.
    foam=s.objects['Surf | break line']
    foam.shape_key_add(name='Waterline')
    for i,period in enumerate((86.,121.)):
        wave=foam.shape_key_add(name='Swash %d'%(i+1))
        for j,point in enumerate(wave.data):
            x,y,z=point.co
            d=.5+.45*sin(.38*x+.15*y+i*2.81)
            point.co.y-=d*(j%4)/3*(.74 if not i else .49)
            point.co.z+=.04*d
        for f in range(1,830,6):
            wave.value=.5+.48*sin(f*tau/period+i)
            wave.keyframe_insert(data_path='value',frame=f)


def strata(s):
    t=bpy.data.materials['Cliff | mass'].node_tree
    # Vary exposed bed thickness, break up the vertical channels and keep
    # the existing contact geometry under the piers and planted ledges.
    t.nodes['Vector Math.002'].inputs[1].default_value=(.55,.98,2.84)
    t.nodes['Noise Texture.001'].inputs['Distortion'].default_value=.59
    t.nodes['Mix (Legacy).003'].inputs[0].default_value=.48
    t.nodes['Map Range.001'].inputs[1].default_value=-40.
    t.nodes['Map Range.001'].inputs[2].default_value=-3.
    for ele,color in zip(t.nodes['Color Ramp'].color_ramp.elements,
                         [(.083,.036,.014),(.21,.081,.021),(.401,.161,.047),
                          (.517,.242,.079),(.69,.404,.162),(.837,.664,.403)]):
        ele.color=(*color,1.)
    for ele,color in zip(t.nodes['Color Ramp.001'].color_ramp.elements,
                         [(.019,.022,.004),(.049,.051,.012),(.117,.091,.019),(.321,.195,.044)]):
        ele.color=(*color,1.)
    # Sunlit far trees are behind the dunes, in heavier marine haze.
    for m in s.objects['Dume IV | layered oak crowns'].data.materials:
        shader=m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Strength'].default_value*=2.13
        shader.inputs['Emission Color'].default_value=(.616,.684,.652,1.)
    # Rough sandstone ledges with a flatter crown and a broken overhang.
    land=s.objects['Headland | erosion study']
    rng=Random(162)
    pts=[];faces=[]
    def ledge(center,rx,ry,h):
        x,y,z=center
        start=len(pts)
        sides=8
        angle=rng.uniform(0,tau)
        cut=rng.uniform(-.27,.26)
        corners=[rng.uniform(.79,1.21) for i in range(sides)]
        for level,(dz,r) in enumerate([(-.94,.58),(-.32,.95),(.49,1.),(.93,.66)]):
            for i in range(sides):
                theta=angle+i*tau/sides+rng.uniform(-.09,.09)
                ax=r*corners[i]*cos(theta)
                ay=r*corners[i]*sin(theta)
                pts.append((x+rx*(ax+cut*dz),y+ry*ay,z+h*(dz+cut*ax+rng.uniform(-.14,.14))))
                if level:
                    j=start+level*sides+i;k=start+level*sides+(i+1)%sides
                    faces.append((j-sides,k-sides,k,j))
        faces.extend([tuple(range(start+7,start-1,-1)),tuple(range(start+24,start+32))])
    for idx in range(560):
        x=rng.uniform(-98,91)
        z=rng.uniform(-47.5,-13.5)
        ok,q,n,_=land.ray_cast((x,-125,z),(0,1,0),distance=140)
        if not ok or q.y>-3 or n.y>-.18:continue
        radius=rng.uniform(.55,2.2)
        if z<-39:radius*=1.4
        for _ in range(rng.randrange(3,7)):
            size=radius*rng.uniform(.23,.82)
            offset=rng.uniform(-1.5,1.5)*radius
            dz=offset*.14+rng.uniform(-.42,.42)*radius
            ok,p,n,_=land.ray_cast((x+offset,-125,z+dz),(0,1,0),distance=128)
            if not ok or abs(q.y-p.y)>2.6 or p.y>-3:continue
            ledge(p-.24*size*n,size,size*rng.uniform(.66,1.23),size*rng.uniform(.44,.87))
    mesh('Dume | fractured bedding',pts,faces,bpy.data.materials['Cliff | mass'])


def headland(s):
    """Broaden the shoulders seen in the last third of SEA_PULLBACK.
    Apply a common world-space field to the scrub, rocks and the tidal line.
    No changes inside the house or below the six buttresses.
    """
    def smooth(x):
        k=np.clip(x,0,1)
        return k*k*(3-2*k)
    def reshape(verts,ridge):
        values=np.empty(3*len(verts),dtype=np.float32)
        verts.foreach_get('co',values)
        x,y,z=values.reshape(-1,3).T
        if ridge:
            z+=smooth((y-144)/125)*(-2-6*smooth((x+4)/99)+3*smooth((-x-60)/90))
        else:
            extent=np.abs(x)
            coast=smooth((extent-42)/36)*smooth((76-y)/53)
            toe=smooth((-z-12)/26)
            # A low, dry promontory at camera left and a long shoulder to the right.
            lift=np.where(x>0,-2.,5.+8.5*smooth((extent-81)/23))
            uplift=coast*lift*smooth((-z-2)/13)*smooth((z+48)/22)
            apron=smooth((-y-2)/12)*smooth((z+47)/18)*smooth((-z-10)/10)
            z+=uplift+apron*(2.6+1.9*np.sin(.092*x+.04*y))
            x+=np.sign(x)*coast*(np.where(x>0,22.,20.)-6*toe)
            y+=toe*(3.5+1.6*np.cos(.071*x))*smooth((38-y)/35)
            # The shelf crosses the face about 22 metres below the sill.
            shelf=smooth((-z-11)/9)*smooth((z+33)/9)*smooth((-y-1.6)/10)
            y-=shelf*(4.25+1.65*np.sin(.118*x))*smooth((82-extent)/32)
        verts.foreach_set('co',values)
    for key in ['Headland | erosion study','Shore outcrops','Coastal scrub',
                'Dume • coastal chaparral','Dume IV | salt scrub and sage',
                'Dume | fractured bedding','Surf | break line','Distant hills | silhouette']:
        ob=s.objects[key]
        assert ob.matrix_world.is_identity
        reshape(ob.data.vertices,key.startswith('Distant hills'))
        if ob.data.shape_keys:
            for block in ob.data.shape_keys.key_blocks:reshape(block.data,False)
        ob.data.update()
    # Dry ochre on the exposed face with more reflected light in recesses.
    cliff=bpy.data.materials['Cliff | mass'].node_tree
    bs=cliff.nodes['Principled BSDF']
    # Lift occluded rock ledges, retaining contact shade at the waterline.
    cliff.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.305
    cliff.nodes['Map Range.001'].inputs[1].default_value=-30.
    cliff.nodes['Map Range.001'].inputs[2].default_value=-7.
    cliff.nodes['Mix (Legacy).003'].inputs[0].default_value=.48
    cliff.nodes['Vector Math.002'].inputs[1].default_value=(.562,.934,4.35)
    cliff.nodes['Color Ramp.003'].color_ramp.elements[2].position=.481
    cliff.nodes['Noise Texture.002'].inputs['Scale'].default_value=6.12
    cliff.nodes['Noise Texture.001'].inputs['Scale'].default_value=1.67
    cliff.nodes['Noise Texture'].inputs['Scale'].default_value=.465
    cliff.nodes['Color Ramp.002'].color_ramp.elements[0].position=.383
    cliff.nodes['Color Ramp.002'].color_ramp.elements[1].position=.539
    for e,color in zip(cliff.nodes['Color Ramp'].color_ramp.elements,
                       [(.077,.038,.015),(.178,.075,.026),(.343,.144,.041),
                        (.467,.202,.063),(.622,.34,.147),(.861,.685,.426)]):
        e.color=(*color,1.)
    for key in ['Dume IV | salt scrub and sage','Dume • coastal chaparral','Coastal scrub']:
        for m in s.objects[key].data.materials:
            n=m.node_tree.nodes.get('Principled BSDF')
            if n is None:continue
            n.inputs['Emission Strength'].default_value=.053
            n.inputs['Emission Color'].default_value=(.263,.203,.097,1.)
    for ob in s.objects:
        if ob.name.startswith('Backshore | ') and ob.name!='Backshore | crowns':
            ob.location.z+=-5. if ob.location.x<0 else 2.
    water=bpy.data.materials['Sea | datum'].node_tree
    water.nodes['Bump'].inputs['Strength'].default_value=.82
    water.nodes['Bump.001'].inputs['Strength'].default_value=.69
    for e,color in zip(water.nodes['Color Ramp'].color_ramp.elements,
                       [(.009,.029,.034),(.019,.071,.076),(.037,.165,.166)]):
        e.color=(*color,1.)
    foam=bpy.data.materials['Foam | wave edge'].node_tree
    foam.nodes['Map Range'].inputs[1].default_value=.47
    foam.nodes['Map Range'].inputs[2].default_value=.736
    bpy.context.view_layer.update()


def apply():
    s=bpy.context.scene
    group('55 / Pacific • sandstone and spray')
    fog_and_sky(s)
    strata(s)
    current('Sea | datum',.1,.62)
    current('Foam | wave edge',.3,.27)
    current('Pool | mass',.5,.041)
    breeze(s)
    headland(s)
    cam=link(bpy.data.objects.new('COAST_16',bpy.data.cameras.new('COAST_16')))
    cam.location=(143.8,-246.,-8.)
    cam.data.lens=53.6
    cam.rotation_euler=(Vector((-23.85,3,-19.4))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=12000
    s.frame_set(1)
    bpy.context.view_layer.update()
