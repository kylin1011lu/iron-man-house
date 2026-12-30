"""Type 42, first series. +Y forward, origins midway between axles.

Dimensions after Audi R8 2007 UK catalogue p.32. The shoulder, side blade,
grille and daylight opening follow GARAGE_BEAMS and GARAGE_AXIS.
"""
from math import pi, sin, cos, sqrt, exp, hypot
import bpy
from workshop import _Parts, _sample


def seq(a, b, n):
    return [a+(b-a)*i/n for i in range(n+1)]


def curve(points, n=5):
    cols = [[(j, x) for j, x in enumerate(col)] for col in zip(*points)]
    return [tuple(_sample(col, u) for col in cols)
            for u in seq(0,len(points)-1,(len(points)-1)*n)]


def mix(a,b,t):
    return a + t*(b-a)


def sat(t):
    return max(0,min(t,1))


def table(data):
    xs, *cols = zip(*data)
    channels = [list(zip(xs,c)) for c in cols]
    return lambda y: tuple(_sample(c,max(y,xs[0])) for c in channels)


class Parts(_Parts):
    def __init__(self,root,palette):
        super().__init__(root)
        self.finishes=palette

    def finish(self, label):
        name='R8 | '+label
        geo=bpy.data.meshes.new(name)
        geo.from_pydata(self.vertices,[],self.faces)
        for k in self.palette:
            geo.materials.append(self.finishes[k])
        for f,(k,smooth) in zip(geo.polygons,self.info):
            f.material_index=k
            f.use_smooth=smooth
        geo.update()
        obj=bpy.data.objects.new(name,geo)
        self.root.users_collection[0].objects.link(obj)
        obj.parent=self.root
        super().__init__(self.root)

    def oval(self,center,radii,mat,n=24):
        x,y,z=center
        a,b,c=radii
        self.strip([[(x+a*cos(v)*cos(u), y+b*cos(v)*sin(u), z+c*sin(v))
                     for u in seq(0,2*pi,n)[:-1]]
                    for v in seq(-1.56,1.56,12)],mat,wrap=True,cap=True)


# Effective station, half-width, deck centre, inner shut line, crown of wing,
# shoulder break height, return at skirt. End sections wrap into the bumpers.
REAR, FRONT = -2.107,2.324
section=table([
    (REAR, .881,.817,.816,.810,.735,.174),
    (-2.055,.902,.873,.868,.853,.765,.152),
    (-1.9, .927,.891,.887,.875,.797,.123),
    (-1.59,.951,.899,.898,.904,.823,.113),
    (-1.28,.953,.899,.899,.921,.827,.111),
    (-1.00,.938,.896,.896,.908,.812,.111),
    (-.68, .913,.89,.891,.886,.794,.111),
    (-.44, .895,.884,.881,.867,.776,.111),
    ( .07, .89,.867,.857,.848,.758,.111),
    ( .61, .899,.847,.839,.837,.747,.111),
    ( .95, .923,.835,.825,.841,.754,.111),
    (1.23, .943,.822,.803,.846,.761,.111),
    (1.45, .941,.795,.773,.829,.748,.112),
    (1.68, .929,.753,.733,.794,.701,.115),
    (1.94, .913,.704,.686,.738,.638,.131),
    (2.19, .895,.651,.636,.691,.595,.141),
    (2.29, .887,.615,.611,.673,.58,.142),
    (FRONT,.884,.569,.575,.650,.573,.142),
])
AXLES=((-1.325,.344,.382),(1.325,.334,.371))


def wrap(y,t):
    # Round the ends in plan while keeping the axle centres fixed.
    return (y - sat((y-1.734)/(FRONT-1.734))*(.17*t*t+.26*t**4+.06*t**8)
            + sat((-y-1.759)/(-REAR-1.759))*(.093*t*t+.133*t**6+.052*t**12))


def crown(y,t,sec=None):
    w,c,h,f,e,_=sec or section(y)
    rise=f-h
    pts=((0,c),(.31,mix(c,h,.22)),(.53,mix(c,h,.82)),(.574,h),
         (.592,h+rise*.055),(.68,h+rise*.49),(.8,f-rise*.025),
         (.835,f),(.9,mix(f,e,.100)),(.95,mix(f,e,.327)),
         (.984,mix(f,e,.658)),(1,e))
    return w*t,wrap(y,t),_sample(pts,t)


def minimum(y,base):
    for axle,r,arch in AXLES:
        d=abs(y-axle)
        if d<arch:
            return r+sqrt(arch*arch-d*d)
        if d<arch+.016:
            return mix(r,base,(d-arch)/.016)
    return base


def flank(y,z,sec=None):
    w,_,_,_,e,base=sec or section(y)
    u=sat((e-z)/(e-base))
    relief=_sample(((0,0),(.052,.004),(.112,.007),(.141,.003),
                    (.21,-.010),(.52,-.028),(.763,-.048),(.811,-.050),
                    (.86,-.026),(.909,-.019),(.965,-.020),(1,-.054)),u)
    # Fold above lower sill flattens out near the arches.
    fade=sat((abs(y)-.72)*3.8)
    relief=mix(relief,-.023*u**2-.039*u**10,fade)
    dist=min(hypot(y-a,max(0,z-r))-rad for a,r,rad in AXLES)
    return w+relief+(.008+.007*u)*exp(-(dist/.066)**2)


def skin(p):
    ys=set(seq(REAR,FRONT,175))
    for a,r,b in AXLES:
        for sg in (-1,1):
            ys.update(a+sg*b*cos(u) for u in seq(0,pi/2,29))
            ys.update(a+sg*(b+u) for u in seq(0,.016,8))
    ys=sorted(set(round(y,7) for y in ys))
    rows,lip,liner=[],[],[]
    for y in ys:
        sec=section(y)
        w,c,h,f,e,base=sec
        bottom=minimum(y,base)
        side=wrap(y,1)
        # Sink the deck below the windows. This opening carries through the
        # reflection of the dashboard and the rear engine glass.
        top=[]
        for q in seq(0,1,48):
            x,a,z=crown(y,q,sec)
            depth=sat((y+1.759)/.18)*sat((1.125-y)/.425)
            depth*=sat((.836-q)/.105)
            # The engine recess must clear the inner shoulder of the rear tyre.
            if y<-.9:
                depth*=1-sat((x-.533)/.102)
            top.append((x,a,z-depth*.418))
        lower=[(flank(y,z,sec),side,z) for z in seq(e,bottom,26)[1:]]
        x,_,z=lower[-1]
        rows.append(top+lower+[(x-.004,side,z-.003),(x-.018,side,z-.003)])
        lip.append([(x-.018,side,z-.003),(x-.060,side,z+.001),(.546,side,z+.002)])
        liner.append([(.546,side,z+.002),(.546,side,.12)])
    for s in (-1,1):
        for data,key in ((rows,'paint'),(lip,'black'),(liner,'recess')):
            p.strip([[(s*x,y,z) for x,y,z in row] for row in data],key,flip=s<0)
    p.box((0,0,.155),(1.12,3.76,.081),'black')
    p.finish('Aluminium shell and return lips')


def facepoint(end,x,z,d=0):
    y=FRONT if end==1 else REAR
    sec=section(y)
    w,_,_,_,e,base=sec
    t=min(1,abs(x)/flank(y,z,sec))
    h=crown(y,t,sec)[2]
    u=sat((h-z)/(h-base))
    bow=_sample(((0,0),(.14,.014),(.4,.020),(.72,0),(.86,-.026),(.93,-.014),(1,-.038)),u)
    return x,wrap(y,t)+end*(bow*(1-t**5)+d),z


def bumpers(p):
    for end,y in ((1,FRONT),(-1,REAR)):
        sec=section(y)
        base=sec[-1]
        for s in (-1,1):
            rows=[]
            for q in seq(0,1,72):
                h=crown(y,q,sec)[2]
                row=[facepoint(end,s*q*flank(y,z,sec),z) for z in seq(h,base,28)]
                x,v,z=row[-1]
                row.extend([(x,v-end*.014,z-.007),(x*.935,v-end*.12,z-.011)])
                rows.append(row)
            p.strip(rows,'paint',flip=s==end)
            p.strip([[(x,v,z) for x,v,z in (row[-1],(row[-1][0],end*max(1.728,abs(row[-1][1])-.22),.139))]
                     for row in rows],'black')
    # The thin chin below all three intakes spans the rounded corners.
    for s in (-1,1):
        p.strip([[facepoint(1,s*x,z,d) for d,z in
                 ((-.042,.17),(.016,.161),(.022,.153),(.019,.137),(-.031,.128))]
                 for x in seq(0,.788,66)],'paint',wrap=True,cap=True,flip=s==1)
        p.strip([[facepoint(1,s*x,z,d) for d,z in
                 ((-.03,.137),(.021,.138),(.023,.131),(.013,.124),(-.092,.117))]
                 for x in seq(0,.777,64)],'black',wrap=True,cap=True,flip=s==1)
    p.finish('Front and rear valances')


# The brightwork and cores follow the rounded bumper surface, including the
# sweep round to the flank. Each station is height, inner and outer width.
def inset(p,end,s,stations,key='recess',edge='black',radius=.007):
    limits=table(stations)
    def surface(u,z,d=.005):
        l,r=limits(z)
        return facepoint(end,s*mix(l,r,u),z,d)
    rows=[[surface(u,z) for u in seq(0,1,30)]
          for z in seq(stations[0][0],stations[-1][0],20)]
    p.strip(rows,key,flip=s==end)
    rim=rows[0][:-1]+[row[-1] for row in rows[:-1]]+rows[-1][:0:-1]+[row[0] for row in rows[::-1]]
    p.pipe(rim,radius,edge,8)
    return surface


def badge(p,end):
    for i in range(4):
        x=(i-1.5)*.056
        if end==1:
            ring=[]
            for v in seq(0,2*pi,42):
                X=x+.0345*cos(v)
                y=2.279+.034*sin(v)
                _,Y,Z=crown(y,abs(X)/section(y)[0])
                ring.append((X,Y+.004,Z+.006))
        else:
            ring=[facepoint(-1,x+.033*cos(v),.685+.033*sin(v),.006) for v in seq(0,2*pi,42)]
        p.pipe([(x,y-.004*end,z-.004) for x,y,z in ring],.0056,'darkmetal')
        p.pipe(ring,.0047,'chrome')


def fascia(p):
    main=[(.184,-.315,.315),(.193,-.344,.344),(.219,-.362,.362),
          (.491,-.400,.400),(.535,-.390,.390),(.552,-.362,.362)]
    g=inset(p,1,1,main,'recess','darkmetal',.009)
    for z in seq(.209,.53,11):
        p.pipe([g(u,z,.012) for u in seq(0,1,28)],.0055,'black',6)
    for u in seq(.033,.967,22):
        p.pipe([g(u,z,.008) for z in seq(.19,.545,13)],.003,'darkmetal',6)
    p.strip([[g(u,z,.021) for u in seq(.144,.856,26)] for z in (.311,.407)],
            'black',flip=True)
    p.pipe([g(u,.401,.023) for u in seq(.144,.856,24)],.0025,'darkmetal')
    p.strip([[g(u,z,.022) for u in seq(.599,.689,5)] for z in (.464,.482)],
            'alloy',flip=True)
    for s in (-1,1):
        intake=[(.195,.457,.707),(.204,.441,.758),(.247,.438,.801),
                (.391,.467,.837),(.452,.487,.844),(.462,.503,.818)]
        f=inset(p,1,s,intake)
        for u in seq(.055,.945,17):
            p.pipe([f(u,z,.007) for z in seq(.22,.446,12)],.0018,'black',5)
        for z in (.257,.328,.399):
            p.strip([[f(u,z+dz,d) for d,dz in ((.007,-.011),(.026,-.003),(.027,.003),(.007,.014))]
                     for u in seq(0,1,26)],'black',wrap=True,cap=True,flip=s<0)
            p.pipe([f(u,z+.002,.026) for u in seq(0,1,24)],.002,'darkmetal',6)
        light=[(.480,.457,.802),(.488,.449,.835),(.518,.462,.857),
               (.558,.488,.856),(.579,.527,.849),(.599,.600,.835),(.62,.739,.807)]
        lamp=inset(p,1,s,light,'black','darkmetal',.005)
        for x,z,rad in ((.542,.531,.034),(.655,.543,.045)):
            # Vanes in the silvered reflector bowl.
            for a in seq(0,2*pi,26)[:-1]:
                p.pipe([facepoint(1,s*(x+rad*r*cos(a)),z+rad*r*sin(a),d)
                        for r,d in ((.51,.01),(.78,.011),(.965,.012))],.0013,'alloy',5)
            for r,d,key in ((1,.011,'chrome'),(.88,.014,'darkmetal'),(.67,.017,'alloy')):
                p.pipe([facepoint(1,s*(x+rad*r*cos(v)),z+rad*r*sin(v),d) for v in seq(0,2*pi,26)],
                       .004,key,7)
            p.oval(facepoint(1,s*x,z,.024),(.020,.017,.020),'lens',16)
        p.pipe([lamp(u,.488+.019*u**4,.013) for u in seq(.012,.985,27)],.0025,'alloy',6)
        for u in seq(.055,.96,12):
            a=lamp(u,.491+.019*u**4,.017)
            p.rod(a,(a[0],a[1]+.005,a[2]),.0056,'white',9)
        for u in seq(.652,.923,13):
            p.pipe([lamp(u,z,.012) for z in seq(.508,.574,6)],.0022,'darkmetal',5)
        p.pipe([lamp(.975,z,.015) for z in seq(.514,.580,8)],.005,'amber')
        p.pipe([lamp(u,.582+.023*u,.015) for u in seq(.39,.995,16)],.003,'alloy',6)
        # Thin clear shell over the optical assembly.
        for sign in (-1,1):
            p.strip([[lamp(u,z,.028+sign*.0008+.011*sin(pi*u)*sin(pi*t))
                      for u in seq(.004,.996,24)] for t in seq(0,1,18)
                      for z in [.481+.137*t]],'cover',flip=s==sign)
    badge(p,1)
    p.finish('Single frame, V8 intakes and xenon optics')
    for s in (-1,1):
        rear=[(.319,.446,.691),(.329,.409,.775),(.414,.409,.828),
              (.563,.431,.85),(.575,.45,.845)]
        vent=inset(p,-1,s,rear)
        for z in seq(.352,.543,4):
            p.pipe([vent(u,z,.016) for u in seq(0,1,22)],.009,'darkmetal',8)
        inset(p,-1,s,[(.601,.47,.828),(.616,.424,.853),(.701,.439,.858),(.728,.47,.831)],
              'red','black')
        for a in (.555,.735):
            p.pipe([facepoint(-1,s*(a+.068*pow(abs(cos(v)),.45)*(1 if cos(v)>=0 else -1)),
                        .681+.029*pow(abs(sin(v)),.48)*(1 if sin(v)>=0 else -1),.011)
                    for v in seq(0,2*pi,32)],.006,'red')
        for z,mat in ((.626,'darkmetal'),(.628,'alloy')):
            p.pipe([facepoint(-1,s*x,z,.013) for x in seq(.454,.825,26)],.004,mat)
        for x in (.573,.675):
            for d,r,key in ((.042,.048,'alloy'),(.044,.041,'recess')):
                point=facepoint(-1,s*x,.245,d)
                p.rod((point[0],point[1]+.145,point[2]),point,r,key,32)
    inset(p,-1,1,[(.358,-.263,.263),(.372,-.293,.293),(.518,-.294,.294),
                  (.533,-.274,.274)],'darkmetal','paint',.009)
    inset(p,-1,1,[(.132,-.536,.536),(.164,-.687,.687),(.24,-.688,.688),
                  (.304,-.599,.599),(.31,-.525,.525)],'black','darkmetal',.005)
    for x in seq(-.389,.389,4):
        p.strip([[(x+dx,y,z) for y,z in ((-1.899,.133),(-2.037,.133),(-2.102,.178),
                                         (-2.109,.205),(-1.899,.195))] for dx in (-.005,.005)],
                'black',wrap=True,cap=True,smooth=False,flip=True)
    badge(p,-1)
    p.finish('Rear lamp lenses, vents and four exhausts')

# Central station, height, the drip rail position in section and in plan.
# A single rail drives both the glasshouse and the fastback buttresses.
BACK, FORWARD = -1.909,1.268
roof=table([
    (BACK,.890,.686,.014,.058),
    (-1.799,.939,.698,.030,.044),
    (-1.476,1.026,.707,.034,.042),
    (-1.16,1.123,.698,.029,.044),
    (-.834,1.194,.666,.009,.046),
    (-.581,1.231,.631,0,.044),
    (-.251,1.249,.626,-.023,.043),
    (-.049,1.238,.640,-.055,.046),
    (.17,1.195,.662,-.098,.052),
    (.315,1.142,.681,-.132,.052),
    (.69,.999,.718,-.177,.05),
    (1.071,.866,.761,-.196,.033),
    (FORWARD,.82,.786,-.199,.012),
])


def canopy(y,u):
    h,w,shift,drop=roof(y)
    x=w*u
    a=y+shift*u*u
    sec=section(a)
    floor=crown(a,x/sec[0],sec)[2]
    factor=sat(min((y-BACK)/.196,(FORWARD-y)/.175))
    z=max(floor,h-drop*(u*u*.74+u**10*.26))
    return x,a,mix(floor,z,factor*(2-factor))+.001


def window(y,v):
    # v=0 at upper rail, v=1 at belt. The pane returns inside the
    # shoulder crown to meet the quarter and the door in a single arc.
    x,a,z=canopy(y,1)
    sec=section(a)
    w=sec[0]
    b=sat(min((y-BACK)/.17,(FORWARD-y)/.3))
    end=mix(x,.881*w,b)
    h=crown(a,end/w,sec)[2]-.0025
    u=mix(x,end,v)+.026*sin(pi*v)*b
    return u,a,mix(z,h,v)+.005*sin(pi*v)


def cabin(p):
    black='black'
    for s in (-1,1):
        def wind(y,u):
            x,a,z=canopy(y,u)
            return (s*x,a,z)
        def pane(y,v):
            x,a,z=window(y,v)
            return (s*x,a,z)
        for y0,y1,xmax,key in ((BACK,-1.78,1,'paint'),(-1.78,-.664,.77,'glass'),
                              (-.664,.169,1,'paint'),(.169,1.243,.975,'glass'),
                              (1.243,FORWARD,1,'paint')):
            p.strip([[wind(y,u) for u in seq(0,xmax,22)] for y in seq(y0,y1,33)],
                    key,flip=s<0)
            if xmax<1:
                p.strip([[wind(y,u) for u in seq(xmax,1,10)] for y in seq(y0,y1,33)],
                        'paint',flip=s<0)
                for y in (y0,y1):
                    p.pipe([wind(y,u) for u in seq(0,xmax,37)],.005,black)
                p.pipe([wind(y,xmax) for y in seq(y0,y1,38)],.007,black)
        # Rounded corners of the side aperture and inclined A and B posts.
        def limits(v):
            corner=.052*exp(-v*24)
            return [BACK,-1.287+.088*(1-v)**5+.023*v**5,
                    -.591+corner-.029*v,-.412+corner-.082*v,
                    -.39+corner-.082*v,1.064-.771*exp(-v*9)-.025*v**12, FORWARD]
        for i,key in enumerate(('paint','blade','glass','black','glass','paint')):
            grid=[]
            for v in seq(0,1,32):
                l,r=limits(v)[i:i+2]
                n=52 if i==4 else 25
                grid.append([pane(y,v) for y in seq(l,r,n)])
            p.strip(grid,key,flip=s>0)
            if key=='glass':
                for cut in (grid[0],grid[-1],[r[-1] for r in grid],[r[0] for r in grid]):
                    p.pipe(cut,.005,black)
        # Rear engine bay cooling vanes.
        for y in seq(-1.68,-.957,14):
            p.pipe([wind(y,u) for u in seq(.797,.931,9)],.011,'black')
    p.finish('Roof arch, aluminium pillars and tinted glazing')


def shutlines(p):
    for s in (-1,1):
        def side(y,z,d=.003):
            return (s*(flank(y,z)+d),wrap(y,1),z)
        def wing(y,u,d=.002):
            x,a,z=crown(y,u)
            return s*(x+d),a,z+d
        def wrapover(y):
            return [wing(y,u,.001) for u in seq(.875,1,16)]
        def border(z):
            t=sat((z-.158)/.63)
            return -.317-.289*t+.014*sin(t*pi),-.883-.129*t+.025*sin(pi*t)
        blade=[]
        for z in seq(.16,.79,38):
            y1,y0=border(z)
            blade.append([side(y,z,.008+.018*sin(t*pi)*sin((z-.16)*pi/.64))
                          for t in seq(0,1,23) for y in [mix(y0,y1,t)]])
        # The blade continues across the rolled shoulder into the quarter glass.
        for u in seq(1,.864,15):
            row=[]
            for t in seq(0,1,23):
                y=mix(mix(-1.012,-1.284,(1-u)/.136),-.606,t)
                row.append(wing(y,u,.004))
            blade.append(row)
        p.strip(blade,'blade',flip=s<0)
        p.pipe([row[-1] for row in blade],.004,'black')
        p.pipe([row[0] for row in blade],.003,'black')
        # Recess ahead of intake and the shallow character crease.
        p.strip([[side(border(z)[0]+u,z,.006) for u in (.005,.011+.059*sin(pi*k),.019+.058*sin(pi*k))]
                 for k in seq(0,1,24) for z in [.24+.454*k]],'recess',flip=s<0)
        p.pipe(wrapover(.853)+[side(y,z,.001) for y,z in curve([
             (.854,.709),(.85,.547),(.818,.272),(.787,.21),(.704,.193),(.184,.193),(-.318,.194)],9)],
             .0031,'black',6)
        p.pipe([side(y,.645+.038*(.65-y),.001) for y in seq(-.449,.207,31)],.002,'darkmetal')
        p.pipe([side(y,.160,.009) for y in seq(-.906,.929,70)],.009,'alloy')
        p.pipe([side(y,.133,.003) for y in seq(-.906,.929,70)],.009,'black')
        p.pipe([side(y,z,.0009) for y,z in curve([(1.553,.629),(1.666,.618),(1.87,.591),
                (2.114,.57),(2.324,.548)],8)]
               +[facepoint(1,s*x,.548,.002) for x in seq(.882,.852,8)],.0022,'darkmetal',6)
        p.pipe([side(y,z,.0009) for y,z in curve([(-1.52,.684),(-1.683,.674),(-1.871,.615),
                (-2.107,.586)],8)]
               +[facepoint(-1,s*x,.586,.002) for x in seq(.879,.845,8)],.002,'darkmetal',6)
        p.pipe([wing(y,.576,.0007) for y in seq(1.179,2.299,37)],.0024,'black',6)
        p.pipe([wing(y,.694,.0008) for y in seq(-2.047,-1.877,17)],.0024,'black',6)
        p.pipe([side(y,.694,.008) for y in seq(-.451,-.307,12)],.011,'darkmetal')
        p.pipe([side(y,.702,.018) for y in seq(-.45,-.315,12)],.009,'alloy')
        # Integrated mirror arms and silver cap.
        p.pipe(curve([(s*.86,.701,.818),(s*.876,.694,.875),(s*.92,.679,.914)],7),.022,'black')
        p.oval((s*.937,.648,.949),(.103,.084,.059),'paint')
        p.oval((s*.938,.608,.941),(.102,.057,.052),'black')
        p.oval((s*.938,.578,.944),(.096,.033,.046),'chrome')
        p.pipe([(s*(.938+.1*sin(v)),.649+.082*cos(v),.937) for v in seq(-.66,1.47,15)],.005,'white')
        if s==1:
            # Brushed circular fuel cap sits flush on the right blade.
            center=window(-.846,.593)
            def cap(r,t,d):
                return center[0]+d-.44*r*sin(t),center[1]+r*cos(t),center[2]+.892*r*sin(t)
            p.strip([[cap(r,t,d) for t in seq(0,2*pi,40)[:-1]] for r,d in
                     ((.072,-.042),(.074,.006),(.071,.011),(.069,.013),(.004,.013))],
                    'alloy',wrap=True,cap=True)
            p.pipe([cap(.062,t,.014) for t in seq(0,2*pi,42)],.002,'darkmetal',6)
            for t in seq(0,2*pi,8)[:-1]:
                p.rod(cap(.055,t,.012),cap(.055,t,.016),.0028,'darkmetal',8)
    p.finish('Carbon side blades, mirrors and shut lines')


def cockpit(p):
    p.box((0,-.17,.773),(1.34,1.802,.148),'black')
    p.oval((0,.597,.806),(.77,.327,.076),'black')
    p.box((0,-1.217,.777),(1.09,1.044,.134),'black')
    for s in (-1,1):
        p.oval((s*.385,-.371,.745),(.226,.093,.283),'leather')
        p.oval((s*.385,-.406,1.014),(.128,.081,.105),'leather')
        p.box((s*.173,-1.199,.847),(.272,.586,.072),'darkmetal')
        for y in seq(-1.406,-1.001,4):
            p.rod((s*.04,y,.889),(s*.254,y,.889),.042,'alloy',16)
    p.pipe([(-.378+.174*sin(t),.395+.052*cos(t),.804+.165*cos(t)) for t in seq(0,2*pi,38)],
           .016,'leather')
    p.oval((-.378,.403,.804),(.074,.041,.078),'black')
    p.finish('Instrument cowl and seat backs')


def build(root,m):
    blade=m['darkmetal'].copy()
    blade.name='R8 | Carbon side blade'
    shader=blade.node_tree.nodes.get('Principled BSDF')
    blade.diffuse_color=(.013,.017,.023,1)
    shader.inputs['Base Color'].default_value=blade.diffuse_color
    shader.inputs['Coat Weight'].default_value=.61
    cover=m['lens'].copy()
    cover.name='R8 | Clear lamp cover'
    shader=cover.node_tree.nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value=1.225
    shader.inputs['Roughness'].default_value=.029
    shader.inputs['Transmission Weight'].default_value=1
    p=Parts(root,dict(m,blade=blade,cover=cover))
    skin(p)
    bumpers(p)
    fascia(p)
    cabin(p)
    shutlines(p)
    cockpit(p)
