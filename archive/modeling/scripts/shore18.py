"""18 / Pacific bluff, upper shore and Santa Monica foothills. Metres, sea at -48."""
from math import sin,cos,tau,exp,sqrt
from random import Random
import numpy as np
from mathutils import Vector,noise
import bpy
from studio import group,mesh,mat
from shore17 import bend,ease

COL='58 / Dume • dunes and tidal fans'

def ramp(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)

def fb(x,y,z=2.,k=4):
    return noise.fractal((x,y,z),.7,2.,k,noise_basis='PERLIN_NEW')

def shore(x):
    return float(np.interp(x,[80,129,170,245,424,693,850,1340,2100,3300,5640,8380],
          [16,9,61,183,369,585,691,946,1410,2060,2640,2910]))+3.8*sin(.029*x)+2*sin(.101*x)

def width(x):
    return 31+.101*x+8*sin(.019*x)+12*sin(.0081*x)

def ground(x,d):
    # d starts at the high-water mark, positive inland. Cross-shore terraces
    # recede in overlapping folds with wide, gentler relief at the coast.
    w=width(x)
    h=-47.7+min(1,d/w)*(1.7+.0094*x)
    if d>w:
        k=d-w
        y=shore(x)+d
        f=fb(x*.003,y*.0035,3.78,5)
        g=fb(x*.011,y*.012,5.32,4)
        h+=ramp(k/84)*(15+7*g+8*f)+k*(.091+.111*ramp(k/1250))
        h+=ramp(k/370)*(43*f+20*sin(x*.004+.0014*y)+12*g)
        h+=ramp(k/843)*(118*fb(x*.0011,y*.00116,12,4)+80*sin(x*.0024-.0016*y))
        h+=ramp((x-1810)/3790)*k*.458
        h=max(h,-46+min(22,k*.039))
        h=-58+(h+58)*ramp((x*1.48-y+119)/(.52*x))
        h=min(h,-45+.157*x)
    h=-58+(h+58)*ramp((x-90)/91)
    return h

def terrace(s):
    # Undo the old sharp ramp into the sea on the western flank.
    def west(x,y,z):
        k=ease((-x-91)/112)*ease((-x-.75*y+138)/130)
        z+=k*(np.minimum(z,-56)-z)
    bend(s.objects['Distant hills | silhouette'],west)
    # Retire only the old strand and its narrow white shore lines.
    for name in ['Cove | Point Dume strand','Cove | swash fronts']:
        ob=s.objects[name]
        ob.hide_render=ob.hide_viewport=True
    sand=bpy.data.materials['Cove | bleached sand']
    cliff=bpy.data.materials['Cove | marine terrace']
    surf=bpy.data.materials['Foam | wave edge']
    # One continuous coast from the west cape to the outer range.
    pts=[];fs=[];ids=[]
    dists=np.geomspace(96,8380,526)
    for i,x in enumerate(dists):
        w=width(x)
        y0=shore(x)
        rows=[-14.,-2.,0.,.89,.21*w,.54*w,.78*w,w]+[float(k)for k in np.geomspace(3,4380,84)+w]
        n=len(rows)
        for j,d in enumerate(rows):
            z=ground(x,d) if d>0 else -48.03+d*.29
            z=-60+(z+60)*ramp((8380-x)/630)*ramp((4380+w-d)/610)
            y=y0+d
            pts.append((-x,y,z))
            if i*j:
                k=i*n+j
                fs.append((k-n-1,k-1,k,k-n))
                ids.append(2 if j==3 else 0 if j<=7 else 1)
    ob=mesh('Dume V | coastal ranges',pts,fs,sand,smooth=True)
    ob.data.materials.append(cliff);ob.data.materials.append(surf)
    ob.data.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    # Water advancing in parallel broken bands. Each line has its own taper.
    pts=[];fs=[]
    for a in range(6):
        for i,x in enumerate(dists):
            y=shore(x)-(2.1+6.2*a)*(1+.0011*x)+sin(x*.018-a*.8)*4+1.9*sin(x*.067)
            w=(.3+max(0,sin(.027*x+.76*a))*1.65)*(1+.0015*x)
            k=len(pts)
            pts.extend([(-x,y,-47.88+a*.014),(-x,y+w,-47.88+a*.014)])
            if x>202 and i and sin(x*.042+a*.6)>-.4:fs.append((k-2,k-1,k+1,k))
    mesh('Dume V | swash',pts,fs,surf)
    # Distant slopes are softened by salt haze. Their geometry stays textured.
    t=cliff.node_tree.nodes
    t['Map Range'].inputs[1].default_value=650
    t['Map Range'].inputs[2].default_value=5300
    t['Map Range'].inputs[3].default_value=.031
    t['Map Range'].inputs[4].default_value=.38
    t['Principled BSDF'].inputs['Emission Color'].default_value=(.741,.892,.604,1.)
    t['Noise Texture'].inputs['Scale'].default_value=.0072
    t['Noise Texture.001'].inputs['Scale'].default_value=.038
    t['Bump'].inputs['Distance'].default_value=1.2
    for v,c in zip(t['Color Ramp'].color_ramp.elements,[(.005,.008,.001),(.012,.023,.008),(.048,.064,.017),(.128,.124,.033),(.415,.312,.164)]):
        v.color=(*c,1.)
    t=bpy.data.materials['Dume IV | sage ridgeline'].node_tree.nodes
    t['Map Range'].inputs[2].default_value=583.
    t['Map Range'].inputs[4].default_value=.398
    t['Principled BSDF'].inputs['Emission Color'].default_value=(.709,.821,.802,1.)
    t['Noise Texture'].inputs['Scale'].default_value=.088
    t['Bump'].inputs['Distance'].default_value=.184
    for v,c in zip(t['Color Ramp'].color_ramp.elements,[(.009,.014,.004),(.019,.031,.008),(.052,.073,.015),(.17,.145,.043),(.481,.369,.214)]):
        v.color=(*c,1.)
    t=bpy.data.materials['Cove | bleached sand'].node_tree.nodes
    t['Principled BSDF'].inputs['Emission Strength'].default_value=.295

def water(s):
    n=bpy.data.materials['Sea | datum'].node_tree.nodes
    n['Map Range'].inputs[1].default_value=145.
    n['Map Range'].inputs[2].default_value=1740.
    n['Color Ramp.001'].color_ramp.elements[0].color=(.145,.513,.365,1.)
    n['Color Ramp.001'].color_ramp.elements[1].color=(.673,1.254,.861,1.)
    for e,c in zip(n['Color Ramp'].color_ramp.elements,[(.001,.024,.031),(.008,.077,.068),(.069,.292,.187)]):e.color=(*c,1)
    b=n['Principled BSDF'].inputs
    b['Roughness'].default_value=.193
    b['Metallic'].default_value=.047
    b['Emission Strength'].default_value=.13
    n['Noise Texture.002'].inputs['Scale'].default_value=.083
    n['Bump'].inputs['Distance'].default_value=.33
    n['Bump.001'].inputs['Distance'].default_value=.072
    n['Vector Math'].inputs[1].default_value=(.611,2.41,1.)
    n['Noise Texture'].inputs['Scale'].default_value=.479

def apply():
    s=bpy.context.scene
    group(COL)
    terrace(s)
    ridges()
    bpy.context.view_layer.update()
    township(s)
    water(s)
    cliffs(s)
    bpy.context.view_layer.update()
    breakers(s)
    scrub(s)
    bpy.context.view_layer.update()

def ridges():
    # The second range is kilometres behind the first saddle. Its azimuth
    # profile also closes the two ends of the first, near-scale mountain.
    pts=[];fs=[]
    n=45
    for i in range(278):
        x=-4640+26*i
        for j in range(n):
            y=790+85*j
            t=ramp((y-810)/1830)*ramp((4450-y)/1120)
            a=x/(y+200)
            f=fb(x*.0011,y*.0014,8.,4)
            crest=(.088+.056*ramp((abs(a+.038)-.1)/.28)+.025*ramp((-a-.3)/.27))
            z=-59+t*(20+sqrt(y*y+x*x)*(crest+.026*f))
            z=-60+(z+60)*ramp((x+4640)/560)*ramp((2470-x)/510)*ramp((a+1.108)/.411)
            k=len(pts)
            pts.append((x,y,z))
            if i*j:fs.append((k-n-1,k-1,k,k-n))
    mesh('Dume V | outer ridge',pts,fs,bpy.data.materials['Cove | marine terrace'],smooth=True)

def township(s):
    # Grouped dwellings, terraces and groves on the hillside. Elevations are
    # sampled on the actual ground after its relief has been rescaled.
    rng=Random(5813);r=rng.uniform
    palette=[
      mat('Dume V | '+key,c,.92,glow=g)for key,c,g in [
       ('distant ash',(.21,.16,.101),.17),('stucco',(.436,.373,.321),.153),
       ('sunlit stucco',(.781,.656,.518),.304),('terracotta',(.412,.11,.039),.21),
       ('terracotta orange',(.527,.212,.084),.36),('glazing',(.042,.042,.033),.32),
       ('olive',(.014,.021,.007),1.82),('sage',(.032,.043,.011),1.72),
       ('hill road',(.561,.422,.261),.541),('slate',(.089,.099,.069),.72)]]
    pts=[];fs=[];ids=[]
    def quad(x,y,z,l,w,h,t,c):
        k=len(pts)
        for a in (0,h):
            for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]:
                pts.append((x+i*l*cos(t)-j*w*sin(t),y+i*l*sin(t)+j*w*cos(t),z+a))
        for j in range(4):
            m=k+(j+1)%4
            fs.append((k+j,m,m+4,k+j+4));ids.append(c)
        fs.append(tuple(range(k+4,k+8)));ids.append(c)
    from coastal_detail import _Vegetation
    grove=_Vegetation()
    def tree(p,r,h):
        grove.oak(p,r*.81,h*.41,rng)
    sea=s.objects['Dume V | coastal ranges']
    old=['Distant hills | silhouette','Low hills | strand']
    sites=[s.objects[k] for k in old]
    def feet(x,y,far):
        surfaces=[sea] if far else sites
        q=[ob.ray_cast((x,y,1120),(0,0,-1),distance=1170) for ob in surfaces]
        q=[hit[1] for hit in q if hit[0]]
        return max(q,key=lambda p:p.z) if q else None
    for far in [True,False]:
        count=66 if far else 22
        for i in range(count):
            if far:
                x=r(475,4212)
                y=shore(x)+width(x)+r(36,316)
                x=-x
                u=r(.58,1.10)
                if x<-2200:u*=1.24
            else:
                x=rng.choice([-1,1])*r(86,181);y=r(96,138)
                u=r(.361,.58)
            theta=r(-.78,-.16) if far else r(-.58,.67)
            for j in range(rng.randint(2,5)):
                a=x+(j-2)*u*19*cos(theta)
                b=y+(j-2)*u*19*sin(theta)
                p=feet(a,b,far)
                if p is None or p.z<(-42 if far else -12) or (not far and p.z>5):continue
                h=p.z
                k=r(8,16)*u;l=r(5.8,10.3)*u;e=u*r(3.32,6.43)
                quad(a,b,h-16,k*.88,l*.92,16+e,theta,rng.choice([0,1,1,2]))
                quad(a,b,h+e*.25,k*.896,l*.961,e*.46,theta,5)
                quad(a,b,h+e,k,l,.88*u,theta,rng.choice((1,2,2,3,3,4,9)))
                if far and rng.random()>.56:
                    quad(a+1,b+1,h+e,k*.59,l*.57,r(1.4,3.)*u,theta,1)
            for _ in range(16):
                a=x+r(-59,59)*u;b=y+r(-38,49)*u
                p=feet(a,b,far)
                if p and p.z>-42 and (far or p.z<-.5):tree(p,u*r(2.6,6.2),u*r(4.7,11.2))
    # A two-lane road follows the terrace with periodic bends.
    for j in range(2):
        last=None
        for x in np.arange(473,2984,7.):
            y=shore(x)+width(x)+50+j*204+sin(x*.037)*14+sin(x*.018)*24*j
            p=feet(-x,y,True);q=feet(-x,y+4.2,True)
            if p is None or q is None:last=None;continue
            a=len(pts);pts.extend([tuple(p+Vector((0,0,.41))),tuple(q+Vector((0,0,.41)))])
            if last:
                fs.append((last,last+1,a+1,a));ids.append(8)
            last=a
    oak=[]
    for i,original in enumerate(s.objects['Dume IV | layered oak crowns'].data.materials):
        m=original.copy()
        m.name='Dume V | distant oak '+str(i)
        oak.append(m)
    # Use the same distance falloff on the relief and its settlement.
    # Atmospheric perspective keeps distant silhouettes within the haze.
    for m in oak+palette:
        t=m.node_tree;n=t.nodes
        def node(key,x,y):
            o=n.new('ShaderNode'+key);o.location=(x,y);return o
        cd=node('CameraData',-980,-860)
        mask=node('MapRange',-760,-860)
        for j,value in enumerate((494.,4720.,0.,.42),1):mask.inputs[j].default_value=value
        t.links.new(cd.outputs['View Distance'],mask.inputs[0])
        glow=node('Emission',-410,-620)
        glow.name='Sea haze'
        glow.inputs[0].default_value=(.749,.926,.731,1.)
        t.links.new(mask.outputs[0],glow.inputs[1])
        add=node('AddShader',460,70)
        t.links.new(glow.outputs[0],add.inputs[0]);t.links.new(n['Principled BSDF'].outputs[0],add.inputs[1])
        t.links.new(add.outputs[0],n['Material Output'].inputs[0])
        n['Material Output'].location=(695,75)
    grove.finish('Dume V | oak groves',group(COL),oak)
    ob=mesh('Dume V | bluff hamlets',pts,fs,palette[0])
    for m in palette[1:]:ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index',np.array(ids,dtype='i'))

def night():
    for m in bpy.data.materials:
        if m.name.startswith('Dume V | '):
            m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.002
            e=m.node_tree.nodes.get('Sea haze')
            if e:e.inputs[0].default_value=(0.,0.,0.,1.)

def cliffs(s):
    # Tighten the upper rim around the bluff. Below the founding rock only,
    # the weathered front wall becomes steeper and the intertidal notch
    # deeper. Keep the profile behind the original stair and rib supports.
    def cut(x,y,z):
        k=ease((-z-12.2)/12.8)*ease((-y-5)/14.5)
        r=ease((-z-23)/16)*k
        a=ease((-z-31)/16)*k
        y+=r*1.76+a*.95
        y-=k*np.exp(-((z+19)/10)**2)*1.7
        z-=ease((-z-31)/8)*ease((z+48)/7)*k
        x+=k*.46*np.sin(x*.37+z*.17)
    for o in ['Headland | erosion study','Shore outcrops','Dume • coastal chaparral',
              'Dume IV | salt scrub and sage','Dume | fractured bedding','Surf | break line',
              'Cove | cliff sage','Cove | exposed sandstone']:
        bend(s.objects[o],cut)
    # Lift the bottom of the exposed western block into deeper rock.
    def western(x,y,z):
        x+=10.5*ease((-x-100)/36)
        z+=ease((z+46)/12)*.85
    for ob in s.objects:
        if ob.name.startswith(('Cove | west','Cove | wave-cut','Cove | tidal rocks','Cove | spray at waterline')):
            bend(ob,western)
    # Vertical joints give way to a friable schist ledge at the waterline.
    for label in ['Cliff | mass','Cove | bedded sandstone']:
        n=bpy.data.materials[label].node_tree.nodes
        n['Noise Texture.003'].inputs['Scale'].default_value=.117
        n['Map Range'].inputs[1].default_value=.397
        n['Map Range'].inputs[2].default_value=.492
        n['Map Range.001'].inputs[1].default_value=-21.
        n['Map Range.001'].inputs[2].default_value=-4.7
        if label!='Cliff | mass':
            n['Map Range.001'].inputs[1].default_value=-15.
            n['Map Range.001'].inputs[2].default_value=-9.
        n['Map Range.002'].inputs[1].default_value=-46.
        n['Map Range.002'].inputs[2].default_value=-37.4
        n['Mix (Legacy).002'].inputs[2].default_value=(.012,.013,.012,1.)
        n['Vector Math.002'].inputs[1].default_value=(.67,.86,1.67)
        n['Noise Texture.004'].inputs['Scale'].default_value=.078
        n['Mix (Legacy).003'].inputs[0].default_value=.176
        n['Mix (Legacy).004'].inputs[0].default_value=.614
        n['Mix (Legacy)'].inputs[0].default_value=.343
        n['Bump'].inputs['Distance'].default_value=.083
        n['Bump.001'].inputs['Distance'].default_value=.053
        n['Principled BSDF'].inputs['Emission Strength'].default_value=.277
        n['Principled BSDF'].inputs['Specular IOR Level'].default_value=.178
        n['Map Range.005'].inputs[1].default_value=.452
        n['Map Range.005'].inputs[2].default_value=.596
        n['Map Range.006'].inputs[1].default_value=.491
        n['Map Range.006'].inputs[2].default_value=.607
        n['Mix (Legacy).005'].inputs[2].default_value=(.794,.56,.369,1.)
        if label=='Cove | bedded sandstone':
            n['Noise Texture'].inputs['Scale'].default_value=.111
            n['Vector Math'].inputs[1].default_value=(1.2,1.3,.409)
            n['Mix (Legacy)'].inputs[0].default_value=.256
            n['Mix (Legacy).004'].inputs[0].default_value=.45
            n['Noise Texture.001'].inputs['Scale'].default_value=.66
            n['Principled BSDF'].inputs['Emission Strength'].default_value=.139
        for e,c in zip(n['Color Ramp'].color_ramp.elements,[(.026,.014,.006),(.169,.071,.018),
                (.371,.157,.033),(.492,.227,.063),(.663,.349,.139),(.874,.685,.42)]):
            e.color=tuple(v*(.794 if label=='Cove | bedded sandstone' else 1.) for v in c)+(1.,)
        for e,c in zip(n['Color Ramp.001'].color_ramp.elements,[(.004,.007,.002),(.022,.028,.006),(.049,.041,.008),(.189,.099,.013)]):
            e.color=(*c,1)
    # Patinated pool footing. The central band remains exposed, its screen
    # height was already within four pixels of the lateral reference cuts.
    m=bpy.data.materials['Court | local fieldstone'].copy()
    m.name='Dume V | fieldstone in shade'
    for e in m.node_tree.nodes['Color Ramp'].color_ramp.elements:
        e.color=tuple(c*.491 for c in e.color[:3])+(1.,)
    for ob in s.objects:
        if ob.name.startswith('Pool stone'):
            slot=ob.material_slots[0]
            slot.link='OBJECT';slot.material=m

def breakers(s):
    # Cast parallel sections through the foot of the cliff, then follow
    # the eroded contour with irregular tide pools and swash streaks.
    rng=Random(358); r=rng.uniform
    rocks=[s.objects[n]for n in ('Headland | erosion study','Cove | west spur','Cove | wave-cut platform',
                                  'Cove | western bedding','Shore outcrops')]
    coast=np.linspace(-147,121,880)
    def trace(x):
        y=[o.ray_cast((x,-112,-47.9),(0,1,0),distance=150) for o in rocks]
        return min([p[1].y for p in y if p[0]]+[1.])
    waterline=np.array([trace(x)for x in coast])
    curve=np.convolve(np.pad(waterline,(18,18),mode='edge'),np.hanning(37)/18,mode='valid')
    pts=[];fs=[];shore=[];fronts=[]
    def froth(x,y,a,l,w,z):
        j=len(pts)
        for k in range(10):
            u=k/9.
            t=(u-.5)*l
            h=w*sin(tau*.5*u)**.6
            v=w*.49*sin(3.81*u)
            for j0 in (-1,1):
                b=v+h*r(.18,.68)*j0
                pts.append((x+t*cos(a)-b*sin(a),y+t*sin(a)+b*cos(a),z+.025*sin(k)))
            if k:
                m=j+k*2
                fs.append((m-2,m,m+1,m-1))
    def outcrop(x,y,h):
        k=len(shore)
        u,v=r(.7,1.7)*h,r(.52,1.46)*h
        t=rng.random()*tau
        for j,(off,w) in enumerate([(-5,1.2),(.08,1.),(.73,.83),(1.,.48)]):
            for l in range(7):
                a=t+tau*l/7
                shore.append((x+u*w*cos(a)*r(.7,1.15),y+v*w*sin(a)*r(.7,1.12),
                              -48+h*r(.54,1.08)*off))
                if j:
                    a=k+j*7+l;b=k+j*7+(l+1)%7
                    fronts.append((a-7,b-7,b,a))
        fronts.append(tuple(range(len(shore)-7,len(shore))))
    for i,x in enumerate(coast):
        slope=(curve[min(i+1,len(coast)-1)]-curve[max(0,i-1)])/.61
        for j in range(3):
            d=abs(fb(x*.16,j*3))*3.8+1.63*j+r(-1,2.5)*j
            if r(0,1)<.52-.105*j:
                froth(x,curve[i]-d,.417*np.arctan(slope)+r(-.34,.34),r(.45,4.88),r(.35,1.42),-47.9+r(.0,.125))
        if rng.random()<.49:
            d=r(-1.6,4.75)
            outcrop(x,curve[i]-d,r(.32,1.81)*(1.-.066*d))
        if x<-84 and rng.random()<.143:
            d=r(5,22);h=r(.4,1.08)
            outcrop(x,curve[i]-d,h)
            froth(x,curve[i]-d-h*.91,-.18,r(2.1,6.7),r(.42,1.2),-47.879)
    for _ in range(470):
        x=r(-192,105); y=r(-105,-21)
        if fb(.083*x,.106*y,2.3)<.117:continue
        froth(x,y,r(-.33,.2),r(.4,4.56),r(.067,.38),-47.93+r(0,.051))
    mesh('Dume V | littoral blocks',shore,fronts,bpy.data.materials['Cliff | mass'])
    m=bpy.data.materials['Foam | wave edge'].copy()
    m.name='Dume V | scattered breakers'
    n=m.node_tree.nodes
    n['Map Range'].inputs[1].default_value=.36
    n['Map Range'].inputs[2].default_value=.582
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.87
    mesh('Dume V | frayed tide line',pts,fs,m)

def scrub(s):
    # Grounded fans on the slope beside the pool and on the south shoulder.
    # Keep the measured pool centre clear; plant only the flank and toe.
    from coastal_detail import _Vegetation
    plants=_Vegetation()
    palette=[bpy.data.materials['Littoral | sage %d'%j] for j in range(5)]
    rng=Random(853)
    land=s.objects['Headland | erosion study']
    for cx,cy,sx,sy,N in [(-52.,.24,3.2,1.9,76),(-31.15,-.79,2.4,1.63,155),
                          (-23.1,-3.6,3.09,2.41,141),(-42.,-8.,5.4,1.28,63),
                          (22.8,-5.6,6.71,3.3,189),(44.,-2.,6.83,3.68,117),
                          (-76.,-5.8,11.,7.,162)]:
        for i in range(N):
            x=rng.gauss(cx,sx);y=rng.gauss(cy,sy)
            if -46.5<x<-34.7 and y>-4.8:continue
            if -52<x<37 and y>0:continue
            if abs(x)<13:continue
            if fb(x*.187,y*.167,1.2)<-.16:continue
            for j in range(4):
                u=x+rng.uniform(-.578,.578);v=y+rng.uniform(-.584,.584)
                ok,p,n,_=land.ray_cast((u,v,8),(0,0,-1),distance=27)
                if not ok or n.z<.19 or p.z>-1.52:continue
                radius=rng.uniform(.32,.75)
                plants.spray(p,radius,radius*rng.uniform(.57,1.14),rng.choice((1,1,2,2,3)),rng,10)
    plants.finish('Dume V | scrub belts',group(COL),palette)
