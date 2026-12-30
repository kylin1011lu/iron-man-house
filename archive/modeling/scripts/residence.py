"""Malibu study. +Y inland, lounge level z=0m. Layout choices are documented in the project notes."""
from studio import *
from math import exp
import random
A=(0,18.5)
B=-4.68
U=4.72
def ramp_elevation(y):
    t=max(0.,min(1.,(49-y)/29))
    k=.15
    return B*(t*t/(2*k) if t<k else (1-k-(1-t)**2/(2*k) if t>1-k else t-k/2))/(1-k)

def init():
    global white,plinth,stone,metal,timber,glass,pane,black,lit,aqua,grass,rock,ground,sea,pave
    white=mat('Ivory | roof',(.86,.83,.74),.33)
    plinth=mat('Warm white | concrete',(.65,.63,.57))
    stone=mat('Travertine | mass',(.47,.43,.36))
    metal=mat('Brushed aluminium',(.39,.43,.43),.26,.62)
    timber=mat('Timber | value study',(.235,.15,.094),.31)
    glass=mat('Outer glass | preview',(.029,.060,.086),.135,.34,.58)
    # Preview glazing shows silhouettes outside and keeps views legible inside.
    t=glass.node_tree
    facing=t.nodes.new('ShaderNodeNewGeometry')
    facing.location=(-650,350)
    strength=t.nodes.new('ShaderNodeMath')
    strength.operation='MULTIPLY_ADD'
    strength.inputs[1].default_value=.68
    strength.inputs[2].default_value=.145
    strength.location=(-330,360)
    t.links.new(facing.outputs['Backfacing'],strength.inputs[0])
    t.links.new(strength.outputs[0],next(n for n in t.nodes if n.type=='MIX_SHADER').inputs[0])
    pane=mat('Clear panels | preview',(.15,.25,.28),.18,.2,.89)
    black=mat('Graphite',(.05,.062,.062),.33,.27)
    lit=mat('Light / slots',(1,.82,.56),glow=3)
    aqua=mat('Pool | mass',(.14,.47,.52),.14,.17)
    grass=mat('Planting | mass',(.085,.122,.069))
    rock=mat('Cliff | mass',(.35,.30,.23),.96)
    ground=mat('Dune | mass',(.222,.201,.151))
    sea=mat('Sea | datum',(.092,.22,.28),.23,.2)
    pave=mat('Drive',(.28,.255,.22))

def rail(label,path,z,h=1.02):
    strip(label+'.Glass',path,z+.045,z+h,pane)
    rod(label+'.Cap',[(x,y,z+h) for x,y in path],.031,metal)
    for x,y in path[::9]:box(label+'.Clip',(x,y,z+.06),(.065,.08,.12),metal)

def glazing(label,path,lo,hi,step=2.9,top=None,m=None,edge=.026):
    high=top if top is not None else path
    strip(label+'.Panes',path,lo,hi,m or glass,top=high)
    def elev(z,p):return z(*p) if callable(z) else z
    for v,z in [(path,lo),(high,hi)]:
        rod(label+'.Sill',[(x,y,elev(z,(x,y))) for x,y in v],.046,metal)
    acc=0
    for i,(p,q) in enumerate(zip(path,high)):
        if i:acc+=(Vector(p)-Vector(path[i-1])).length
        if i in (0,len(path)-1) or acc>=step:
            rod(label+'.Mullion',[(*p,elev(lo,p)),(*q,elev(hi,q))],edge,metal)
            acc=0

def frame(name,path,z,h,m):
    for i,((x,y),(u,v)) in enumerate(zip(path,path[1:])):
        box(name,((x+u)/2,(y+v)/2,z+h/2),(sqrt((x-u)**2+(y-v)**2),.25,h),m,.015,atan2(v-y,u-x))

def portal(label,x,y,z,w,h):
    # Two fixed sidelights, pair of open leaves. A continuous walkable centre.
    for s in (-1,1):
        q=x+s*w/2
        box(label+'.Jamb',(q,y,z+h*.5),(.083,.132,h),metal,.012)
        box(label+'.Open leaf',(q,y+.46,z+h*.5),(.024,.92,h-.07),pane)
        for j in [0,1,2,3,4]:box(label+'.Rail',(q,y+.46,z+.035+j*(h-.07)/4),(.05,.92,.045),metal)
        box(label+'.Stile',(q,y+.92,z+h*.5),(.05,.06,h),metal)
        rod(label+'.Handle',[(q,y+.8,z+.85),(q-s*.08,y+.8,z+.85),(q-s*.08,y+.8,z+1.3),(q,y+.8,z+1.3)],.016,metal)
    box(label+'.Lintel',(x,y,z+h), (w+.15,.16,.09),metal,.008)

def platforms():
    group('10 / Sea terrace + main slab')
    # The front lip and the lower ribbon are different curves.
    p=[(-32,5),(-29,7),(-24.7,12.62),(-21,11.7),(-17,8.5),(-13,3.2),(-8.4,.92),(-4,.18),(0,0),(5,.24),(9,1.14),(14,3.8),(19,5.5),(26,6.6),(29.4,8.3),(27.8,11.3),(21,13),(16,14.5),(14.75,23.8),(11,30.2),(5,33),(0,33.4),(-10,34),(-24,35),(-36,32),(-40,23),(-39,15),(-35,9)]
    base=slab('01 | Main continuous slab',spline(p,8),-.86,0,plinth)
    cut(base,disk('well',*A,-1.4,4.10,2.2,None,n=112))
    bevel(base,.065)
    base.data.materials.append(timber)
    for face in base.data.polygons:
        if face.normal.z>.95: face.material_index=len(base.data.materials)-1
    rail('Balcony',spline(p[4:16],9,False),0,.95)
    # Tapered buttresses, spread and depth read from the seaward reference.
    group('11 / Six sculpted buttresses')
    for i,(x,foot,zend) in enumerate([(-8.4,-7.15,-7.6),(-5.55,-4.7,-10.1),(-2.13,-1.52,-10.8),(1.78,1.46,-10.65),(5.25,4.65,-9.85),(8.75,7.22,-7.78)]):
        y=.013*x*x
        vs=[];fs=[]
        for j in range(17):
            u=j/16
            w=.27+.39*(1-u)**.6+.17*exp(-18*u)
            xx=x+(foot-x)*(u**.52)
            yy=y+.03+(1.35 if i!=5 else .12)*(u**.38)
            z=-.72+(zend+.72)*u
            d=3.0+1.25*(1-u)
            vs.extend([(xx-w/2,yy,z),(xx+w/2,yy,z),(xx+w*.67,yy+d,z),(xx-w*.67,yy+d,z)])
            if j:
                k=(j-1)*4
                for a in range(4):
                    e=(a+1)%4
                    fs.append((k+a,k+e,k+e+4,k+a+4))
        fs.extend([(0,1,2,3),(64,65,66,67)])
        mesh('Buttress.%02d'%(i+1),vs,fs,plinth,.055,recalc=True)
    group('12 / Pool and west court')
    pool=[(-48.7,3.4),(-46,1.8),(-39.2,1.05),(-33.3,2.1),(-31.2,3.95),(-30,7.25),(-32.6,11.4),(-40.5,12.55),(-46.4,10.9),(-48.4,8)]
    pool=spline(pool,8)
    wet=spline([(-48,3.6),(-43,2),(-37.9,1.9),(-33,3.5),(-32.8,6.6),(-37.5,8),(-43,8.15),(-47.8,7.85)],8)
    o=slab('Infinity pool',pool,-2.82,.036,white)
    cut(o,slab('pool cut',wet,-1.95,.6,None))
    bevel(o,.055)
    slab('Pool datum',wet,-.22,-.12,aqua)
    slab('Pool stone plinth',[(x*.89-4.36,y*.85+1.7) for x,y in pool],-6.5,-2.80,stone,.07)
    # Pool terrace is a few steps lower. Keep the landing flush with the garden.
    for part in (o,bpy.data.objects['Pool datum'],bpy.data.objects['Pool stone plinth']):
        part.location.z-=.57
    for j in range(4):
        box('Pool landing',(-37.7,10.87+.51*j,-.57+(j+1)*.1425-.157),(4.4,.53,.314),plinth,.016)
        box('West approach',(-32.42+j*.51,7.33,-.57+(j+1)*.1425-.157),(.53,2.28,.314),white,.016)
    for k in range(5):box('Pool.Step',(-34-k*.55,6,-.67-k*.2),(.6,2.4,.2),white,.03)
    for x,y,r in [(-39.85,9.45,1.34),(-33.3,11.8,2.25),(-28.6,14.7,2.9),(-20.7,14.1,2.1),(25.1,9.6,1.54)]:
        disk('Terrace planter',x,y,-.61,r,1.61,white,.05)
        disk('Planter infill',x,y,1,r-.16,.07,grass)
    # West exterior stair curves up from the pool toward the bedroom terrace.
    cx,cy=-38.58,17.24
    n=30
    for i in range(n):
        a=-71-i*6.1
        ring('Pool stair',cx,cy,3.4,5.65,a-6.11,a,(i+1)*U/n-.165,.165,white,5)
    for r in [3.32,5.73]:
        path=arc(cx,cy,r,-71,-254,84)
        pts=[(x,y,U*i/84+.86) for i,(x,y) in enumerate(path)]
        wall=mesh('Stair spandrel',[(x,y,z+dz) for x,y,z in pts for dz in [-1.47,0]],[(i,i+1,i+3,i+2) for i in range(0,168,2)],plinth)
        wall.modifiers.new('Parapet','SOLIDIFY').thickness=.16
        rod('Stone rail',pts,.065,white)
    slab('Garden landing',spline([(-39.9,20.5),(-41.1,21.1),(-40,23.2),(-36.1,24),(-36,21)],6),U-.42,U,plinth,.05)

def well_cap(label,x,y,level,r):
    disk(label+'.Glass',x,y,level-.025,r,.035,pane)
    for rr in [r,r*.41]:rod(label+'.Ring',[(u,v,level) for u,v in arc(x,y,rr)],.055,metal,True)
    for k in range(7):
        a=k*2*pi/7
        rod(label+'.Spoke',[(x+cos(a)*rr,y+sin(a)*rr,level) for rr in [r*.41,r]],.036,metal)

def roofs():
    group('30 / Ribbon roofs + skylights')
    p=spline([(-13.72,-2.79),(-9.4,-2.45),(-1,-1.15),(6,-.13),(13,-.91),(17.6,1.2),(21.16,4.8),(20,9.4),(16,14.5),(9,17.95),(2,17.2),(-8,14.8),(-14.5,11),(-14.85,6.3),(-14.43,1.1)],10)
    # The eave rolls down toward the left; bend after cutting the true apertures.
    roof=slab('Lounge | swept canopy',p,4.1,4.58,white)
    cut(roof,disk('cut',-3.1,7.25,2.8,1.69,3,None,n=72))
    cut(roof,disk('cut',*A,2.8,4.13,3,None,n=96))
    def lift(x,y):
        if y>=6:return 0.
        dip=max(0,min(1,(6-y)/6))
        return dip*(-.85*max(0,min(1,(-x-4.8)/9.2))+.32*exp(-((x-6)/5.7)**2)-.17*exp(-((x-14)/3.8)**2))
    for v in roof.data.vertices:v.co.z+=lift(v.co.x,v.co.y)
    bevel(roof,.07)
    well_cap('Lounge oculus',-3.1,7.25,4.58,1.68)
    strip('Oculus oak liner',arc(-3.1,7.25,1.682),4.08,4.56,timber,.035,closed=True)
    for x,y in [(-10.2,.3),(12,2.52),(13.7,3.11),(15,3.92)]:
        box('Lounge clerestory',(x,y,4.60+lift(x,y)),(.64,1.65,.11),black,.045,-.27)
    # Continuous curved glass line, offset from the balcony and slightly raked.
    sill=spline([(-18,15.5),(-14.2,10.2),(-11.8,6),(-9,3.6),(-4,2.1),(2,1.76),(7,2.3),(12,3.95),(15.5,6.72),(16,9.8),(14,13.3),(12,17.6)],9,False)
    glazing('Panorama',sill,0,4.13,2.65,[(x*1.04,y-.6) for x,y in sill],edge=.025)
    # Main bedroom crescent; the atrium and stairwell go through this slab.
    group('31 / Upper crescent + atrium')
    west=[(-38.1,17.3),(-32,14.8),(-23,14.28),(-12.8,14.35),(-5.3,12.5),(-1.6,12.05),(5.3,12.95),(9.8,17.9),(11,23.5),(8,29),(3.6,30.6),(-6,30.7),(-16,32.25),(-24,36.7),(-30,40.5),(-35.2,39.5),(-39.25,30),(-39.55,22.04)]
    floor=slab('Upper gallery',spline(west,8),U-.58,U,white)
    cut(floor,disk('cut',*A,3.4,4.1,2.3,None,n=112))
    bevel(floor,.052)
    roofxy=spline([(x+.5 if i in (0,17) else x,y-.9 if i<7 else y+.6) for i,(x,y) in enumerate(west)],9)
    cap=slab('West crescent | roof',roofxy,8.31,8.89,white)
    cut(cap,disk('cut',*A,7,2.15,4,None,n=84))
    bevel(cap,.06)
    well_cap('Atrium oculus',*A,8.93,2.14)
    outline=[(-37.4,19.3),(-34,17.6),(-26.4,16.65),(-17.8,16.65),(-11.9,16.6),(-6.3,14.6),(-.55,13.3),(5.9,15.2),(8.5,19.2),(8.5,24.3),(4.8,28.05),(-5,29.2),(-16.25,30.1),(-25.1,34.9),(-30,38),(-34.1,37.2),(-37.5,27.6),(-37.4,19.3)]
    upper=spline(outline,8,False)
    glazing('Upper ribbon',upper[:21],U,8.32,3.5,edge=.021)
    glazing('Upper return',upper[22:],U,8.32,3.5,edge=.021)
    rail('Bedroom balcony',spline(west[:6],9,False),U,.87)
    for x,y in [(-33.7,30.5),(-32.2,29.6),(-30.7,28.65)]:box('West roof vents',(x,y,8.94),(.54,2.25,.12),black,.05,.42)
    # Eastern upper disc cantilevers above the drive.
    group('32 / East wing over ramp')
    wing=spline([(6.7,20.5),(12,16.3),(22.3,14.2),(32.8,15.9),(37.52,20.73),(36.31,27.6),(31,34.65),(22,37.64),(13,35.4),(7.2,30.2)],10)
    def scaled(amt):return [(21+(x-21)*amt,25+(y-25)*amt) for x,y in wing]
    slab('Guest terrace',scaled(.861),U-.56,U,plinth,.06)
    slab('East roof | perimeter',wing,8.14,8.58,white,.085)
    belt=scaled(.807)
    glazing('Guest glazing',belt+[belt[0]],U,8.15,3.15,edge=.033)
    for x,y in [(21,27),(16.9,27.4),(19,30.9)]:disk('East drum',x,y,-2,1.85,10.2,stone,.075)
    disk('East roof hatch',25.5,26,8.58,1.18,.38,metal,.06)
    for j in range(3):box('East slot',(26+j*1.55,31-.55*j,8.61),(.67,2.9,.16),black,.045,.15*j)
    group('33 / Spiral crest')
    for k in range(2):
        xy=spline([(-1.5+k*2,14.8+k*1.28),(3.84,14.46+k*1.32),(7.93,17.62+k*1.2),(8.35,20.3+k),(7.1,22.6+k)],8,False)
        path=[(x,y,8.73+(1.93-k*.57)*min(1,(i/16)**.82)) for i,(x,y) in enumerate(xy)]
        o=mesh('Crest | rising return',[(x,y,v) for x,y,z in path for v in [7.72,z]],[(i,i+1,i+3,i+2) for i in range(0,len(path)*2-2,2)],white)
        o.modifiers.new('Rib','SOLIDIFY').thickness=.38
        bevel(o,.065)

def rooms():
    import lounge
    group('20 / Entrance court + west suite')
    # Recessed entry in the landward curve; doorway remains clear.
    sill=spline([(-18,15.5),(-23,15.6),(-32.8,16.85),(-36.6,19.2),(-36.7,26),(-31.5,32),(-21,32.45),(-13.5,30.1),(-8.2,28.75),(-5.1,28.75)],6,False)
    # Leave a real opening between the ground floor and pool deck.
    glazing('Garden frontage',sill[:5],0,4.17,2.4)
    glazing('Garden side wing',sill[7:],0,4.17,2.4)
    for x,y in [sill[4],sill[7]]:
        box('Pool jamb',(x,y,2.07),(.14,.15,4.14),metal,.012)
    portal('Front pivot',-3.6,28.75,0,3,3.36)
    box('Entry header',(-3.6,28.75,3.77),(3.1,.15,.8),stone)
    glazing('Foyer',spline([(-2.1,28.75),(2,28.9),(6,28.65),(10.3,27.1),(12.4,23.4),(12,17.6)],9,False),0,4.17,2.6)
    frame('Gallery backing',[(-30.6,17.05),(-30.6,26.7),(-17,26.7),(-12.45,23.25),(-12.4,20)],0,4.18,stone)
    for x,y,r in [(-31.6,18,.45),(-13.5,17.4,.44),(-11,12.5,.43),(12.7,13.75,.58),(9.8,24.4,.58),(-8.4,23.8,.43),(-21.6,18.6,.4)]:
        disk('Drum column',x,y,0,r,4.18,plinth,.03)
    strip('West partition',spline([(-9.4,11),(-10,14),(-9,16.2),(-8.2,17.7),(-8.6,20)],7,False),0,4.2,white,.3,.04)
    box('Salon picture',(-8.88,16.34,1.75),(.17,2.13,1.52),black,.02,-.59)
    box('Salon relief',(-8.76,16.29,1.75),(.12,1.98,1.35),stone,.02,-.59)
    # Fill junctions where the lower canopy meets the crescent.
    slab('Link soffit',spline([(-22.4,12.8),(-16.6,9.4),(-9.8,11.1),(-7.5,16.4),(-17,18),(-23.6,17.8)],8),3.96,4.22,plinth,.045)
    slab('East link soffit',spline([(7.7,16.5),(11.6,12),(16.5,12.8),(16.9,16),(11.6,22.9),(6.4,20.8)],8),4.0,4.27,plinth,.045)
    group('21 / Atrium waterfall + circulation')
    # Two opposed half flights. Landing wedges also close the cut between tread and floor.
    ring('Lower vestibule',*A,.15,4.31,69.95,110.05,-.29,.29,stone,24)
    ring('Landing B',*A,2.26,4.14,270,289,-.225,.22,plinth,18)
    ring('Landing upper',*A,2.18,4.12,233,273,U-.267,.26,plinth,18)
    for label,a,b,dz,n in [('UP',70,-90,U,27),('DOWN',110,270,B,27)]:
        for i in range(n):
            start=a+(b-a)*i/n
            end=a+(b-a)*(i+1)/n
            z=dz*(i+int(dz>0))/n
            ring(label+'.%02d'%(i+1),*A,2.39,4.12,min(start,end),max(start,end)+.02,z-.115,.115,plinth,5,.014)
        for r in [2.415,4.015]:
            path=arc(*A,r,a,b,81)
            rod(label+'.Handrail',[(x,y,.925+dz*k/81) for k,(x,y) in enumerate(path)],.029,metal)
            for k in range(0,82,9):
                x,y=path[k];z=dz*k/81
                rod(label+'.Post',[(x,y,z-.04),(x,y,z+.925)],.017,metal)
    # Rim guards leave the approaches to both stair runs open.
    rail('Gallery',arc(*A,4.15,-51,230,100),U)
    rail('Middle well',arc(*A,4.16,113,267,60),0,.93)
    disk('Water bed',*A,-.32,2.37,.33,stone,.022)
    disk('Water bed rim',*A,-.02,2.21,.06,plinth)
    strip('Water screen',arc(*A,2.275,-160,119,95),.02,8.27,pane,.018)
    for x,y in arc(*A,2.28,-160,119,12):rod('Screen joint',[(x,y,0),(x,y,8.31)],.007,metal)
    disk('Water crown',*A,8.17,2.35,.12,metal,.02)
    box('Totem base',(*A,.24),(.8,.8,.48),black,.026)
    stem=[(0,18.5,.46),(-.14,18.6,1.41),(.1,18.51,2.17),(-.08,18.48,3.16),(.18,18.49,3.67)]
    rod('Atrium sculpture',stem,.116,black)
    rod('Atrium sculpture fork',[stem[3],(-.44,18.66,3.69)],.081,black)
    rr=random.Random(31)
    for j in range(200):
        ang=rr.random()*pi*2;r=rr.uniform(.55,2.09)
        disk('Pebble',r*cos(ang),A[1]+r*sin(ang),.04,rr.uniform(.048,.138),rr.uniform(.034,.092),white,.014,8)
    group('22 / Piano dais + hearth')
    # Four rounded steps, raised music alcove, fire recess.
    for j in range(4):
        disk('Music platform %d'%(j+1),5.8,6.92,j*.158,4.34-j*.31,.158,timber if j==3 else plinth,.026,96,3.95-j*.275)
    for y in [3.36,10.46]:
        disk('Alcove pier',7.8,y,0,.62,4.12,plinth,.042)
    for y in [3.84,5.87]:
        box('Fire cheek',(3.0,y,1.99),(.73,.36,3.98),stone,.065)
    box('Mantel',(3,4.855,2.78),(.8,2.44,2.56),plinth,.071)
    box('Hearth',(2.74,4.85,.682),(1.56,2.49,.12),stone,.04)
    box('Fire back',(3.31,4.85,1.11),(.12,2.09,.95),black)
    box('Ember slot',(3,4.85,.795),(.31,1.79,.075),lit,.01)
    for k in range(4):
        box('Music ceiling slot',(6.3,7.3+k*.52,4.063),(4.18-.53*k,.116,.055),lit,.01)
    for j in range(7):
        box('Foyer vertical light',(-13.5+j*.9,27.02,1.77),(.092,.125,3.03),lit,.012)
    living=lounge.build_lounge()
    living.location=(-3.25,6.58,.009)
    piano=lounge.build_piano()
    piano.location=(4.96,7.00,.639)
    piano.rotation_euler.z=-1.22
    group('23 / Bedroom + upper landing')
    box('Headboard',(-24,25.7,U+1.39),(9.35,.32,2.78),timber,.09)
    box('Bed plinth',(-24,24.07,U+.174),(3.72,3.23,.34),timber,.085)
    box('Mattress',(-24,24.07,U+.48),(3.46,2.96,.366),white,.17)
    box('Throw',(-24,23.25,U+.676),(3.61,1.48,.129),stone,.053)
    for k in [-1,1]:
        box('Pillow',(-24+k*.8,24.96,U+.769),(1.49,.74,.279),plinth,.128)
        box('Side table',(-24+k*2.52,24.8,U+.319),(1,.98,.64),timber,.042)
        disk('Bed light',-24+k*2.52,24.8,U+.64,.065,.44,metal)
        disk('Bed light shade',-24+k*2.52,24.8,U+1.06,.26,.32,lit,.014)
    frame('Bedroom return',[(-33.5,17.6),(-33.55,26.4),(-28,29.5),(-16.2,28.5),(-14.9,25.8),(-14.9,23.6)],U,3.62,plinth)
    frame('Suite screen',[(-14.88,20.12),(-14.88,16.65)],U,3.62,timber)
    box('Armchair',(-20,18.85,U+.35),(.87,.85,.54),timber,.11)
    box('Chair back',(-20,18.52,U+.77),(.91,.23,.7),stone,.095)
    disk('Window table',-21.3,18.89,U,.086,.58,metal)
    disk('Window table',-21.3,18.89,U+.58,.51,.08,timber,.025)
    for x in [-27,-24,-21]:
        for y in (20.7,24.35):disk('Diffuser',x,y,8.288,.29,.024,lit)

def garage():
    import workshop
    group('40 / Garage shell')
    front=spline([(-10.8,4.4),(-8.8,2.56),(-5.8,1.83),(0,1.38),(6,1.92),(9,2.91),(11.2,4.48)],8,False)
    outline=front+[(12.05,6.42),(12.05,21.8),(7.4,23.68),(-8.65,23.68),(-11.05,21.55)]
    slab('Garage slab',outline,B-.48,B,stone,.054)
    # Window band slants seaward. Piers divide it on the same rhythm as the exterior fins.
    def shift(pts,d):return [(x,y+d) for x,y in pts]
    strip('Spandrel below',front,B-.27,B+1.26,plinth,.205,.01,top=shift(front,-.21))
    glazing('Raked lights',shift(front,-.21),B+1.26,B+2.47,2.42,shift(front,-.456),edge=.035)
    strip('Window header',shift(front,-.456),B+2.47,-.72,stone,.16,.022,top=shift(front,-.71))
    for x in [-8.6,-5.6,-2.1,1.78,5.25,8.72]:
        y=1.36+x*x*.016
        box('Garage rib',(x,y-.245,B+1.94),(.27,.33,4.04),plinth,.035).rotation_euler.x=.175
    frame('Garage retaining',[front[0],(-11,21.76),(-8.5,23.68),(7.38,23.68),(12.03,21.75),(12.03,12.18)],B,3.96,stone)
    frame('Garage exit',[front[-1],(12,6.25)],B,3.96,stone)
    for a,b in [(-8.3,-1.1),(1.1,7.35)]:
        glazing('Workshop screen',[(a+(b-a)*i/18,13.74) for i in range(19)],B,-.88,1.7,m=pane,edge=.037)
    portal('Garage glass door',0,13.74,B,2.2,2.85)
    box('Door glass header',(0,13.74,B+3.29),(2.22,.028,.853),pane)
    for x in [-8.35,7.41]:
        box('Store partition',(x,18.56,B+1.9),(.18,9.74,3.83),stone)
    # Counter, service wall, glazing-edge reveal and workshop shelving.
    for i in range(4):
        y=6.5+i*1.65
        box('Tool cabinet',(-10.43,y,B+.55),(.92,1.6,1.1),metal,.03)
        for j in range(4):box('Cabinet reveal',(-9.96,y,B+.3+.235*j),(.033,1.44,.038),black)
        for h in [1.15,1.82,2.51]:box('Shelf',(-10.43,y,B+h),(.99,1.59,.074),timber,.017)
        for q in range(4):
            box('Service bin',(-10.42,y+.32*(q-1.5),B+1.33),(.55,.287,.264),stone if q%3 else black,.014)
    for i in range(4):
        x=2.9+i*1.19
        box('Frame division',(x,13.65,B+1.48),(.04,.04,2.94),metal)
    for j in range(6):
        x=3.1+1.4*j
        box('Service drawers',(x,13.12,B+.55),(1.34,.78,1.096),metal,.026)
        for k in range(4):
            box('Drawer line',(x,12.72,B+.27+.21*k),(1.2,.045,.033),black)
    for x in range(-9,12,2):
        box('T-bar',(x,7.2,-.933),(.096,10.2,.116),black)
        for y in [4.9,8.9]:
            box('Panel aperture',(x,y,-.996),(.62,.57,.071),metal,.033)
            for u in [-.112,.112]:box('Ceiling lamp',(x+u,y,-1.043),(.135,.5,.029),lit)
        disk('Perimeter lamp',x,2.77,-1.04,.12,.118,lit,n=16)
    for j in range(22):box('Workshop strip',(-9+.93*j,12.53,-1.012),(.13,2.43,.105),lit,.013)
    for k in range(-4,5):
        box('Mat lines',(k*.6,9.4,B+.008),(.018,3.98,.008),plinth)
        box('Mat lines',(0,9.4+k*.496,B+.008),(4.816,.018,.008),plinth)
    box('Mat',(0,9.4,B+.002),(4.82,4,.008),black)
    cars=workshop.build_cars()
    cars.location=(0,5.34,B+.012)
    desk=workshop.build_bench()
    desk.location=(-6.19,9.25,B+.018)
    desk.rotation_euler.z=-pi/2
    # Guard at the rear of the landing and two pieces visible through the door.
    frame('Stair return',[(-6,15.76),(-5.1,18),(-4.63,21.65),(-1.65,23.35),(4.35,23.36),(4.32,17.82),(4.42,15.76)],B,3.76,plinth)
    box('Print | border',(2.34,17.39,B+1.65),(1.31,.11,1.31),white,.025)
    box('Print | inset',(2.34,17.32,B+1.65),(1.12,.02,1.12),timber)
    box('Entry partition',(2.75,17.52,B+1.87),(3.22,.2,3.74),stone)
    # Entry ramp from inland grade, curved section and straight uphill leg.
    group('41 / Driveway and lamp wall')
    disk('Court',-4,46,-.56,17,.53,pave,.06,128)
    box('Porte cochere',(-3.6,34.45,-.177),(11.04,7.38,.35),plinth,.02)
    box('Approach',(13,51.25,-.253),(42,4.5,.498),pave,.036)
    disk('Island edging',-4,46,-.02,6.05,.43,plinth,.075,96)
    disk('Island',-4,46,.393,5.72,.14,grass,.05)
    for r in [7,14.5]:
        for x,y in arc(-4,46,r,n=27):disk('Paver light',x,y,.01,.155,.045,lit,.009,n=16)
    def lane(r):
        return [(12,19.25-r),(18.4,19.25-r)]+arc(18.4,19.25,r,-90,0,40)[1:]+[(18.4+r,20+i) for i in range(31)]
    def level(x,y):return ramp_elevation(y)
    outer,inner=lane(13),lane(7)
    path=outer+inner[::-1]
    def road(label,a,b,m):
        vs=[(x,y,level(x,y)+z) for z in [a,b] for x,y in (outer+inner)]
        n=len(outer); fs=[]
        for k in range(n-1):
            for i,j in [(0,n),(2*n,3*n),(0,2*n),(n,3*n)]:fs.append((k+i,k+i+1,k+j+1,k+j))
        for k in [0,n-1]:fs.append((k,k+n,k+3*n,k+2*n))
        mesh(label,vs,fs,m,.025,recalc=True)
    road('Ramp',-.31,0,pave)
    for side in [outer,inner]:
        strip('Ramp wall',side,level,lambda x,y:level(x,y)+3.6*max(.28,min(1,(41-y)/15)),stone,.18,.025)
    for x,y in lane(12.74)[:51:3]:
        disk('Wall washer',x,y,level(x,y),.128,.11,lit,n=16)
    strip('Curve ceiling',outer[:42],B+3.55,B+3.78,stone,.14)
    slab('Tunnel ceiling',outer[:42]+inner[:42][::-1],-.99,-.78,plinth,.026)

def coast():
    """Three bands of cliff relief with a carved-out envelope for the garage and ramp."""
    from mathutils import noise
    R=random.Random(1701)
    group('50 / Point Dume • terrain study')
    def sat(t):return min(1.,max(0.,t))
    def sm(v):
        u=sat(v)
        return u*u*(3-2*u)
    def f(x,y,q,z=3):
        return noise.noise(Vector((x/q,y/q,z)),noise_basis='PERLIN_NEW')
    def top(x,y):
        k=abs(x)
        g=min(1,k/17)
        shore=y+23-max(0.,k-45)*.21-.00065*k*k+3.9*sin(x*.095)+7.8*f(x,y,19)
        flank=sm((k-33)/106)*46.
        blend=sm((k-36)/51)+sm((1-y)/18)
        waves=1.85*f(x,y,11)+.77*f(x,y,4.1)+.3*f(x,y,1.42)
        crest=-.59-max(0.,5-y)*.467-min(10.5,9*exp(-((x-.6)/10.8)**2)*sm((13-y)/10))
        crest+=waves*sm((19-y)/15)+sm((k-40)/19)*1.4*waves
        cliff=sm((17-shore)/35)
        z=crest-cliff*38-flank+sm((y-48)/28)*(3+waves*1.6)-1.45*exp(-((x+17.4)/3.9)**2-((y-.39)/3.9)**2)
        # Individual erosion channels, strongest on the face.
        z+=min(1,blend)*((6.5+cliff*3)*f(x,y*.46,6.8)+4.5*f(x,y*.66,2.65)+2.9*f(x,y,1.2)+.85*f(x,y,.6))
        z+=sm((1-y)/12)*3.31*sin(x*.175+.4*sin(y*.16))
        if -49<x<-17 and -1<y<16:z=min(z,-1.58-1.1*sm((8-y)/7))
        if 12<x<31 and 4<y<13:z=min(z,-1.05)
        if -1<y<26 and -14<x<14:
            z=min(z,-5.4+max(0.,abs(x)-12.25,y-24.15)*2.6)
        if x>9 and x<33 and y<51:
            if x<18.4:
                dist=abs(y-9.25)
            elif y<19.25:
                dist=abs(sqrt((x-18.4)**2+(y-19.25)**2)-10)
            else:dist=abs(x-28.4)
            z=min(z, ramp_elevation(y)-.55+max(0,dist-3.28)*3.9)
        if -41<x<-36 and 9<y<21:z=min(z,-1.)
        if -9<x<9 and 1.1<y<7:z=max(z,-10.35+.053*x*x+.1*y) if z<-5.4 else z
        if y>25 and k<38:z=min(z,-.055)
        if y>14 and k>52: z-=sm((y-14)/34)*11
        return z
    n=540;h=332
    vs=[];fs=[]
    for j in range(h):
        for i in range(n):
            x=(i-n*.5)*.429+R.uniform(-.098,.098)
            x+=max(0.,abs(x)-61)**1.23*(.38 if x>0 else -.38)
            y=(j-133)*.455+R.uniform(-.12,.12)
            z=top(x,y)
            # Warp the escarpment in all three dimensions. Keep the building datum fixed.
            t=sm((-z-9)/12)
            dx=t*(1.25*f(x,z,4.8)+.33*f(y,z,1.27))
            dy=t*(1.54*sin(z*.49+x*.051)+3.4*f(x,z,6.6)+1.34*f(x,z,2.31))
            vs.append((x+dx,y+dy,z))
            if i and j:
                k=j*n+i
                if R.random()>.5:fs.extend([(k-n-1,k-n,k),(k-n-1,k,k-1)])
                else:fs.extend([(k-1,k-n-1,k-n),(k-1,k-n,k)])
    o=mesh('Headland | erosion study',vs,fs,rock,smooth=True)
    o.data.materials.append(ground)
    for p in o.data.polygons:
        if p.center.z>-.1 or p.center.z>-11 and p.center.y>2:p.material_index=1
    # The cove, strand and far ridge remain independent from the building.
    box('Pacific datum',(0,0,-48.5),(2200,2200,1.0),sea)
    vs=[];fs=[]
    for j in range(51):
        for i in range(215):
            x=(i-107)*4.4
            y=80+j*5+22*sin(x*.014)
            z=-54+sm((y-74)/92)*50+(j/50)**.72*(43+f(x,y,71)*49+22*f(x,y,27)+f(x,y,13)*12)
            vs.append((x,y,z))
            k=len(vs)-1
            if i and j:fs.extend([(k-216,k-215,k),(k-216,k,k-1)])
    mesh('Distant hills | silhouette',vs,fs,mat('Mountains | haze',(.29,.365,.405)),smooth=True)
    # More distant headland and a narrow strand behind the west edge of the site.
    trail=[]
    fs=[]
    for j in range(24):
        for i in range(75):
            x=-303+4*i
            y=60+12*sin(.021*x)+6*f(x,0,27)+3.2*j
            z=-50+j*.95+max(0,j-5)*(.29+f(x,y,21))
            trail.append((x,y,z))
            if j and i:
                k=len(trail)-1
                fs.append((k-76,k-75,k,k-1))
    mesh('Western strand',trail,fs,stone,smooth=True)
    group('51 / Boulder and planting proxies')
    def scatter(label,items,m):
        verts=[];faces=[]
        for x,y,z,r,h in items:
            b=len(verts);s=R.uniform(.55,1.08)
            for j in range(6):
                v=j/5
                for i in range(9):
                    u=(i+j*.37)*2*pi/9
                    w=r*R.uniform(.74,1.22)*(.055+sin(pi*v)**.62)
                    verts.append((x+w*cos(u),y+w*s*sin(u),z+h*(v-.41+R.uniform(-.065,.065))))
                    if j:
                        k=b+9*j+i
                        l=b+9*j+(i+1)%9
                        faces.extend([(k-9,l-9,l),(l,k,k-9)])
            faces.append([b+i for i in reversed(range(9))]);faces.append([b+45+i for i in range(9)])
        if verts:return mesh(label,verts,faces,m,smooth=True)
    rocks=[];plants=[]
    for i in range(2900):
        x=R.uniform(-105,105);y=R.uniform(-58,42);z=top(x,y)
        if -51<z<-43:
            r=R.uniform(.25,2.55)
            rocks.append((x,y,z,r,r*R.uniform(1.18,2.1)))
        if -15<z<-.4 and (y<0 or abs(x)>52 or (x< -16 and y<7) or (x>31 and y<15)) and f(x,y,9)>-.25 and not (-50<x<-26 and y>-.5):
            for j in range(13):
                a,b=x+R.uniform(-1.25,1.25),y+R.uniform(-.89,.89)
                r=R.uniform(.14,.66)
                plants.append((a,b,top(a,b)+.05,r,r*1.18))
    scatter('Shore outcrops',rocks,stone)
    scatter('Coastal scrub',plants,grass)
    # Keep the vertical planted profile legible in the reference cameras.
    def palm(x,y,z,h,lean):
        path=[(x+lean*u*u,y+.38*sin(pi*u),z+u*h) for u in (i/16 for i in range(17))]
        rod('Palm | bole',path,.15,timber)
        x+=lean;z+=h
        vv=[];ff=[]
        for i in range(23):
            angle=i*2.399
            d=R.uniform(1.85,3.25)
            drop=R.uniform(.66,3.4)
            for j in range(14):
                t=j/13;u=t*d
                a=angle+t*.23
                w=(sin(pi*t)**.7)*.347+.012
                zz=z+2.67*t-drop*t*t*1.71
                for side in [-1,0,1]:
                    vv.append((x+u*cos(a)+side*w*sin(a),y+u*sin(a)-side*w*cos(a),zz-abs(side)*w*.67))
                if j:
                    a=len(vv)-6
                    ff.extend([(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)])
        mesh('Palm | leaves',vv,ff,grass,smooth=True)
    palm(-17.4,.39,top(-17.4,.39)-.23,12.43-top(-17.4,.39),-.74)
    palm(-16.25,1.34,top(-16.25,1.34)-.23,11.93-top(-16.25,1.34),-.66)
    palm(-39.85,9.45,1.04,9.52,1.12)
    palm(25.1,9.6,1,9.7,1.37)
    palm(23.7,9.1,1,7.95,-.28)
    palm(-3.82,46,.52,10.12,.64)
    scatter('Cypress',[(x,y,top(x,y)+3.33,1.07,h) for x,y,h in [(-46,20,12.8),(-42,25,13),(-47,24,10.2),(-23.7,43.4,13.6),(35,35,8.4),(37.5,38,9.3)]],grass)
    scatter('Planter crowns',[(-28.2,14.75,1.32,1.9,1.69),(-20.7,14,1.16,1.43,1.7),(-33.2,12,1.18,1.97,3.1)],grass)
    group('24 / Living room • carved return')
    scatter('Glacial boulders',[(-7.9,9.92,.05,1.02,1.04),(2.28,9.64,.2,.77,1.24),(2.12,4.64,.31,.72,1.12),(-8.73,6.61,.2,.9,1.44)],stone)
    # Backing and bar belong to the upper side of the music gallery.
    strip('Gallery return',spline([(3.74,15.0),(3.54,13.6),(3.35,11.65),(5.58,11.16),(8.6,10.79),(10.6,8.91),(10.6,5.57)],10,False),0,4.15,stone,.22,.045)
    for z in [1.30,1.91,2.48,3.07]:
        box('Bar shelf',(6.31,10.5,z),(3.32,.61,.126),metal,.022,-.121)
        box('Bar light',(6.31,10.32,z-.067),(3.31,.066,.035),lit,.01,-.121)
    for k in range(3):box('Bar vertical',(5.05+k*1.4,10.75,1.56),(.085,.11,3.07),black)
    ledge=spline([(-7.5,6.01),(-8.13,7.95),(-8.13,10.7),(-7.65,12.66),(-8.15,14.46)],9,False)
    strip('West gallery wall',ledge,0,3.38,plinth,.37,.078)
    box('Living room artwork',(-7.81,8,1.73),(.15,2.75,1.53),stone,.03)
    strip('Gallery fascia',spline([(-10,5.4),(-7.5,6.04),(-6.88,8.6),(-6.11,11.04),(-5.38,14.25),(-5.95,16.9)],9,False),3.01,4.11,white,.18,.029)
    slab('Soffit | west return',spline([(-10.9,5.51),(-7.4,6.26),(-6.78,8.56),(-6,11.04),(-5.3,14.24),(-8,16),(-13.4,11.3)],9),3.025,3.29,timber,.035)
