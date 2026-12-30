"""Roadster 1.5, hardtop fitted. The two bumpers turn under the clamshells.
Axles and overhangs follow the 2008 owner's manual, pp. 2-2 and 11-15.
"""
from math import sin, cos, pi, exp, sqrt
from functools import lru_cache
import bmesh
from mathutils import Vector
from workshop import _sample
from fleet21 import Parts

BACK, NOSE = -1.899, 2.047
# Nominal station, half beam, bonnet centre, wing crest. The ends of each
# transverse station sweep back at both bumpers, leaving a continuous crown.
SECTIONS = [
    (BACK,.743,.838,.802),(-1.877,.759,.842,.804),(-1.83,.785,.831,.804),
    (-1.71,.828,.811,.808),(-1.51,.861,.81,.828),(-1.22,.875,.818,.837),
    (-.965,.867,.824,.833),(-.738,.845,.821,.82),(-.50,.813,.792,.791),
    (-.185,.795,.747,.755),(.17,.794,.737,.746),(.50,.8,.742,.749),
    (.76,.819,.751,.753),(.965,.835,.738,.754),(1.17,.842,.706,.745),
    (1.414,.839,.648,.716),(1.632,.827,.584,.667),(1.83,.796,.535,.601),
    (1.983,.751,.492,.534),(2.025,.727,.462,.495),(NOSE,.705,.420,.455)
]
STATIONS = tuple([ (v[0],v[i]) for v in SECTIONS ] for i in (1,2,3))
AXLES = ((-1.176,.321,.351),(1.176,.308,.338))


def steps(n, a=0., b=1.):
    return [a+(b-a)*k/n for k in range(n+1)]


def mix(a,b,t):
    return a+(b-a)*t


def ease(t):
    t = max(0.,min(t,1.))
    return (3.-2.*t)*t*t


def sweep(y):
    return .173*ease((-y-1.54)/.359)-.286*ease((y-1.515)/.532)


@lru_cache(None)
def cross_section(y):
    w,h,c = (_sample(s,y) for s in STATIONS)
    # At each end control the corner radius in *actual* metres. Nominal
    # stations already include sweep, which compresses the quarter panel.
    if y > 1.515:
        e = y+sweep(y)-1.515
        w = .834-.064*e-1.87*e**2
    elif y < -1.54:
        e = -y-sweep(y)-1.54
        w = .858-.111*e-2.73*e**2
    return w,h,c


def top(u,y,dz=0.):
    w,h,c = cross_section(y)
    t = abs(u)
    crown = _sample([(-.48,.095),(0,0),(.38,.07),(.52,.195),(.705,.76),(.816,1.),(.927,.76),(1.,.44)],t)
    z = h+(c-h)*crown
    if t>.816:
        v = (t-.816)/.184
        z = c-.046*(1.-sqrt(max(0,1.-.987*v*v)))
    # Three slight intersections of the air extractor with the hood.
    if 1.17<y<1.6 and t<.58:
        for y0 in (1.27,1.366,1.462):
            z -= .009*exp(-((y-y0+.26*t*t)/.031)**2)*ease((.556-t)/.16)
    return Vector(((w-.009)*u, y+sweep(y)*(.45*t*t+.55*t**4), z+dz))


def side(sign,y,z,offset=0.):
    w,_,c = cross_section(y)
    v = c-.046*(1.-sqrt(.013))-z
    # Bulging wheel shoulders blend into the pressed door blade.
    x = w-.009+.020*(1-exp(-max(0,v)*14.))-.123*v*v
    door = ease((.95-abs(y))/.50)
    x -= door*(.050*ease((.664-z)/.34)+.014*ease((.34-z)/.058))
    x -= (.034*ease((.297-z)/.168))*(1-door)
    x += door*.009*exp(-((v-.043)/.039)**2)*ease(v/.034)
    # Crown the lip around each arch without shifting the arch cut itself.
    for a,h,r in AXLES:
        dist = sqrt((y-a)**2 + max(z-h,0)**2)-r
        if -.001<dist<.081:
            x += .005*ease((.081-dist)/.081)*ease(v/.028)
    return Vector((sign*(x+offset),y+sweep(y),z))


def sill(y):
    return .136+.052*ease((-y-1.5)/.4)+.021*ease((y-1.5)/.55)


def lower(y):
    for a,h,r in AXLES:
        if abs(y-a)<=r+.000001:
            return h+sqrt(max(0,r*r-(y-a)**2))
    return sill(y)


def loft(p,m):
    ys = set(steps(212,BACK,NOSE))
    for a,h,r in AXLES:
        ys.update(a+r*cos(t) for t in steps(52,0,pi))
    ys = sorted(ys)
    p.strip([[top(u,y) for u in steps(100,-1,1)] for y in ys],m['paint'])
    for s in (-1,1):
        # Separate lower panels for true vertical returns on either side of the openings.
        for a,b,arch in [(BACK,-1.527,False),(-1.527,-.825,True),(-.825,.838,False),
                          (.838,1.514,True),(1.514,NOSE,False)]:
            rows=[]
            for y in (v for v in ys if a-1e-6<=v<=b+1e-6):
                bottom = lower(y) if arch else sill(y)
                hi = top(s,y).z
                rows.append([side(s,y,z) for z in steps(22,hi,bottom)])
            p.strip(rows,m['paint'],flip=s<0)
        for y0,h,r in AXLES:
            rim = [side(s,y0-r,t) for t in steps(6,sill(y0-r),h)[:-1]]
            rim += [side(s,y0-r*cos(t),h+r*sin(t)) for t in steps(52,0,pi)]
            rim += [side(s,y0+r,t) for t in steps(6,h,sill(y0+r))[1:]]
            p.strip([[a-Vector((s*d,0,0)) for d in (0,.019,.24)] for a in rim],m['black'],flip=s<0)
            p.pipe(rim,.0034,m['paint'],7)
            p.rod((.43*s,y0,h+.043),(.574*s,y0,h+.043),h+.016,m['recess'],48)
        # Rocker, with a sharp reveal at the top and a rounded rolled bottom.
        p.strip([[side(s,y,z,d*ease((.84-abs(y))/.23)) for z,d in
                  ((.271,-.014),(.259,.002),(.198,.053),(.19,.065),(.184,.071),
                   (.159,.073),(.144,.059),(.133,.035),(.134,-.081))]
                 for y in steps(42,-.829,.84)],m['paint'],flip=s<0)
        p.strip([[side(s,y,.138,d) for d in (-.23,.033)] for y in steps(32,-.824,.837)],m['black'],flip=s>0)
    p.box((0,0,.158),(1.115,3.391,.055),m['recess'])


def fascia(p,m,front):
    end = NOSE if front else BACK
    dr = 1 if front else -1
    # Outer outline of actual grille opening. Mesh and splitter sit behind the
    # return on the lower fascia instead of a black patch on the bumper.
    def height(u):
        return sill(end)+_sample([(0,.192),(.555,.189),(.641,.177),(.705,.151),
                                 (.781,.108),(.896,.017),(.915,.002),(.935,0),(1,0)],abs(u))
    def coord(u,z):
        w = side(1,end,z).x
        yy = end+sweep(end)*(.45*u*u+.55*u**4)
        if front:
            yy -= (.085*ease((.414-z)/.263))*(1-u**4)
        else:
            yy += (.022+.027*ease((z-.65)/.13)+.06*ease((.572-z)/.358))*(1-u**4)
        return Vector((u*w,yy,z))
    us=steps(100,-1,1)
    # Ease the transition from the hood to the bumper around the corners.
    rows = []
    def surface(u,z):
        z0=top(u,end).z
        v=coord(u,z)
        return v+(top(u,end)-coord(u,z0))*((z-height(u))/(z0-height(u)))**3
    for t in steps(22):
        row=[]
        for u in us:
            z0=top(u,end).z
            z=mix(z0,height(u),t)
            row.append(surface(u,z))
        rows.append(row)
    p.strip(rows,m['paint'],flip=not front)
    holes=steps(92,-.913,.913)
    mouth = [coord(u,height(u)) for u in holes]
    p.pipe(mouth,.0035,m['paint'],7)
    p.strip([[q-Vector((0,dr*d,0)) for q in mouth] for d in (0,.012,.065)],
            m['black'],flip=not front)
    def screen(u,t,depth):
        v=coord(u,height(u))
        return (v.x,v.y-depth*dr,mix(sill(end)-.012,v.z,t))
    p.strip([[screen(u,t,.061) for u in holes] for t in (1,0)],m['recess'],flip=not front)
    for d in (-1,1):
        for i in range(-35,36):
            line=[]
            for j in range(25):
                u = i*.03 + d*(j/24-.5)*.32
                if abs(u)<.911:
                    line.append(screen(u,j/24,.054))
            if len(line)>1:
                p.pipe(line,.00123,m['darkmetal'],4,False)
    # Bowed splitter.
    p.strip([[(coord(u,height(u)).x,end-dr*(a+(.252 if front else .166)*u*u),sill(end)+z)
               for a,z in ((.21,.011),(.032,.011),(.027,.003),(.027,-.012),
                           (.032,-.017),(.21,-.017))] for u in holes],m['darkmetal'],flip=front)
    for s in (-1,1):
        p.strip([[side(s,y,sill(y),d) for d in (0,-.33)] for y in steps(22,1.515 if front else -1.528,end)],
                m['black'],flip=s!=dr)
    if front:
        # Registration eye in the original, unplated intake.
        for rad,y,mat in ((.024,1.996,'darkmetal'),(.015,1.999,'recess')):
            p.rod((0,y-.017,.311),(0,y,.311),rad,m[mat],20)
    else:
        rear_lights(p,m,surface)
    for s in (-1,1):
        z=.246 if front else .299
        p.strip([[side(s,mix(end,1.515 if front else -1.526,t),z+.006*t+dz*(1-.7*t),.0016)
                  for t in steps(19)] for dz in (0,.005)],m['darkmetal'],flip=dr==s)


def rear_lights(p,m,surface):
    def back(x,z,d=0.):
        return surface(x,z)+Vector((0,-.004-d,0))
    for s in (-1,1):
        def wrap(t,v):
            u = mix(.435+.058*v+.025*(2*v-1)**8,.952-.032*v-.045*(2*v-1)**6,t)
            z = mix(.607+.019*t*t,.777-.044*t*t,v)
            return back(s*u,z)
        p.strip([[wrap(t,v) for t in steps(27)] for v in steps(12)],m['black'],flip=s<0)
        for u,r in ((.567,.057),(.738,.049),(.856,.032)):
            z=.69-.035*(u-.5)
            hue = 'red' if u<.6 else 'white'
            for size,d,mat in ((1.13,.003,'recess'),(1.04,.009,'darkmetal'),(.94,.012,hue),
                               (.76,.014,'chrome'),(.63,.016,hue),(.48,.017,'red' if u<.6 else 'alloy')):
                p.strip([[back(s*(u+size*k*r*cos(t)/.74),z+size*k*r*sin(t),d)
                         for t in steps(32,0,2*pi)] for k in (1.,.6,.001)],m[mat],flip=s<0)
            for i in range(22):
                a=i*pi/11
                c=back(s*(u+.77*r*cos(a)/.74),z+.77*r*sin(a),.017)
                p.rod(c,c+Vector((0,-.001,0)),r*.071,m[hue],6)
        p.pipe([back(s*v,.601+.019*v**4) for v in steps(36,0,1)],.0028,m['recess'])
        p.pipe([side(s,y,.62-.122*t,.001) for t,y in zip(steps(15),steps(15,-1.894,-1.47))],
               .0025,m['black'])
    for us,z,width,mat in ((.445,.759,.018,'black'),(.431,.759,.009,'alloy')):
        p.pipe([back(u,z-.018*u*u,.005 if mat=='black' else .018) for u in steps(47,-us,us)],width,m[mat])
    # Raised brightwork on the rear panel and a recessed plinth below it.
    glyphs = [[(-1,1),(1,1),(0,1),(0,-1)],
              [(1,1),(-1,1),(-1,0),(.91,0),(-1,0),(-1,-1),(1,-1)],
              [(1,1),(-1,1),(-1,0),(1,0),(1,-1),(-1,-1)],
              [(-1,1),(-1,-1),(1,-1)], [(-1,-1),(-1,1),(1,1),(1,-1),(1,0),(-1,0)]]
    for i,letter in enumerate(glyphs):
        for (x,z),(x2,z2) in zip(letter,letter[1:]):
            p.rod(back((i-2)*.137+x*.019,.685+z*.01),back((i-2)*.137+x2*.019,.685+z2*.01),
                  .0021,m['chrome'],7)
    p.strip([[back(u*(.295+.037*t),.386+.132*t) for u in steps(22,-1,1)] for t in steps(8)],m['darkmetal'])
    p.strip([[back(u,.391+.114*t,.006) for u in steps(18,-.24,.24)] for t in steps(6)],m['black'])
    # Decklid shut line and the short upswept lip.
    p.pipe([top(u,-1.77,.001) for u in steps(61,-.818,.818)],.0024,m['black'])


def headlights(p,m):
    for s in (-1,1):
        # Width changes along the lens so that the tip wraps back over the wing.
        def lens(u,t,z=0):
            y = mix(1.434-.039*u,1.991-.048*u,t)
            v = mix(.541,.568,t)+(.361-.034*t)*u
            return top(s*v,y,.0048+z)
        def xy(t):
            x,y=cos(t),sin(t)
            return (.5+.5*abs(x)**.51*(1 if x>=0 else -1),.5+.5*abs(y)**.54*(1 if y>=0 else -1))
        border=[xy(a) for a in steps(64,0,2*pi)]
        for mat,elev,rise in [('black',0,.001),('lens',.003,.018)]:
            p.strip([[lens(mix(.5,u,t),mix(.5,v,t),elev+rise*(1-t*t))
                      for u,v in border] for t in steps(12,1,.001)],m[mat],flip=s<0)
        p.pipe([lens(u,v,.001) for u,v in border],.0044,m['recess'],8)
        p.pipe([lens(u,v,.004) for u,v in border],.0017,m['alloy'],7)
        for j,u in enumerate((.21,.495,.765)):
            t0=.727-.011*j
            for r,d,mat in ((1,.004,'darkmetal'),(.87,.007,'chrome'),(.68,.009,'glass'),(.55,.011,'amber' if not j else 'white'),(.424,.012,'darkmetal'),(.25,.013,'amber' if not j else 'alloy')):
                p.strip([[lens(u+.144*r*k*cos(a),t0+.183*r*k*sin(a),d)
                          for a in steps(28,0,2*pi)] for k in (1,.01)],m[mat],flip=s<0)
        p.pipe([top(s*(.531+.033*t),mix(.765,1.936,t),.0017) for t in steps(50)],.0028,m['recess'])
        p.pipe([top(s*u,1.858-.39*(u-.897),.0015) for u in steps(18,.897,1)]+
               [side(s,mix(1.8178,1.447,t),mix(top(1,1.8178).z,.511,t),.001)
                for t in steps(22)[1:]],.0023,m['black'])
    p.pipe([top(u,1.937-.028*u*u,.001) for u in steps(45,-.569,.569)],.0026,m['recess'])
    for y0 in (1.27,1.366,1.462):
        for mat,profile in [('black',((-.011,.001),(.009,.0015))),
                            ('paint',((.004,.002),(.011,.004),(.023,.002),(.033,-.003)))]:
            p.strip([[top(u,y0-.26*u*u+d*ease((.449-abs(u))/.04),dz)
                      for u in steps(44,-.443,.443)] for d,dz in profile],m[mat])
    # Small enamel crest on the rounded nose.
    for k,z,mat in ((1.,.004,'chrome'),(.795,.0055,'darkmetal')):
        p.strip([[top(u*.045*k*(1-t**1.7),1.974+t*k*.036,z) for u in steps(10,-1,1)]
                 for t in steps(10,0,.996)],m[mat])
    p.pipe([top(x,1.983,.008) for x in steps(8,-.025,.025)],.002,m['chrome'])
    p.pipe([top(0,y,.008) for y in steps(6,1.983,1.997)],.002,m['chrome'])
    p.emit('Roadster | Triple optics and extractor')


def wind(u,t):
    # The cowl wraps farther back at the base of the A pillars.
    x = u*mix(.674,.511,t)+.019*u*sin(pi*t)
    y = mix(.958-.329*u*u,.322-.122*u*u,t)+.037*sin(pi*t)
    z = mix(.726+.008*u*u,1.091-.047*u**4-.011*u*u,t)+.021*sin(pi*t)
    return Vector((x,y,z))


def lid(u,t):
    q = wind(u,1)
    y = mix(q.y,-.609+.048*u*u,t)
    z = q.z+.03*sin(pi*t)**.84+.013*t
    return Vector((u*(.511+.041*t+.017*sin(pi*t)),y,z))


def rear_corner(t):
    x = .661-.11*t+.014*sin(pi*t)
    y = -.039-.321*sqrt(t)-.061*t
    z = .733+.320*t
    return Vector((x,y,z))


def sideglass(s,v,t):
    a = wind(1,t)
    b = rear_corner(t)
    c = a.lerp(b,v)
    c.x += .014*sin(pi*v)
    c.z += .015*t*sin(pi*v)
    c.x *= s
    return c


def cabin(p,m):
    p.strip([[wind(u,t) for u in steps(46,-1,1)] for t in steps(24)],m['glass'],flip=True)
    p.strip([[lid(u,t) for u in steps(50,-1,1)] for t in steps(32)],m['black'],flip=True)
    p.pipe([wind(u,1) for u in steps(48,-1,1)],.015,m['black'])
    p.pipe([wind(u,.042) for u in steps(48,-1,1)],.011,m['rubber'])
    for u in (.17,.26):
        arm = [wind(u,.066),wind(-.14,.082),wind(-.435,.093)]
        p.pipe([q+Vector((0,.009,.005)) for q in arm],.007,m['black'])
    p.pipe([wind(u,.097-.031*(u+.49)**2)+Vector((0,.01,.003)) for u in steps(22,-.897,.081)],.008,m['rubber'])
    for s in (-1,1):
        p.strip([[sideglass(s,v,t*t) for v in steps(30)] for t in steps(30)],m['glass'],flip=s>0)
        p.pipe([wind(s,t) for t in steps(25)],.026,m['black'],12)
        p.pipe([sideglass(s,1,t*t) for t in steps(30)],.012,m['black'],10)
        p.pipe([lid(s,t) for t in steps(28)],.014,m['black'],12)
        # Targa hoop wraps around an upright rear window and tapers into
        # two buttresses, one on either side of the rear deck.
        def pillar(t):
            v = rear_corner(t)
            outer = Vector((.703-.102*t,-.76+.199*t,.79+.247*t))
            return [Vector((s*q.x,q.y,q.z)) for q in
                    (v,v.lerp(outer,.20)+Vector((.015,0,0)),v.lerp(outer,.50)+Vector((.02,0,0)),outer)]
        p.strip([pillar(t*t) for t in steps(30)],m['paint'],flip=s>0)
        if s<0:
            # Port flush in the left sail panel.
            def socket(a,k):
                y,z=-.504+.053*cos(a)*k,.913+.051*sin(a)*k
                t=.51
                for _ in range(4):
                    row=pillar(t)
                    v=(y-row[0].y)/(row[-1].y-row[0].y)
                    t+=(z-mix(row[0].z,row[-1].z,v))/.27
                q=(row[1].lerp(row[2],(v-.2)/.30) if v<.5 else row[2].lerp(row[3],(v-.5)/.5))
                return q+Vector((-.002,0,0))
            p.pipe([socket(a,1) for a in steps(52,0,2*pi)],.0031,m['recess'],7)
            p.pipe([socket(a,.89) for a in steps(52,0,2*pi)],.0015,m['alloy'],6)
        p.strip([[lid(s,t),Vector((s*.601,-.561,1.037)).lerp(wind(s,1),1-t)] for t in steps(22,.76,1)],
                m['black'],flip=s>0)
        def buttress(t):
            v=top(.875,-.713-t*.837,-.026)
            y= mix(-.561,-1.55,t)
            z= mix(1.04,.811,t)-.043*sin(pi*t)
            return [(s*.423,y,z-.243),(s*(.506+.049*t),y,z-.023),(s*(.56+.026*t),y,z),
                    (s*(.601+.016*t),y,z-.004),(s*mix(.64,.68,t),mix(-.624,-1.55,t),z-.078),
                    (s*v.x,v.y,v.z)]
        p.strip([buttress(t) for t in steps(35)],m['paint'],flip=s>0)
    p.strip([[lid(u,1).lerp(Vector((.52*u,-.681,.79)),t) for u in steps(42,-1,1)] for t in steps(8)],
            m['glass'],flip=True)
    p.pipe([lid(u,1) for u in steps(45,-1,1)],.013,m['black'])
    p.pipe([lid(u,.843)+Vector((0,0,.001)) for u in steps(46,-1,1)],.004,m['rubber'])
    p.emit('Roadster | Removable roof, pillars and glass')


def oval(p,center,radii,mat,n=20):
    a,b,c=radii
    p.strip([[(center[0]+a*cos(t)*cos(u),center[1]+b*cos(t)*sin(u),center[2]+c*sin(t))
              for u in steps(n,0,2*pi)[:-1]] for t in steps(11,-1.568,1.568)],mat,wrap=True,cap=True)


def trim(p,m):
    for s in (-1,1):
        # Door cut lines die into the wheel shoulder rather than crossing the glass.
        for front in (True,False):
            path=[]
            for t in steps(26):
                y = .634+.045*sin(pi*t)-.072*t**3 if front else -.488+.217*t**1.55
                z = mix(top(1,y).z,.27,t)
                path.append(side(s,y,z,.0007))
            p.pipe([top(s*u,.634 if front else -.488,.0014) for u in steps(9,.833,1)]+path[1:],
                   .0028,m['recess'])
        p.pipe([side(s,y,.267+.015*(.6-y),.001) for y in steps(46,-.824,.832)],.0025,m['recess'])
        p.pipe([side(s,y,.69-.029*(y+.42),.003) for y in steps(16,-.426,-.304)],.009,m['darkmetal'])
        # Small amber edge strips on the front and rear arch.
        for y0,h,r in AXLES:
            d=1 if y0>0 else -1
            curve=[side(s,y0+d*(r+.021)*cos(a),h+(r+.021)*sin(a),.003) for a in steps(10,.286,.619)]
            p.pipe(curve,.01,m['black'])
            p.pipe([q+Vector((.005*s,0,0)) for q in curve],.007,m['amber' if d>0 else 'red'])
        # Mirrors, curved triangular supports and rear-facing glass.
        p.pipe([(s*.658,.508,.748),(s*.739,.475,.829),(s*.839,.457,.852)],.014,m['black'])
        p.rod((s*.655,.499,.804),(s*.832,.461,.86),.017,m['paint'])
        def mirror(a,k,b):
            def roundoff(x):
                return (1 if x>0 else -1)*abs(x)**.615
            return (s*(.853+.073*k*roundoff(cos(a))),.458+b,.863+.047*k*roundoff(sin(a))+.008*cos(a))
        for mat,profile in [('paint',[(1,-.018),(1,.01),(.94,.029),(.78,.04),(.53,.047),(.25,.052),(.01,.053)]),
                            ('black',[(1,-.018),(.98,-.025),(.948,-.028),(.85,-.03)]),
                            ('chrome',[(.86,-.029),(.6,-.032),(.02,-.034)])]:
            p.strip([[mirror(a,k,b) for a in steps(28,0,2*pi)[:-1]] for k,b in profile],
                    m[mat],wrap=True,cap=mat=='chrome',flip=(s>0)==(mat=='paint'))
    p.emit('Roadster | Mirrors and reveals')
    # Cabin silhouette visible through the tinted windows.
    for s in (-1,1):
        x=s*.308
        oval(p,(x,-.334,.821),(.21,.068,.185),m['leather'])
        oval(p,(x,-.358,.931),(.116,.065,.115),m['black'])
        oval(p,(x,-.295,.928),(.082,.018,.088),m['leather'])
    p.strip([[top(u,mix(-.614+.113*u*u,.893-.376*u*u,t),.004)
              for u in steps(40,-.776,.776)] for t in steps(27)],m['black'])
    oval(p,(0,.582,.747),(.644,.26,.065),m['black'])
    p.pipe([(-.308+.151*cos(t),.323-.058*sin(t),.77+.141*sin(t)) for t in steps(48,0,2*pi)],.018,m['black'])
    oval(p,(-.308,.323,.77),(.065,.045,.06),m['black'])
    p.rod((0,.281,1.085),(0,.346,1.008),.012,m['black'])
    oval(p,(0,.346,1.008),(.105,.017,.031),m['black'])
    p.emit('Roadster | Dark twin cockpit')


def build(root,m):
    p=Parts(root)
    loft(p,m)
    fascia(p,m,True)
    fascia(p,m,False)
    shell = p.emit('Roadster | Clamshells, valances and rocker panels')
    # Weld adjoining patches so reflected light flows across the bumper returns.
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    # Feather the compound front corners while preserving the grille boundary.
    paint=shell.data.materials.find(m['paint'].name)
    corners=[v for v in bm.verts if v.co.y>1.58 and abs(v.co.x)>.60
             and .20<v.co.z<.519 and v.is_manifold
             and all(f.material_index==paint for f in v.link_faces)]
    for _ in range(26):
        bmesh.ops.smooth_vert(bm,verts=corners,factor=.50,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(shell.data)
    bm.free()
    shell.data.update()
    headlights(p,m)
    cabin(p,m)
    trim(p,m)
