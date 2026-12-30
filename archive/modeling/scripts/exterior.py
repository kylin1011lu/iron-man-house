"""Blender-native material / coastal relief study from the connected layout. No external textures."""
import sys, math, random
from pathlib import Path
import bpy
from mathutils import Vector,noise
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import ROOT,group,mesh,mat,rod,arc,strip,spline,slab,box
s=bpy.context.scene
assert bpy.app.background and Path(bpy.data.filepath).name=='Malibu_01.blend'
def get(name):return bpy.data.objects[name]
def material(name):return bpy.data.materials[name]
def rgba(rgb):return tuple(rgb)+(1.,) if len(rgb)==3 else tuple(rgb)

class Surface:
    def __init__(self,m):
        self.mat=m
        self.t=m.node_tree
        self.bs=self.t.nodes.get('Principled BSDF')
        self.pos=self.new('NewGeometry',-1480,60).outputs['Position']
    def new(self,name,x,y):
        n=self.t.nodes.new('ShaderNode'+name)
        n.location=x,y
        return n
    def set(self,n,slot,value):
        if isinstance(value,bpy.types.NodeSocket):self.t.links.new(value,n.inputs[slot])
        else:n.inputs[slot].default_value=value
    def vector(self,factors,x=-1280,y=10):
        n=self.new('VectorMath',x,y)
        n.operation='MULTIPLY'
        self.set(n,0,self.pos)
        self.set(n,1,factors)
        return n.outputs[0]
    def noise(self,scale,detail,rough,x,y,vec=None,warp=0):
        n=self.new('TexNoise',x,y)
        self.set(n,'Vector',self.pos if vec is None else vec)
        for label,value in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',warp)]:
            self.set(n,label,value)
        return n.outputs['Fac']
    def math(self,op,a,b,x,y):
        n=self.new('Math',x,y);n.operation=op
        self.set(n,0,a);self.set(n,1,b)
        return n.outputs[0]
    def ramp(self,fac,pairs,x,y):
        n=self.new('ValToRGB',x,y)
        ramp=n.color_ramp
        ramp.elements.remove(ramp.elements[1])
        for i,(p,c) in enumerate(pairs):
            o=ramp.elements.new(p) if i else ramp.elements[0]
            o.position=p;o.color=rgba(c)
        self.set(n,'Fac',fac)
        return n.outputs['Color']
    def mix(self,a,b,t,x,y,mode='MIX'):
        n=self.new('MixRGB',x,y)
        n.blend_type=mode
        self.set(n,0,t);self.set(n,1,a);self.set(n,2,b)
        return n.outputs[0]
    def color(self,c,rough=.89):
        self.set(self.bs,'Base Color',c)
        self.set(self.bs,'Roughness',rough)
    def bump(self,height,d,strength,base=None,x=-215,y=-180):
        n=self.new('Bump',x,y)
        self.set(n,'Strength',strength);self.set(n,'Distance',d)
        self.set(n,'Height',height)
        if base is not None:self.set(n,'Normal',base)
        self.set(self.bs,'Normal',n.outputs[0])
        return n.outputs[0]
    def altitude(self,x=-1180,y=805):
        n=self.new('SeparateXYZ',x,y)
        self.set(n,'Vector',self.pos)
        return n.outputs['Z']
    def remap(self,fac,bounds,x,y):
        n=self.new('MapRange',x,y)
        for k,v in enumerate([fac,*bounds]):self.set(n,k,v)
        return n.outputs[0]

def cliff():
    # Large dry sandstone beds with fractures, mineral flecks and a darker wave-cut base.
    r=Surface(material('Cliff | mass'))
    terrain=get('Headland | erosion study')
    for p in terrain.data.polygons:p.material_index=0
    a=r.noise(.265,7.8,.69,-1030,260,r.vector((1.1,1.2,.81),-1280,260),.22)
    b=r.noise(.91,5,.63,-1030,-150,r.vector((.67,.66,2.8),-1280,-170),.33)
    fine=r.noise(9.25,3,.68,-1020,-585)
    ref=r.mix(a,b,.37,-785,245)
    tint=r.ramp(ref,[(.295,(.036,.012,.006)),(.405,(.099,.034,.012)),(.49,(.348,.139,.042)),(.534,(.497,.238,.088)),(.58,(.68,.376,.176)),(.659,(.846,.645,.407))],-555,230)
    scrub=r.noise(.166,7.5,.73,-1040,694,warp=.48)
    amount=r.remap(scrub,(.446,.526,0,1),-788,680)
    dry=r.ramp(b,[(.27,(.028,.018,.007)),(.435,(.047,.037,.012)),(.54,(.077,.065,.022)),(.695,(.236,.159,.06))],-555,542)
    height=r.altitude(-1265,1120)
    ground=r.remap(height,(-36,-11,0,1),-1005,1070)
    shrub=r.math('MULTIPLY',ground,amount,-557,895)
    base=r.mix(tint,dry,shrub,-245,548)
    black=r.remap(height,(-45.9,-40.3,1,0),-822,1290)
    shore=r.mix(base,(.049,.044,.037,1),black,-235,838)
    grain=r.ramp(fine,[(.24,(.12,.10,.07)),(.56,(.8,.73,.6)),(.77,(1,1,1))],-640,-700)
    # Long lithological faults and broken outcrops cross the eroded vertical ribs.
    grade=r.noise(.098,7,.73,-1110,1730,r.vector((.61,1.25,2.12),-1360,1810),.46)
    mineral=r.ramp(grade,[(.32,(.121,.093,.071)),(.43,(.286,.24,.203)),(.494,(.855,.811,.677)),(.544,(1,.96,.88)),(.587,(.42,.355,.298)),(.675,(.196,.129,.093))],-771,1740)
    vein=r.mix(shore,mineral,.73,-344,1370,'MULTIPLY')
    r.color(r.mix(vein,grain,.52,-206,228,'MULTIPLY'))
    x=r.bump(b,.16,.774,x=-615,y=-230)
    r.bump(fine,.065,.69,x,-341,-292)
    terrain.data.update()
    # Break up triangulated erosion in the lower cliff. Never displace house or stair contacts.
    normals=[v.normal.copy() for v in terrain.data.vertices]
    for v in terrain.data.vertices:
        x,y,z=v.co
        if z>-8 or (abs(x)<14 and y>-.5) or y>11:continue
        amp=min(1,(-z-8)/4)
        d=noise.fractal(Vector((x*.72,y*.78,z*1.4)),.84,2.1,3)
        v.co+=normals[v.index]*(amp*d*.42)
    terrain.data.update()
    get('Shore outcrops').data.materials[0]=r.mat
    get('Pool stone plinth').data.materials[0]=r.mat
    # Move the mineral tint to a cooler range on the distant ridge.
    r=Surface(material('Mountains | haze'))
    a=r.noise(.057,8,.68,-1060,90,warp=.16)
    v=r.noise(.413,5,.68,-1050,-354)
    c=r.ramp(r.mix(a,v,.275,-795,119),[(.34,(.012,.031,.023)),(.445,(.035,.05,.029)),(.535,(.108,.109,.048)),(.571,(.259,.17,.08)),(.64,(.613,.46,.275))],-549,230)
    r.color(c)
    r.bump(v,.89,.64)
    cam=r.new('CameraData',-970,570).outputs['View Distance']
    haze=r.remap(cam,(151,418,.026,.35),-665,620)
    r.set(r.bs,'Emission Color',(.727,.779,.771,1));r.set(r.bs,'Emission Strength',haze)
    hills=get('Distant hills | silhouette')
    for v in hills.data.vertices:
        x,y,z=v.co
        if y>158:
            v.co.z+=min(1,(y-158)/99)*(9.85+9*math.sin(.02*x)-23*math.exp(-((x+8)/34)**2))
    hills.data.update()
    # Continue the far contour into the ocean so side views do not see the back of the mesh.
    strand=get('Western strand')
    for v in strand.data.vertices:
        x,y,z=v.co
        if z>-48:
            v.co.z+=.109*(y-60)+noise.fractal(Vector((x/19,y/15,3.3)),.72,2.1,3)*2.
    strand.data.update()
    strand.data.materials[0]=r.mat

def middle_distance():
    """Dune, vegetated shelf and near foothills. This limits the horizon behind the house."""
    group('53 / Malibu • shoreline and foothills')
    rng=random.Random(741)
    def f(x,y,u):return noise.noise(Vector((x/u,y/u,4.75)),noise_basis='PERLIN_NEW')
    def smooth(t):
        t=max(0.,min(1.,t))
        return t*t*(3-2*t)
    ridge=get('Distant hills | silhouette')
    for v in ridge.data.vertices:
        x,y,z=v.co
        bound=23+.154*abs(x+20.)+6.2*f(x,y,54)+2.7*f(x,y,17)
        if z>bound-11:
            v.co.z=bound-11+11*math.tanh((z-bound+11)/11)
    ridge.data.update()
    # Continue farther inland, blending to the existing back edge.
    def front(x):return 35+16*math.cos(x*.024)+9*math.sin(x*.041)+14*f(x,0,56)-.08*abs(x)
    def ground(x,v):
        y=front(x)+v
        return -51+smooth(v/22)*5.8+smooth((v-15)/60)*(38+8*f(x,y,66)+4*f(x,y,18)+1.2*f(x,y,4.6))+smooth((v-54)/120)*12
    sand=mat('Strand | sand',(.585,.426,.246))
    r=Surface(sand)
    a=r.noise(.22,5,.56,-911,159)
    r.color(r.ramp(a,[(.25,(.47,.304,.174)),(.695,(.797,.65,.385))],-650,142))
    r.set(r.bs,'Emission Color',(.91,.78,.67,1));r.set(r.bs,'Emission Strength',.124)
    chaparral=mat('Foothills | chaparral',(.079,.091,.028))
    r=Surface(chaparral)
    a=r.noise(.138,5,.67,-1005,140,warp=.28)
    c=r.ramp(a,[(.311,(.017,.018,.007)),(.457,(.039,.055,.019)),(.542,(.087,.096,.046)),(.573,(.229,.163,.07)),(.647,(.647,.395,.172))],-665,219)
    r.color(c)
    r.bump(r.noise(1.45,5,.58,-856,-342),.66,.49)
    r.set(r.bs,'Emission Color',(.745,.80,.86,1))
    r.set(r.bs,'Emission Strength',.08)
    vs=[];fs=[]
    for j in range(87):
        for i in range(291):
            x=(i-145)*2.47;v=j*2.34
            y=front(x)+v;z=ground(x,v)
            vs.append((x,y,z))
            if i and j:
                k=len(vs)-1
                fs.append((k-292,k-291,k,k-1))
    land=mesh('Low hills | strand',vs,fs,chaparral,smooth=True)
    land.data.materials.append(sand)
    for p in land.data.polygons:
        if p.center.z<-42.8:p.material_index=1
    get('Western strand').hide_render=True
    get('Western strand').hide_viewport=True
    # One continuous headland behind the approach. A walled grade closes the surveyed mesh.
    groundmesh=get('Headland | erosion study').data
    for v in groundmesh.vertices:
        x,y,z=v.co
        if y>69:v.co.z-=smooth((y-69)/21)*18
    groundmesh.update()
    # Trees read as a dark line at the foot of the hills. Batch distant crowns by material.
    dark=mat('Far oak | shade',(.046,.064,.027))
    haze=Surface(dark)
    haze.color(haze.ramp(haze.noise(.664,5,.582,-1116,130),[(.303,(.009,.013,.006)),(.493,(.023,.031,.015)),(.622,(.053,.057,.021)),(.75,(.118,.089,.056))],-690,228))
    haze.set(haze.bs,'Emission Color',(.661,.73,.87,1))
    haze.set(haze.bs,'Emission Strength',.059)
    haze.bump(haze.noise(2.83,4,.66,-875,-288),.6,.654)
    vs=[];fs=[]
    for j in range(5100):
        x=rng.uniform(-208,208)
        d=rng.uniform(43,122)
        y=front(x)+d
        if y<72 and abs(x)<72:continue
        z=ground(x,d)-.84
        r=rng.uniform(1.2,3.59)
        ht=rng.uniform(.95,1.62)*r
        for b in range(4):
            for i in range(7):
                a=math.tau*(i+.3*b)/7
                distance=(.78,1.,.98,.52)[b]*r*rng.uniform(.53,1.46)
                vs.append((x+distance*math.cos(a),y+distance*math.sin(a),z+ht*(b/3+rng.uniform(-.154,.156))))
                if b:
                    k=len(vs)-1;u=k+1 if i!=6 else k-6
                    fs.append((k-7,u-7,u,k))
        k=len(vs);fs.append(tuple(range(k-7,k)))
    mesh('Backshore | crowns',vs,fs,dark,smooth=True)
    # Scattered, low sunlit terraces beyond the property to establish distance.
    ochre=mat('Terraces | stucco',(.615,.478,.315))
    sienna=mat('Terraces | tile',(.287,.095,.057))
    for k in range(21):
        x=rng.choice([-1,1])*rng.uniform(83,218)
        d=rng.uniform(65,117);y=front(x)+d
        z=ground(x,d)+.16;w=rng.uniform(6,12.5);a=rng.uniform(-.37,.34)
        box('Backshore | terrace',(x,y,z),(w,7.3,5.48),ochre,rot=a)
        for k in (-1,0,1):
            along=k*w*.278
            box('Backshore | window',(x+along*math.cos(a)+3.664*math.sin(a),y+along*math.sin(a)-3.664*math.cos(a),z+1.34),(w*.19,.12,1.41),dark,rot=a)
        box('Backshore | cap',(x,y,z+2.79),(w+.68,7.85,.41),sienna,rot=a)
    # Expose broad blue water beneath the wind ripples rather than reflecting only the ridge.
    r=Surface(material('Sea | datum'))
    r.set(r.bs,'Emission Color',(.009,.119,.124,1))
    r.set(r.bs,'Emission Strength',.16)
    r.set(r.bs,'Roughness',.275)
    terrain=get('Headland | erosion study')
    # Flare the central toe and vary the height of the wave-cut shelf.
    for v in terrain.data.vertices:
        x,y,z=v.co
        if z<-11 and y<25:
            t=smooth((-z-11)/31)
            # Vary both the profile and the shoreline in world space.
            lobes=4.52*f(x*.54,z,15)+2.54*f(x*.94,z,5.8)+1.36*f(x,z,2.6)
            edge=2.8*math.sin(z*.279+.403*math.sin(x*.135)+.39*f(x,z,4))
            v.co.y-=t*(6.16+3.65*math.sin(.084*x)+f(x,z,8))+min(1,(-z-11)*.2)*(.65*edge+lobes)
            v.co.z+=min(1,(-z-11)*.2)*(2.2*f(x,y,13)+.91*f(x,z,3.4))
            v.co.x+=t*x*.145
    terrain.data.update()


    # Re-seat the wave-washed boulders along the expanded toe of the headland.
    rocks=get('Shore outcrops').data
    for i in range(0,len(rocks.vertices),54):
        block=[rocks.vertices[j] for j in range(i,i+54)]
        c=sum((v.co for v in block),Vector())/54
        x,y,z=c
        if y>=25:continue
        lobes=4.52*f(x*.54,z,15)+2.54*f(x*.94,z,5.8)+1.36*f(x,z,2.6)
        edge=2.8*math.sin(z*.279+.403*math.sin(x*.135)+.39*f(x,z,4))
        delta=Vector((x*.145,-9.2-3.65*math.sin(.084*x)-f(x,z,8)-.65*edge-lobes,-48.72-z+rng.uniform(-.56,.66)))
        for v in block:v.co+=delta
    rocks.update()

def water():
    r=Surface(material('Sea | datum'))
    wind=r.vector((.53,1.86,1))
    a=r.noise(.59,6,.62,-1015,68,wind,.15)
    b=r.noise(5.2,3,.52,-1015,-390,wind,.17)
    w=r.noise(.037,5,.65,-1008,515)
    c=r.ramp(w,[(.20,(.004,.029,.041)),(.52,(.008,.112,.132)),(.71,(.026,.26,.251))],-610,499)
    r.color(c,.167)
    r.set(r.bs,'IOR',1.335)
    r.set(r.bs,'Metallic',.085)
    r.bump(b,.018,.36,r.bump(a,.115,.5,x=-643,y=-82))
    # Shore spray follows the actual sea-level intersection of the headland mesh.
    vs=[];fs=[]
    ground=get('Headland | erosion study').data
    for p in ground.polygons:
        if abs(p.center.z+48)>5.5:continue
        q=[ground.vertices[j].co for j in p.vertices]
        section=[v.lerp(w,(-48-v.z)/(w.z-v.z)) for v,w in zip(q,q[1:]+q[:1]) if (v.z<-48)!=(w.z<-48)]
        if len(section)!=2:continue
        d=Vector((p.normal.x,p.normal.y,0))
        d.normalize()
        for v in section:
            k=len(vs)
            n=noise.noise(v*.87)
            heading=Vector((0,-1,0))
            if abs(v.x)>90:heading.x=v.x/46
            direction=(.72*heading.normalized()+.28*d).normalized()
            for j in range(4):
                pt=v+direction*((j*.76-.28)*(1+n*.9))
                pt.z=-47.948+.019*math.sin(v.x*2+j)
                vs.append(tuple(pt))
        for j in range(3):fs.append((k-4+j,k-3+j,k+1+j,k+j))
    if fs:
        foam=mat('Foam | wave edge',(.79,.95,.88),.72,transparent=.25)
        u=Surface(foam)
        a=u.noise(1.66,4,.62,-1015,72,warp=.42)
        m=u.remap(a,(.398,.591,0,1),-675,76)
        u.set(next(n for n in u.t.nodes if n.type=='MIX_SHADER'),0,m)
        mesh('Surf | break line',vs,fs,foam,smooth=True)
    r=Surface(material('Pool | mass'))
    r.color((.041,.327,.366,1),.093)
    r.bump(r.noise(3.25,4,.51,-795,160,r.vector((.65,1.27,1)),.22),.019,.34)

def building():
    for label,fac in [('Ivory | roof',1),('Warm white | concrete',.83)]:
        r=Surface(material(label))
        v=r.noise(2.89,5,.55,-974,140)
        c=r.ramp(v,[(.205,(.724*fac,.663*fac,.596*fac)),(.67,(.935*fac,.911*fac,.848*fac))],-687,180)
        r.color(c,.445)
        r.bump(r.noise(108,2,.47,-831,-315),.0019,.21)
    # Neutral, dark architectural glass. The proxy transmission is preserved for the first interior pass.
    r=Surface(material('Outer glass | preview'))
    r.color((.025,.025,.018,1),.104)
    r.set(r.bs,'Metallic',.36)
    f=next(n for n in r.t.nodes if n.type=='MATH')
    f.inputs[1].default_value=.78;f.inputs[2].default_value=.101
    # A tapered architectural spine, continuous from the crest down to the lounge eave.
    stone=material('Ivory | roof')
    al=material('Brushed aluminium')
    glass=material('Outer glass | preview')
    group('34 / Seaward eaves and expansion joints')
    line=spline([(-13.69,-2.69),(-11.4,-1.42),(-5.22,.8),(.6,2.52),(5.7,6.54),(7.6,9.6),(7.9,13.5),(7.91,17.6)],9,False)
    low=[];high=[]
    for j,(x,y) in enumerate(line):
        t=j/(len(line)-1)
        z=3.65+4.68*t**1.07+.44*max(0,2*t-1)
        low.append((x,y,z-.246));high.append((x,y,z+.21+.56*t*t))
    n=len(line)
    sp=mesh('Lifted eave | leading edge',low+high,[(k,k+1,k+n+1,k+n) for k in range(n-1)],stone)
    sp.modifiers.new('Profile depth','SOLIDIFY').thickness=.38
    from studio import bevel
    bevel(sp,.048)
    rod('Eave | bottom reveal',low,.033,al)
    for name in ['West crescent | roof','East roof | perimeter','Guest terrace','Lounge | swept canopy','01 | Main continuous slab']:
        o=get(name)
        # Follow actual perimeter edges along lower faces. Avoid tracing triangulation and interior openings.
        edges={}
        for face in o.data.polygons:
            if len(face.vertices)!=4 or abs(face.normal.z)>.61:continue
            vs=[o.data.vertices[j].co for j in face.vertices]
            lo=sorted(vs,key=lambda v:v.z)[:2]
            if (lo[0]-lo[1]).length>3 or abs(lo[0].z-lo[1].z)>.26:continue
            p,q=[tuple(v+Vector((0,0,.067))) for v in lo]
            edges.setdefault(p,[]).append(q);edges.setdefault(q,[]).append(p)
        while edges:
            path=[next(iter(edges))]
            while path[-1] in edges:
                p=path[-1];q=edges[p].pop()
                edges[q].remove(p)
                for v in (p,q):
                    if not edges[v]:del edges[v]
                path.append(q)
            if len(path)>4:rod('Edge shadow | '+name,path,.018,al)
    # The broad, unlit band above the living room runs behind the crest.
    profile=spline([(-17.,12.8),(-10.9,11.4),(-4.5,11),(1.5,11.52),(6.9,13.1)],12,False)
    strip('Upper brow | curved band',profile,4.21,4.74,stone,.215,.046)
    rod('Upper brow | reveal',[(x,y,4.24) for x,y in profile],.026,al)

    # A curved fascia around the east drum, standing outside the driving envelope.
    band=arc(21,25,4.35,37,304,66,6.04)
    strip('East | core',band,-.76,4.36,material('Travertine | mass'),.28,.065)
    for z in [.17,3.52,3.74]:
        rod('East | collar',[(x,y,z) for x,y in band],.068,al)
    tip=spline([(27.7,17.48),(32.56,18.46),(34.72,20.54),(34.12,26.15),(33.62,27.5)],10,False)
    strip('East | tapered haunch',[(x-1.22,y) for x,y in tip],-2.04,4.27,material('Warm white | concrete'),.38,.039,top=tip)
    # Turn the crest into a broad sloping roof return. Keep the oculus open below it.
    verts=[];fs=[]
    for j,(x,y,z) in enumerate(low):
        t=j/(len(low)-1)
        w=min(1,t*6,(1-t)*5)
        other=(x-w*(1.27+1.76*t),y+w*(2.82+1.43*t),max(4.55,z+.41)-.11*w)
        verts.extend([(x,y,high[j][2]-.033),other])
        if j:
            k=2*j
            fs.append((k-2,k,k+1,k-1))
    ro=mesh('Raised canopy | return',verts,fs,stone,smooth=True)
    ro.modifiers.new('Roof thickness','SOLIDIFY').thickness=.15
    bevel(ro,.032)
    # Dark clerestory glazing beneath the inner return.
    w=[(x,y,z) for x,y,z in low if z>4.72 and y<13.2]
    verts=[(x,y,h) for x,y,z in w for h in (4.48,z+.015)]
    mesh('Raised canopy | clerestory',verts,[(i,i+2,i+3,i+1) for i in range(0,len(verts)-2,2)],glass)
    for x,y,z in w[::5]:rod('Clerestory | jamb',[(x,y,4.49),(x,y,z)],.031,al)
    # Pool capping, terrace inset details and tapered supports beneath the sea deck.
    pool=next(o for o in s.objects if o.name=='Pool datum')
    rim=[(v.co.x,v.co.y,-.574) for v in pool.data.vertices if v.co.z>-.15]
    rod('Pool | overflow channel',rim,.046,al,True)
    for i in range(6):
        ob=get('Buttress.%02d'%(i+1))
        vv=ob.data.vertices
        for j in range(17):
            u=j/16
            for q in [0,1,2,3]:
                v=vv[4*j+q]
                v.co.x+=(-1 if q in [0,3] else 1)*(.12*(1-u)+.30*math.exp(-13*u))
        ob.data.update()


def daylight():
    s.render.engine='CYCLES'
    s.view_settings.look='AgX - High Contrast'
    s.view_settings.exposure=.28
    sun=get('Sun.WEST')
    sun.data.energy=5.21;sun.data.angle=.033
    sun.data.color=(1.,.804,.58)
    sun.rotation_euler=Vector((.92,.94,-.93)).to_track_quat('-Z','Y').to_euler()
    t=s.world.node_tree
    bg=next(n for n in t.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=(.712,.803,1.,1)
    bg.inputs['Strength'].default_value= .486
    # Separate the illuminant from the visible atmospheric horizon.
    path=t.nodes.new('ShaderNodeLightPath');path.location=(-455,440)
    mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-235,332)
    mix.inputs[1].default_value=(.712,.803,1.,1)
    mix.inputs[2].default_value=(3.25,2.98,2.64,1)
    t.links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
    t.links.new(mix.outputs[0],bg.inputs[0])
    s.cycles.samples=48

def pullback():
    # Interpolate the three recovered camera poses at their actual source timestamps.
    # Use a quadratic through each pose. Optical zoom is fitted as well.
    from mathutils import Euler
    import json
    film={o['id']:o for o in json.loads((ROOT/'references/index.json').read_text())['frames']}
    names=['EXT_NEAR','EXT_PULLBACK','F003']
    times=[(film[n]['pts_ms']-film[names[0]]['pts_ms'])/1000 for n in names]
    anchors=[get(n) for n in names]
    cam=anchors[0].copy()
    cam.data=anchors[0].data.copy()
    cam.name='SEA_PULLBACK'
    cam.data.name=cam.name
    for plate in list(cam.data.background_images):cam.data.background_images.remove(plate)
    if 'reference' in cam:del cam['reference']
    bpy.data.collections['00 / Cameras • film references'].objects.link(cam)
    end=1+round(times[-1]*s.render.fps/s.render.fps_base)
    cam['end_frame']=end
    cam['route']='Fitted near, intermediate and far poses. Interpolated lens and pose with residual shift tracked from the film.'
    shifts=json.loads((ROOT/'reports/lens_shift.json').read_text())['shift_xy']
    assert len(shifts)==end
    for frame in range(1,end+1):
        t=times[-1]*(frame-1)/(end-1)
        factors=[]
        for i,x in enumerate(times):
            a,b=[v for k,v in enumerate(times) if k!=i]
            factors.append((t-a)*(t-b)/((x-a)*(x-b)))
        cam.location=sum((k*o.location for k,o in zip(factors,anchors)),Vector())
        cam.rotation_euler=Euler(tuple(sum(k*o.rotation_euler[j] for k,o in zip(factors,anchors)) for j in range(3)))
        cam.data.lens=sum(k*o.data.lens for k,o in zip(factors,anchors))
        for key in ('location','rotation_euler'):cam.keyframe_insert(data_path=key,frame=frame)
        cam.data.shift_x,cam.data.shift_y=shifts[frame-1]
        for key in ('lens','shift_x','shift_y'):cam.data.keyframe_insert(data_path=key,frame=frame)
    s.timeline_markers.new(cam.name+' end',frame=end)
    print('SEA_PULLBACK',end,'frames')

group('52 / Pacific • shore study')
cliff()
middle_distance()
water()
building()
daylight()
pullback()
import planting
planting.build()
s['Stage']='02 / Early exterior material study. Layout 01. Inland +Y. All shaders and meshes editable.'
s.name='Malibu • coastal light 02'
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//../previews/coast/'
s.frame_set(1)
s.camera=get('EXT_NEAR')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/Malibu_02.blend'),compress=True,relative_remap=False)
