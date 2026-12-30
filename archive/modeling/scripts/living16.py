"""Salon finishes on the 14 shell. All distances in metres.

F004, LIVING_MEDIA and LIVING_ALCOVE guide the seating and west wall.
LIVING_REVERSE, LIVING_PIANO and PIANO_ALCOVE guide the music terrace.
The existing 88-key grand and furniture remain mesh geometry. Joinery,
materials, lamp powers and the open music desk are inferred in this study.
"""
import bpy
from math import pi, tau, sin, cos
from random import Random
from mathutils import Vector
from studio import group, box, disk, rod, slab, strip, spline, area, mat, link
from lounge import _Kit


def finish(name, low, high, scales, rough=.42, texture=.0004, metal=0., distortion=.26):
    """Grain in metres. The second texture breaks up the grazing highlight."""
    m=mat('Salon | '+name,low,rough,metal)
    tree=m.node_tree
    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    connect=tree.links.new
    pos=node('NewGeometry',-1210,50)
    vec=node('VectorMath',-980,340)
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=scales
    connect(pos.outputs['Position'],vec.inputs[0])
    noise=node('TexNoise',-760,340)
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=5.
    noise.inputs['Distortion'].default_value=distortion
    connect(vec.outputs[0],noise.inputs[0])
    tone=node('ValToRGB',-515,340)
    for e,t,color in zip(tone.color_ramp.elements,(.32,.68),(low,high)):
        e.position=t
        e.color=(*color,1)
    connect(noise.outputs['Fac'],tone.inputs[0])
    bs=tree.nodes['Principled BSDF']
    connect(tone.outputs['Color'],bs.inputs['Base Color'])
    pore=node('TexNoise',-745,-76)
    pore.inputs['Scale'].default_value=435 if 'Linen' in name else 215
    pore.inputs['Detail'].default_value=2
    connect(pos.outputs['Position'],pore.inputs[0])
    relief=node('Bump',-455,-95)
    relief.inputs['Strength'].default_value=.29
    relief.inputs['Distance'].default_value=texture
    connect(pore.outputs['Fac'],relief.inputs['Height'])
    connect(relief.outputs[0],bs.inputs['Normal'])
    return m


def coated(m,coat,rough=.18):
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=rough
    return m


def palette():
    p={}
    p['frame']=mat('Salon | black bronze',(.049,.034,.022),.29,.71)
    p['brass']=mat('Salon | champagne',(.57,.334,.121),.22,.84)
    p['nickel']=mat('Salon | polished nickel',(.54,.53,.51),.14,.94)
    p['ceramic']=coated(mat('Salon | porcelain',(.76,.737,.634),.245),.23)
    p['ebony']=coated(mat('Salon | black lacquer',(.006,.0065,.008),.141),.51,.095)
    p['walnut']=finish('walnut',(.035,.014,.008),(.137,.052,.016),(1.57,47,4.5),.29,.00023)
    p['walnut']=coated(p['walnut'],.29)
    p['ash']=finish('veneered ash',(.383,.312,.225),(.563,.495,.392),(26,24,1.58),.44)
    p['slate']=finish('blue stone',(.036,.035,.036),(.093,.091,.09),(2.72,2.43,2.45),.39)
    p['pierre']=finish('limestone',(.376,.295,.19),(.583,.487,.346),(1.2,1.6,19),.38)
    p['leather']=coated(finish('saddle',(.142,.045,.013),(.284,.103,.029),(4.,5.,4.),.39,.00067),.27,.24)
    p['black']=coated(finish('aniline',(.009,.007,.006),(.028,.024,.02),(4.,6.,5.),.37,.00076),.2,.2)
    p['shade']=mat('Salon | reading light',(1,.66,.39),.48,glow=3.)
    p['linen']=finish('Linen / biscuit',(.166,.125,.085),(.244,.193,.132),(6,5,3),.7,.0011)
    p['ivory']=finish('Linen / ecru',(.42,.364,.265),(.765,.717,.565),(15,12,5),.81,.0014)
    p['cocoa']=finish('Linen / mohair',(.04,.022,.012),(.161,.087,.04),(10,7,2),.78,.001)
    for n in ['linen','ivory','cocoa']:
        p[n].node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.24
    return p


def replace(o,m):
    o.data.materials[0]=m


def floor_and_steps(s,p):
    # A thin overlay under the perimeter inlay and well clear of the stair cut.
    edge=[(-8.32,3.51),(-7.53,3.19),(-6.41,2.84),(-5.22,2.54),(-4.,2.3),
          (-2.71,2.13),(-1.35,2.02),(.04,1.97),(1.37,1.95),(2.6,1.98),
          (3.74,2.03),(4.83,2.14),(5.91,2.29),(7,2.50),(8.14,2.77),
          (9.3,3.1),(10.62,3.54)]
    def rear(x):
        return 12.78-.019*(x+1)**2
    x0,x1=edge[0][0],edge[-1][0]
    def front(x):
        for (a,b),(c,d) in zip(edge,edge[1:]):
            if x<=c:
                return b+(d-b)*(x-a)/(c-a)
        return edge[-1][1]
    # Large, satin-polished warm slabs. Cut each panel to the curved threshold.
    panel=[]
    for i in range(4):
        lo=(i-1.5)*.008
        panel.append(coated(finish('amber stone %02d'%i,
            (.098+lo,.047+lo,.023),(.184+lo,.106+lo,.06),(1.37,1.14,3.76),.315,.00023),.245,.238))
    rng=Random(277)
    widths=[x0+(x1-x0)*i/13 for i in range(14)]
    for i,(a,b) in enumerate(zip(widths,widths[1:])):
        u=[a+.00135]+[x for x,y in edge if a+.00135<x<b-.00135]+[b-.00135]
        bounds=[front]+[lambda x,y=y:y for y in [4.75,7.01,9.27]]+[rear]
        for j,(low,hi) in enumerate(zip(bounds,bounds[1:])):
            pts=[(x,low(x)+.0014) for x in u]+[(x,hi(x)-.0014) for x in reversed(u)]
            slab('Salon | amber paving',pts,-.001,.003,panel[rng.randrange(4)],.0006)
    rod('Salon | brass threshold',[(x,rear(x),.0013) for x in widths],.004,p['brass'])
    for j in range(4):
        obj=s.objects['Music platform %d'%(j+1)]
        replace(obj,p['pierre'] if j<3 else p['walnut'])
        rx,ry,z=4.34-j*.31,3.95-j*.275,.158*(j+1)
        def ellipse(dr,h):
            return [(5.8+(rx+dr)*cos(tau*i/96),6.92+(ry+dr)*sin(tau*i/96),h) for i in range(96)]
        strip('Music | inset reveal',[(x,y) for x,y,_ in ellipse(.0005,0)],z-.049,z-.038,p['frame'],.002,closed=True)
        rod('Music | nosing',ellipse(-.047,z-.0003),.003,p['brass'],True)
        if j==3:
            disk('Music | lacquered stage',5.8,6.92,.629,3.381,.009,p['walnut'],.003,96,3.093)
    # Follow the original relief but lose the angular placeholder facets.
    stone=s.objects['Glacial boulders']
    for v in stone.data.vertices:
        a,b,c=v.co
        if a<0 and b>8:
            v.co=(-7.95+(a+7.9)*.56,9.38+(b-9.92)*.59,c*.71)
        elif a>0 and b<7:
            v.co=(2.18+(a-2.12)*.63,3.92+(b-4.64)*.71,c*.82)
        elif a>0:
            v.co=(2.18+(a-2.28)*.77,9.64+(b-9.64)*.82,c*.78)
    stone.data.update()
    replace(stone,finish('striated quartz',(.034,.023,.016),(.355,.248,.141),(2.5,2,4.6),.58,.0027,distortion=1.65))
    for poly in stone.data.polygons:poly.use_smooth=True
    mod=stone.modifiers.new('Weathered edges','SUBSURF')
    mod.levels=mod.render_levels=2
    tex=bpy.data.textures.new('Salon | fissures','CLOUDS')
    tex.noise_scale=.26
    tex.noise_depth=2
    mod=stone.modifiers.new('Broken ridges','DISPLACE')
    mod.texture=tex
    mod.strength=.091


def piano(s,p,k):
    grand=s.objects['Piano.Origin']
    grand.location=(5.08,7.15,.638)
    grand.rotation_euler.z=-2.615
    for o in grand.children:
        if not o.data:continue
        m=o.active_material.name
        if m=='Piano.Ebonized':replace(o,p['ebony'])
        elif m=='Piano.Castors':replace(o,p['brass'])
        elif m=='Piano.Leather':replace(o,p['black'])
    for z in [.665,.968]:
        wall=s.objects['Piano.Rim'].data
        path=[(v.co.x*1.001,v.co.y*1.001,z) for v in list(wall.vertices)[:len(wall.vertices)//2]]
        k.curve('Grand.Pinstripe',p['brass'],path,.0017,True,parent=grand)
    k.box('Grand.Desk foot',p['ebony'],(0,-.403,1.016),(1.256,.293,.029),.006,parent=grand)
    k.box('Grand.Music desk',p['ebony'],(0,-.438,1.147),(.963,.024,.276),.009,
          rot=(-.30,0,0),parent=grand)
    for x in [-.417,.417]:
        k.rod('Grand.Desk brace',p['brass'],(x,-.420,1.167),(x,-.291,1.023),.004,parent=grand)
    k.box('Grand.Rail',p['brass'],(0,-.506,1.032),(1.103,.045,.007),.003,parent=grand)
    for y in [-1.634,-1.418]:
        k.box('Grand.Piped bench',p['frame'],(0,y,.496),(.59,.002,.002),.0005,parent=grand)
    for x in [-.332,.332]:
        k.rod('Grand.Bench adjuster',p['brass'],(x*.91,-1.526,.377),(x,-1.526,.377),.011,parent=grand)
        k.rod('Grand.Knob',p['ebony'],(x,-1.526,.377),(x*1.06,-1.526,.377),.031,parent=grand)
    for x in [-.613,.613]:
        k.rod('Grand.Fallboard pivot',p['brass'],(x,-1.018,.818),(x,-1.018,.83),.007,parent=grand)
    k.box('Grand.Felt',p['cocoa'],(0,-.985,.754),(1.244,.008,.008),.001,parent=grand)


def seating(s,p,k):
    finishes={'Sofa.Seat':'linen','Sofa.Back':'linen','Sofa.Base':'cocoa',
              'Sofa.Welt':'cocoa','Sofa.Blanket':'cocoa','Sofa.Leg':'nickel',
              'Pouffe':'leather','Chair.Shell':'walnut','Chair.Arm':'black',
              'Chair.Cushion':'black','Coffee.Slab':'walnut','Coffee.Bowl':'ebony',
              'Side.Tray':'ebony','Rug.Hide':'ivory','Arc.Shade':'nickel',
              'Arc.Bow':'nickel','Arc.Foot':'nickel','Arc.Lens':'shade','Arc.Base':'pierre'}
    root=s.objects['Lounge.Origin']
    root.location.z=.003
    for o in bpy.data.collections['Lounge.Furnishings'].objects:
        for key,color in finishes.items():
            if o.name.startswith('Lounge.'+key):
                replace(o,p[color])
                break
        if o.name.startswith('Lounge.Coffee.Slab'):
            o.data.materials[1]=p['leather']
        if o.name.startswith('Lounge.Sofa.Throw'):
            replace(o,p[{'Lounge.Linen':'ivory','Lounge.Seat':'linen','Lounge.Umber':'cocoa','Lounge.SeatBase':'leather'}[o.active_material.name]])
            edge=[i*21 for i in range(20)]+[420+i for i in range(20)]+[440-i*21 for i in range(20)]+[20-i for i in range(20)]
            path=[(o.data.vertices[v].co+o.data.vertices[v+441].co)*.5 for v in edge]
            k.curve('Cushion.Welt',p['linen'],path,.0026,True,parent=o)
        if o.name.startswith('Lounge.Sofa.Seat'):
            # Add a gentle crown and a stitched bead to each front edge.
            for v in o.data.vertices:
                if v.co.z>.42:
                    v.co.z+=.016*max(0.,sin(pi*(v.index//6)/24))**.5
            o.data.update()
            line=[v.co.copy() for v in list(o.data.vertices)[5::6]]
            for v in line:v.z-=.02
            k.curve('Cushion.Piping',p['linen'],line,.0038,parent=root)
        if o.name.startswith('Lounge.Sofa.Back'):
            k.curve('Back.Piping',p['linen'],[v.co for v in list(o.data.vertices)[3::6]],.0031,parent=root)
        if o.name.startswith('Lounge.Pouffe'):
            for h,r in [(.11,.287),(.304,.28)]:
                k.curve('Stool.Cording',p['leather'],[(r*cos(tau*i/56),r*sin(tau*i/56),h) for i in range(56)],.0027,True,parent=o)
    # The globe and side lamp act as real, directional light sources.
    area('Salon | reading cone',(-1.399,6.202,1.744),(-1.80,6.22,.36),17,.213,.21,(1,.55,.23))
    area('Salon | chair lamp',(-6.942,7.483,.83),(-6.93,7.48,.41),3,.086,.027,(1,.66,.29))


def paneling(s,p):
    for name in ('West gallery wall','Gallery return'):
        wall=s.objects[name]
        replace(wall,p['ash'])
        verts=wall.data.vertices
        path=[v.co.xy.copy() for v in list(verts)[:len(verts)//2]]
        dist=0.
        side=-1 if name=='West gallery wall' else 1
        offset=.184 if side<0 else .109
        height=3.067 if side<0 else 4.105
        for a,b in zip(path,path[1:]):
            tangent=(b-a).normalized()
            normal=Vector((-tangent.y,tangent.x))*side
            step=(b-a).length
            while dist<step:
                q=a+tangent*dist+normal*offset
                rod('Salon | panel reveal',[(*q,.015),(*q,height)],.0029,p['frame'],res=1)
                dist+=.21
            dist-=step
        strip('Salon | bronze skirting',path,.005,.047,p['frame'],2*offset+.008,.002)
    for o in s.objects:
        if o.name.startswith('Alcove pier'):
            replace(o,p['ash'])
    # The four ceiling slits were left hanging below the 13 curved roof.
    # Locate a separate suspended ceiling around them, inside the room only.
    pts=spline([(3.95,9.42),(4.02,7.44),(4.20,6.51),(5.45,5.88),(7.78,5.3),
                (10.88,5.49),(10.73,8.42),(10.25,9.74),(8.43,10.97),(5.5,11.60),
                (3.75,11.41)],9)
    slab('Music | ceiling cove',pts,3.894,4.125,p['ash'],.024)
    rod('Music | cove shadow',[(x,y,3.92) for x,y in pts],.009,p['frame'],True)
    for k in range(4):
        slot=s.objects['Music ceiling slot'+('.%03d'%k if k else '')]
        slot.location.z=3.879
        slot.location.x=6.5
        slot.scale.y=1.08
        box('Music | ceiling inset',(6.50,7.3+k*.52,3.893),
            (4.27-.53*k,.183,.058),p['frame'],.014)
    area('Music | ceiling wash',(6.5,8.05,3.777),(4.9,7.13,1.31),
         132,2.1,1.52,(1,.808,.55))
    # Accent the stage-side wall without altering the daylight rig.
    area('Music | piano edge',(7.47,5.4,3.735),(4.92,7.73,1.37),
         88,1.52,.52,(1,.68,.39))


def bar(s,p,k):
    for o in list(s.objects):
        if o.name.startswith(('Bar shelf','Bar light','Bar vertical')):
            bpy.data.objects.remove(o,do_unlink=True)
    root=k.obj('Bar',None,(4.21,10.43,0),(0,0,-.98))
    glass=coated(mat('Salon | grey mirror',(.034,.054,.041),.176,.62),.32)
    aqua=mat('Salon | edge lit glass',(.28,.96,.843),.22,.11,glow=.86)
    light=mat('Salon | glass cabinet light',(.81,.948,.84),.24,glow=5)
    # Rebated case, mirror and smoked glass shelf edges.
    k.box('Bar.Case',p['walnut'],(0,.214,1.956),(2.26,.48,3.902),.016,parent=root)
    k.box('Bar.Mirror',glass,(0,-.036,2.462),(2.007,.032,1.983),.002,parent=root)
    for x in [-1.046,1.046]:
        k.box('Bar.Cheek',p['walnut'],(x,-.239,2.476),(.111,.53,2.039),.005,parent=root)
        k.box('Bar.Inlay',p['brass'],(x,-.505,2.46),(.005,.004,2.),.0009,parent=root)
    k.box('Bar.Soffit',p['walnut'],(0,-.25,3.672),(2.2,.52,.448),.008,parent=root)
    k.box('Bar.Light',light,(0,-.258,3.431),(1.87,.26,.034),.005,parent=root)
    k.box('Bar.Cupboard',p['frame'],(0,-.25,.711),(2.166,.49,1.41),.006,parent=root)
    for x in [-.804,-.268,.268,.804]:
        k.box('Bar.Door',p['walnut'],(x,-.513,.74),(.53,.042,1.33),.004,parent=root)
        k.box('Bar.Pull',p['brass'],(x,-.54,1.331),(.233,.016,.01),.002,parent=root)
    k.box('Bar.Counter',p['slate'],(0,-.282,1.444),(2.271,.604,.066),.011,parent=root)
    for h in [2.07,2.721]:
        k.box('Bar.Shelf',glass,(0,-.233,h),(2.008,.377,.02),.003,parent=root)
        k.box('Bar.Edge',aqua,(0,-.425,h),(2.007,.011,.018),.002,parent=root)
    # Alternate corked bottles and metal-rimmed drinking glasses.
    lacquer=[coated(mat('Salon | bottle',c,.179,.19),.64,.087) for c in
             [(.029,.087,.041),(.162,.054,.012),(.02,.039,.047)]]
    rng=Random(201)
    for row,h in enumerate([1.477,2.08,2.731]):
        for j in range(10):
            x=-.858+j*.186
            y=rng.uniform(-.27,-.155)
            if (j+row*3)%10<5:
                z=rng.uniform(.251,.347)
                r=rng.uniform(.036,.051)
                k.lathe('Bar.Bottle',lacquer[(j+row)%3],(x,y,h),
                    [(r-.005,0),(r,.01),(r,z*.64),(r*.94,z*.68),(.017,z*.771),
                     (.014,z*.80),(.014,z-.031),(.016,z-.023),(.016,z)],24,parent=root)
                k.lathe('Bar.Cork',p['brass'],(x,y,h+z-.021),[(.0164,0),(.0164,.027)],16,parent=root)
                k.lathe('Bar.Label',p['ivory'] if j%2 else p['frame'],(x,y,h+.069),
                        [(r+.0004,0),(r+.0004,.076)],24,parent=root)
            else:
                k.lathe('Bar.Goblet',glass,(x,y,h),[(.029,0),(.031,.003),(.003,.009),
                    (.003,.085),(.013,.095),(.036,.11),(.039,.139),(.033,.179),
                    (.031,.179),(.037,.139),(.034,.115),(.008,.098)],24,parent=root)
    area('Music | cabinet wash',(3.936,10.317,3.393),(4.12,10.25,1.47),29,
         1.53,.155,(.656,1,.874)).rotation_euler=(0,0,-.98)


def fireplace(s,p,k):
    for o in list(s.objects):
        if o.name.startswith(('Fire cheek','Mantel','Hearth','Fire back','Ember slot')):
            bpy.data.objects.remove(o,do_unlink=True)
    # Recessed, splayed firebox on a solid hearth. Local -X looks at the salon.
    h=k.obj('Hearth',None,(3.07,4.78,0),(0,0,-.305))
    k.box('Hearth.Plinth',p['slate'],(0,0,.32),(1.37,2.067,.64),.049,parent=h)
    k.box('Hearth.Ledge',p['pierre'],(-.142,0,.655),(1.652,2.338,.115),.031,parent=h)
    k.box('Hearth.Shadow',p['frame'],(-.142,0,.594),(1.53,2.225,.042),.01,parent=h)
    k.box('Hearth.Bed',p['frame'],(-.287,0,.718),(1.146,1.934,.024),.009,parent=h)
    k.box('Hearth.Back',p['slate'],(.132,0,1.205),(.25,2.12,1.02),.016,parent=h)
    k.box('Hearth.Breast',p['ash'],(-.118,0,2.826),(1.032,2.27,2.503),.065,parent=h)
    for i in range(11):
        y=(i-5)*.199
        k.box('Hearth.Reveal',p['frame'],(-.634,y,2.807),(.003,.003,2.41),.0006,parent=h)
    for side in (-1,1):
        k.skin('Hearth.Cheek',p['ash'],[[(-.638,side*a,z),(.25,side*a,z),
             (.25,side*1.118,z),(-.638,side*1.118,z)] for a,z in
             [(.917,.709),(.902,.809),(.817,1.15),(.729,1.44),(.69,1.618)]],bevel=.018,parent=h)
    refractory=finish('refractory',(.059,.018,.009),(.151,.067,.037),(6,7,12),.66)
    bricks=[]
    for i in range(10):
        for j in range(7):
            bricks.append(((-.018,(j-3)*.269+(.065 if i%2 else -.065),.777+i*.087),
                           (.059,.262,.079)))
    k.boxes('Hearth.Refractory brick',refractory,bricks,.004,parent=h)
    # Charred fuel and nested translucent luminous tongues for the still.
    charcoal=finish('charcoal',(.009,.005,.004),(.07,.025,.007),(13,1.2,21),.78,.002)
    coal=mat('Salon | ember',(.99,.099,.003),.59,glow=3.8)
    gold=mat('Salon | flame heart',(1,.491,.063),.51,transparent=.18,glow=8.5)
    flame=mat('Salon | amber tip',(1,.17,.005),.51,transparent=.65,glow=3.4)
    rng=Random(714)
    for j in range(6):
        a=-.58+.062*j
        k.rod('Hearth.Oak',charcoal,(a,-.72+rng.random()*.15,.765),
             (a+rng.uniform(-.1,.12),.68-rng.random()*.12,.759),.036,parent=h)
    for j in range(32):
        x,y=rng.uniform(-.543,-.301),rng.uniform(-.672,.672)
        k.lathe('Hearth.Coal',coal,(x,y,.769),[(.011,0),(.022,.011),(.011,.036)],9,parent=h)
        if j%2:continue
        angle=rng.random()*tau
        height=.16+rng.random()**2*.44
        for scale,m in [(1.,flame),(.68,gold)]:
            rings=[]
            for i in range(11):
                t=i/10
                radius=.053*scale*(.502+.5*sin(t*pi*1.6))*(1-t**2)+.0006
                a=x+t*.043*sin(4*t+angle)
                b=y+t*.097*cos((t*5)+angle)
                rings.append([(a+radius*cos(q*tau/9),b+radius*sin(q*tau/9),
                               .785+height*scale*t) for q in range(9)])
            ob=k.skin('Hearth.Flame',m,rings,smooth=True,parent=h)
            ob.visible_shadow=False
    for y in [4.579,5.189]:
        lamp=bpy.data.lights.new('Salon | firelight','POINT')
        lamp.color=(1,.251,.053)
        lamp.energy=12
        lamp.shadow_soft_size=.15
        link(bpy.data.objects.new('Salon | firelight',lamp)).location=(2.58,y,1.037)


def wall_and_instruments(s,p,k):
    backing=s.objects['Living room artwork']
    backing.location=(-7.745,8.411,1.769)
    backing.rotation_euler.z=.145
    backing.scale=(.48,.79,.938)
    replace(backing,p['frame'])
    # An original impasto study in six bands, in a floated aluminium frame.
    art=k.obj('Tide chart',None,(-7.698,8.418,1.769),(0,0,.145))
    patina=[finish('impasto %d'%j,c,d,(2.7,7.7,5.7),.45,.003,.09,2.8) for j,(c,d) in enumerate([
        ((.032,.049,.063),(.367,.464,.462)),((.121,.126,.113),(.565,.437,.264)),
        ((.043,.071,.095),(.459,.53,.524)),((.087,.094,.102),(.458,.394,.334)),
        ((.018,.032,.056),(.128,.17,.206))])]
    rng=Random(56)
    for direction in [-1,1]:
        k.box('Artwork.Frame',p['nickel'],(.001,direction*1.077,0),(.053,.022,1.426),.003,parent=art)
        k.box('Artwork.Frame',p['nickel'],(.001,0,direction*.701),(.053,2.14,.022),.003,parent=art)
    strokes=[]
    for j in range(6):
        y=-1.048
        z=-.682+j*.2273
        while y<1.045:
            end=min(1.048,y+rng.uniform(.14,.638))
            width=end-y
            surface=rng.choice(patina[:4] if j not in [2,4] else patina[2:])
            k.box('Artwork.Field',surface,(.004,(y+end)*.5,z+.11365),
                  (.024,width-.002,.225),.0005,parent=art)
            for i in range(4):
                u=rng.uniform(y,end)
                strokes.append(((.017,u,z+rng.uniform(.038,.19)),(.001,.003,rng.uniform(.009,.062))))
            y=end
    k.boxes('Artwork.Leaf',p['brass'],strokes,.00017,parent=art)
    # Two fretted instruments on low stands. The west side is visible
    # between the bar chair and the curved corridor in F004 / LIVING_MEDIA.
    for j in range(2):
        place=(-7.317+.081*j,10.125+.458*j,.003)
        theta=.361+.403*j
        stand=k.obj('Instrument',None,place,(0,-.162,theta))
        color=p['leather'] if not j else p['ebony']
        curve=[(.019,.056),(.11,.083),(.151,.16),(.128,.255),(.082,.306),
               (.123,.403),(.103,.483),(.066,.459),(.03,.422)]
        profile=spline(curve+[(-x,z) for x,z in reversed(curve)],6)
        k.skin('Instrument.Body',color,[[(x,a,z) for a,z in profile] for x in (-.024,.029)],
               bevel=.0017,parent=stand)
        k.curve('Instrument.Binding',p['ivory'],[(.029,y,z) for y,z in profile],.0018,True,parent=stand)
        k.box('Instrument.Neck',p['walnut'],(.013,0,.664),(.039,.049,.542),.006,parent=stand)
        k.box('Instrument.Frets',p['ebony'],(.034,0,.650),(.008,.047,.518),.003,parent=stand)
        k.box('Instrument.Head',color,(.002,0,.967),(.037,.073,.139),.012,parent=stand)
        k.box('Instrument.Bridge',p['nickel'],(.034,0,.184),(.011,.121,.019),.002,parent=stand)
        for z in [.255,.342]:
            k.box('Instrument.Pickup',p['ivory'],(.033,0,z),(.012,.097,.046),.003,parent=stand)
        k.boxes('Instrument.Fretwire',p['nickel'],[((.04,0,.90-.721*(1-2**(-i/12))),(.002,.047,.002))
                for i in range(20)],.0004,parent=stand)
        for i in range(6):
            k.rod('Instrument.String',p['nickel'],(.041,.008*(i-2.5),.184),(.042,.007*(i-2.5),.921),.00045,parent=stand)
            side=1 if i%2 else -1
            z=.935+(i//2)*.036
            k.rod('Instrument.Tuner',p['nickel'],(.002,.025*side,z),(.002,.053*side,z),.007,parent=stand)
        k.rod('Instrument.Prop',p['frame'],(-.08,0,.032),(-.076,0,.531),.009,parent=stand)
        for side in [-1,1]:
            k.rod('Instrument.Cradle',p['frame'],(-.064,0,.062),(.052,.102*side,.078),.008,parent=stand)
            k.rod('Instrument.Foot',p['frame'],(-.084,0,.033),(.089,.12*side,-.0074),.007,parent=stand)
        k.rod('Instrument.Rear foot',p['frame'],(-.084,0,.033),(-.16,0,.0333),.007,parent=stand)
    area('Salon | canvas wash',(-6.93,8.431,2.881),(-7.764,8.411,1.72),
         14,1.014,.12,(1,.782,.536))


def still_life(s,p,k):
    # Ceramic pot and arching white orchids on the table's thick right lobe.
    root=s.objects['Lounge.Coffee.Origin']
    c=k.obj('Phalaenopsis',None,(-.968,-.105,.364),parent=root)
    jade=finish('leaf',(.016,.044,.008),(.068,.132,.021),(5,8,3),.33)
    k.lathe('Vessel',p['ceramic'],(0,0,0),[(.067,0),(.092,.025),(.117,.106),
          (.119,.141),(.114,.146),(.109,.135),(.1,.107)],48,parent=c)
    k.lathe('Moss',jade,(0,0,.103),[(.098,0),(.097,.021),(.027,.047)],24,parent=c)
    for j in range(7):
        t=tau*j/7
        points=[]
        for i in range(12):
            a=i/11
            r=a*(.142+.056*(j%3))
            w=.036*sin(a*pi)**.66
            h=.129+.124*sin(a*2.74)+.035*a*(j%2)
            points.append([(r*cos(t)+side*w*sin(t),r*sin(t)-side*w*cos(t),
                           h+.007*abs(side)) for side in (-1,0,1,0)])
            points[-1][-1]=(r*cos(t),r*sin(t),h-.001)
        k.skin('Leaf',jade,points[1:-1],smooth=True,parent=c)
    for j in range(2):
        curve=spline([(-.043*j,0,.13),(.021,.024*j,.336),(.014,.05,.591-.119*j),
                     (-.086+.15*j,.09,.682-.082*j),(-.184+.32*j,.086,.657-.1*j)],9,False)
        k.curve('Stem',jade,curve,.0029,parent=c)
        for i in range(4):
            q=Vector(curve[22+i*4])
            blossom=k.obj('Orchid',None,q,(.05+.17*i,0,(-1)**i*.51-.56),parent=c)
            for l in range(5):
                t=tau*l/5.+.251
                k.lathe('Petal',p['ceramic'],(.024*cos(t),.006,.024*sin(t)),
                     [(.006,-.003),(.021,-.002),(.024,.001),(.005,.006)],
                     12,rot=(1.32,.241,0),parent=blossom)
            k.lathe('Lip',p['brass'],(0,.018,0),[(.007,-.007),(.009,.004),(.003,.012)],
                    16,rot=(-pi*.5,0,0),parent=blossom)
    # A few book jackets and a dark stoneware cup.
    for j in range(2):
        z=.364+.023*j
        for h,m,t in [(.001,p['cocoa'],.002),(.011,p['ivory'],.017),(.021,p['leather'],.002)]:
            k.box('Monograph',m,(-.631,-.43,z+h),(.311,.221,t),.0006,rot=(0,0,.207*j),parent=root)
    k.lathe('Cup',p['slate'],(.583,-.308,.364),[(.027,0),(.031,.003),(.046,.076),
          (.043,.077),(.041,.075),(.036,.01)],32,parent=root)

def apply():
    s=bpy.context.scene
    assert 'Salon16.Furnishings' not in bpy.data.collections
    group('47 / Salon • stone & millwork')
    k=_Kit('Salon16')
    p=palette()
    floor_and_steps(s,p)
    piano(s,p,k)
    seating(s,p,k)
    paneling(s,p)
    bar(s,p,k)
    fireplace(s,p,k)
    wall_and_instruments(s,p,k)
    still_life(s,p,k)
    for o in s.objects:
        if o.type=='LIGHT' and (o.name in ('Bounce','Bounce.001','Bounce.002','Bounce.003')
                               or o.name.startswith(('Music | ','Salon | '))):
            o.visible_glossy=False
            o.visible_transmission=False
    camera=link(bpy.data.objects.new('LOUNGE_16',bpy.data.cameras.new('LOUNGE_16')))
    camera.location=(-1.966,9.74,1.379)
    camera.rotation_euler=(Vector((4.37,7.21,1.781))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=21.35
    camera.data.clip_end=2000
    camera.data.clip_start=.02
    camera['preview_delta_ev']=.62
    bpy.context.view_layer.update()
