"""427 competition roadster. GARAGE_CARS, GARAGE_BEAMS and GARAGE_FALL.

The datum is midway between axles, Z=0 at the tread. The hull is a loft of
transverse splines. Trim the cockpit and both wheelhouses in surface space so
the brightwork, paint and panel gaps follow the curvature of the alloy skin.
"""
from math import sin, cos, pi, sqrt, exp
from functools import lru_cache
from mathutils import Vector
from fleet21 import Parts

SIDES = (-1, 1)


def steps(n):
    return [i / n for i in range(n+1)]


def circle(n):
    return [2*pi*i/n for i in range(n)]


def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def spline(pts,t):
    i = int(t)
    v = t-i
    a,b,c,d = pts[i:i+4]
    return (a*(1-v)**3+b*(4-6*v*v+3*v**3)+c*(1+3*v+3*v*v-3*v**3)+d*v**3)/6


class Shell(Parts):
    def save(self,name):
        name = 'Cobra | '+name
        return self.emit(name)

    def turn(self, center, axis, section, mat, n=36, cap=False):
        axis = Vector(axis).normalized()
        x = axis.orthogonal().normalized()
        y = axis.cross(x)
        vectors = [x*cos(a)+y*sin(a) for a in circle(n)]
        self.strip([[Vector(center)+axis*d+v*r for v in vectors] for d,r in section],
                   mat, wrap=True, cap=cap)


# longitudinal plane, width, bonnet crown, wing crown, underside
SECTIONS = [
    (-1.72,.734,.674,.695,.224), (-1.55,.820,.748,.777,.195),
    (-1.31,.883,.797,.828,.181), (-1.10,.900,.809,.832,.176),
    (-.91,.882,.808,.801,.172), (-.74,.825,.807,.767,.171),
    (-.50,.741,.765,.704,.175), (-.23,.717,.758,.681,.180),
    ( .03,.720,.778,.745,.184), ( .31,.746,.796,.785,.184),
    ( .60,.793,.776,.801,.185), ( .94,.857,.744,.809,.185),
    (1.15,.872,.723,.803,.188), (1.40,.848,.702,.782,.195),
    (1.57,.812,.681,.749,.200), (1.72,.758,.661,.705,.208)
]


@lru_cache(512)
def section(y):
    i = next(i for i,q in enumerate(SECTIONS[1:]) if y<=q[0]+1e-6)
    a,b,c,d = SECTIONS[max(i-1,0)],SECTIONS[i],SECTIONS[i+1],SECTIONS[min(i+2,len(SECTIONS)-1)]
    h = c[0]-b[0]
    t = (y-b[0])/h
    def interp(k):
        m = (c[k]-a[k])/(c[0]-a[0])
        n = (d[k]-b[k])/(d[0]-b[0])
        return b[k]+(c[k]-b[k])*smooth(t)+h*t*(t-1)*((t-1)*m+t*n)
    w,z,f,bottom = (interp(k) for k in range(1,5))
    well = exp(-((abs(y)-1.14)/.402)**4)
    p = [(0,z),(.21,z-.005),(.43,z-.022),(.61,.69*z+.31*f-.035),
         (.735,.13*z+.87*f-.004),(.854,f+.013),(.948,f-.031),(.994,f-.115),
         (1.0,f-.197),(.999,f*.49+.075),(.986,bottom+.160),
         (.945,bottom+.064),(.84,bottom+.008),(.68,bottom),
         (.45,bottom),(.225,bottom), (0,bottom)]
    # The upper wheelhouse stays full above the tire. The two returns under
    # the sill curve more strongly at the doors than at the end of the flare.
    for j in range(6,13):
        x,h = p[j]
        p[j] = (x+well*(1-x)*(.52 if j>=10 else .35), h)
    pts = [(-.21,z-.005)]+p+[(-.225,bottom),(-.45,bottom)]
    return [x*w for x,z in pts], [z for x,z in pts]


def body(y,t):
    X,Z = section(y)
    x,z = spline(X,t),spline(Z,t)
    ax = 1.143 if y>0 else -1.143
    r = .334 if y>0 else .348
    if t>5 and abs(y-ax)<.50:
        d = sqrt((y-ax)**2+max(0,z-r)**2)-r-.04
        x += .010*exp(-(d/.036)**2)
    return x,y,z


def solve(fn, target, lo, hi):
    for _ in range(17):
        mid = (lo+hi)/2
        if fn(mid)<target:lo=mid
        else:hi=mid
    return (lo+hi)/2


def top(x,y):
    X,_ = section(y)
    t = solve(lambda t:spline(X,t),abs(x),0,7.7)
    return body(y,t)[2]


def side(y,z):
    _,Z = section(y)
    t = solve(lambda t:-spline(Z,t),-z,4.9,12)
    return body(y,t)[0]


def end(u,t,front):
    """Roll the front fenders into the oval mouth, close the tail in a dome."""
    s = 1 if front else -1
    p = Vector(body(s*1.72,t))
    tangent = (p-Vector(body(s*1.718,t)))*500
    if front:
        a = pi*t/16
        x,z = .401*sin(a),.449+.156*cos(a)+.006*sin(a)**2
        q = Vector((x,1.936-.032*sin(a)**2,z))
        v,w = p+tangent*.181,q+Vector((.008*sin(a),.134,.005*cos(a)))
    else:
        q = Vector((0,-1.981,.440))
        v = p+tangent*.193
        w = Vector((p.x*.686,-1.978,.440+(p.z-.440)*.83))
    point = p*(1-u)**3+3*v*u*(1-u)**2+3*w*u*u*(1-u)+q*u**3
    if front:
        r = sqrt((point.x-.620)**2+(point.z-.574)**2)
        draw = smooth((.248-r)/.153)*smooth(u/.29)
        point.y += draw*(1.881-.11*(point.x-.62)-.08*(point.z-.574)-point.y)
    return point


def bodywork(p,m):
    # Trim in YZ, with straight cutbacks below axle height. Preserve the curved
    # section of the rolled lip instead of flattening it at the flared arch.
    ys = set([-1.72+3.44*i/168 for i in range(169)])
    for ax,r in ((1.143,.334),(-1.143,.348)):
        ys.update(ax+(r+.04)*cos(pi*t) for t in steps(56))
        ys.update(ax+s*(r+.04+d) for s in SIDES for d in (.0007,.002,.004,.007,.010))
    ys.update([-.79,.11])
    for a in steps(20):
        ys.update((-.79+.145*(1-cos(a*pi/2)),.11-.125*(1-cos(a*pi/2))))
    ys = sorted(set(round(y,7) for y in ys))

    def trims(y):
        ax,r = (1.143,.334) if y>0 else (-1.143,.348)
        X,Z = section(y)
        d = abs(y-ax)
        if d<=r+.0400001:
            z = r+sqrt(max(0,(r+.04)**2-d*d))
        elif d<r+.05:
            z = r+(spline(Z,12)-r)*sqrt((d-r-.04)/.01)
        else:
            z = spline(Z,12)
        stop = solve(lambda t:-spline(Z,t),-z,5,12)
        if -.79<=y<=.11:
            limit = .609
            if y<-.645:limit -= .145-sqrt(max(0,.145**2-(y+.645)**2))
            if y>-.015:limit -= .125-sqrt(max(0,.125**2-(y+.015)**2))
            start = solve(lambda t:spline(X,t),limit,0,7.7)
        else:start = 3.5
        return start,stop

    limits = [trims(y) for y in ys]
    def mirror(v,s):
        return s*v[0],v[1],v[2]
    def row(y,a,b,n,s):
        return [mirror(body(y,a+(b-a)*u),s) for u in steps(n)]

    for s in SIDES:
        # Uniform spacing either side of the cockpit, no jumps between rows.
        outlines = []
        for y,(a,b) in zip(ys,limits):
            outlines.append(row(y,a,b,50,s))
        i,j = ys.index(-.79),ys.index(.11)
        p.strip(outlines,m['paint'],flip=s<0)
        for lo,hi in ((0,i+1),(j,len(ys))):
            p.strip([row(y,0,a,22,s) for y,(a,b) in zip(ys[lo:hi],limits[lo:hi])],
                    m['paint'],flip=s<0)
        cockpit = [r[0] for r in outlines[i:j+1]]
        p.strip([[(x,y,z),(x*.97,y,.618),(x*.96,y,.201)] for x,y,z in cockpit],m['leather'],flip=s>0)
        p.pipe(cockpit,.008,m['leather'])
        for yc,way in ((-.79,-1),(.11,1)):
            edge = limits[ys.index(yc)][0]
            half = row(yc,0,edge,22,s)
            p.strip([half,[(x,y,.194) for x,y,z in half]],m['leather'],flip=way*s>0)
            p.pipe(half,.007,m['leather'])

        edge = [r[-1] for r in outlines]
        p.strip([[(x,y,z), (x-s*.006,y,z-.005), (x-s*.021,y,z-.006)]
                 for x,y,z in edge],m['paint'],flip=s<0)
        p.strip([[(x-s*.020,y,z-.006), (s*.478,y,z-.011), (0,y,.165)] for x,y,z in edge],
                m['recess'],flip=s<0)
        for front in (False,True):
            params = [v*3.5 for v in steps(22)] + [3.5+v*8.5 for v in steps(50)[1:]]
            params += [12+v*4 for v in steps(18)[1:]]
            rings = [[mirror(end(u,t,front),s) for t in params] for u in steps(28)]
            p.strip(rings,m['paint'],flip=(s<0)==front)
            if front:
                for mat,d1,d2 in (('paint',0,.027),('recess',.027,.226)):
                    p.strip([[(x,y-d,z) for x,y,z in rings[-1]] for d in (d1,d2)],m[mat],flip=s<0)
        # Enamel stripes run over the rolled inlet edge and the crown of the tail.
        for front in (True,False):
            plot = []
            for y in ys:
                if (y>=.11 if front else y<=-.79):
                    plot.append([(s*x,y,top(x,y)+.0017) for x in [.019+.212*i/12 for i in range(13)]])
            p.strip(plot,m['ivory'],flip=s<0)
            wraps = []
            for u in steps(28):
                stripe=[]
                e = u if front else u*.82
                for i in range(13):
                    w = (.019+.212*i/12)
                    if not front:w *= 1-.48*smooth((u-.73)/.27)
                    t = solve(lambda t:end(e,t,front).x,w,0,7.5)
                    x,y,z = end(e,t,front)
                    stripe.append((s*x,y+(.0017 if front else -.0017)*sin(pi*u*.82),z+.0017*cos(pi*u*.82)))
                wraps.append(stripe)
            p.strip(wraps,m['ivory'],flip=(s<0)==front)
    p.box((0,1.679,.456),(.91,.035,.301),m['recess'])
    for i in range(-13,14):
        p.rod((i*.027,1.712,.294),(i*.027,1.712,.595),.0027,m['darkmetal'],6)
    obj = p.save('Rolled aluminium shell and Le Mans stripes')
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00003)
    bm.to_mesh(obj.data)
    bm.free()


def build(root,m):
    p = Shell(root)
    bodywork(p,m)
    brightwork(p,m)
    sidepipes(p,m)
    doors(p,m)
    windscreen(p,m)
    interior(p,m)
    panels(p,m)


def rounded(points,h=.024,n=6):
    v = [Vector(x) for x in points]
    out = [v[0]]
    for a,b,c in zip(v,v[1:],v[2:]):
        left = b-(b-a).normalized()*min((b-a).length*.47,h)
        right = b+(c-b).normalized()*min((c-b).length*.47,h)
        out += [left*(1-t)**2+2*t*(1-t)*b+right*t*t for t in steps(n)]
    return out+[v[-1]]


def brightwork(p,m):
    for s in SIDES:
        # Hand-rolled headlight pods, separate bezels, optical fluting, glass dome.
        a = Vector((s*.125,1,.105)).normalized()
        c = Vector((s*.620,1.906,.574))
        p.turn(c,a,[(-.212,.132),(-.144,.128),(-.082,.123),(-.047,.114),(-.012,.105),(0,.094)],m['paint'],48)
        p.turn(c,a,[(-.018,.106),(-.012,.108),(-.008,.108),(-.007,.103)],m['rubber'],48)
        p.turn(c,a,[(-.010,.104),(-.006,.107),(.003,.106),(.014,.100),(.017,.095),(.015,.087),(.003,.084)],m['chrome'],56)
        p.turn(c,a,[(-.018,.008),(-.010,.040),(.003,.072),(.009,.084)],m['alloy'],36,True)
        p.turn(c,a,[(.006,.084),(.012,.084),(.022,.063),(.028,.029),(.030,.002)],m['lens'],48,True)
        v = Vector((0,0,1)).cross(a).normalized()
        b = a.cross(v)
        for i in range(-8,9):
            x = i*.009
            dy = sqrt(.079**2-x*x)
            base = c+a*(.010+.003*cos(i*.28))+v*x
            p.rod(base-b*dy,base+b*dy,.0012,m['white' if i%4==0 else 'alloy'],6)
        p.rod(c+.010*a,c+.014*a,.018,m['white'],18)
        # Twin rear lamps and the lower turn indicators.
        for pos,axis,r,col in [((s*.588,1.907,.395),(s*.31,1,.028),.037,'amber'),
                               ((s*.611,-1.838,.558),(s*.39,-1,.23),.048,'red'),
                               ((s*.614,-1.845,.440),(s*.39,-1,.01),.047,'red')]:
            p.turn(pos,axis,[(-.093,r*1.22),(-.019,r*1.16),(-.005,r*1.17),(0,r*1.05)],m['paint'])
            p.turn(pos,axis,[(-.007,r*1.14),(-.003,r*1.16),(.005,r*1.13),(.009,r),(.006,r*.90)],m['chrome'])
            p.turn(pos,axis,[(0,r),(.012,r),(.021,.92*r),(.027,.72*r),(.030,.38*r)],m[col],28,True)
        # Race quick jacks protrude beyond the tails of the bumpers.
        for j in SIDES:
            x = s*(.459 if j>0 else .493)
            y = 2.015 if j>0 else -2.001
            z = .36 if j>0 else .375
            for h in (z-.046,z+.046):
                p.rod((x,y-j*.222,h),(x,y,h),.013,m['chrome'],12)
                p.rod((x,y,h),(x,y+j*.007,h),.014,m['alloy'],6)
            p.pipe([(x,y,z+.093),(x,y,z-.071),(x,y+j*.044,z-.111),(x,y+j*.076,z-.111)],
                    .014,m['darkmetal'])
            p.box((x,y,z),(.031,.023,.179),m['darkmetal'])
        # Flush chrome competition fuel cap on rear wing and the two trunk hinges.
        x,y = s*.315,-1.041
        p.rod((x,y,top(x,y)),(x,y-.089,top(x,y-.089)+.003),.009,m['chrome'])
        for yc in (y,y-.061):
            z = top(x,yc)+.004
            p.rod((x-.015,yc,z),(x+.015,yc,z),.007,m['alloy'])
        p.rod((x,.345,top(x,.345)),(x,.345,top(x,.345)+.015),.023,m['chrome'],24)
        p.rod((x,.322,top(x,.345)+.017),(x,.388,top(x,.345)+.017),.006,m['chrome'])
    pos = (.602,-1.143,top(.602,-1.143))
    p.turn(pos,(0,0,1),[(-.016,.068),(.005,.072),(.013,.052),(.033,.056),(.043,.043)],
           m['chrome'],40,True)
    p.box((.602,-1.143,pos[2]+.041),(.023,.134,.011),m['chrome'])
    # Slim lower oil cooler, scalloped trim and recessed horizontal fins.
    def port(t,h,y):
        def sp(x):return (1 if x>=0 else -1)*abs(x)**.55
        return ((.222+h)*sp(cos(t)),y,.227+(.046+h)*sp(sin(t)))
    for spec,mat in [([(.018,1.848),(.017,1.909),(.015,1.954),(.007,1.962)],'paint'),
                     ([(.007,1.962),(.004,1.965),(.001,1.964),(-.003,1.940)],'alloy')]:
        p.strip([[port(t,h,y) for t in circle(44)] for h,y in spec],m[mat],wrap=True,flip=True)
    p.strip([[port(t,h,1.959) for t in circle(44)] for h in (.001,-.045)],
            m['recess'],wrap=True,cap=True)
    for i in range(-2,3):
        p.rod((-.194,1.960,.227+i*.014),(.194,1.960,.227+i*.014),.0024,m['darkmetal'],6)
    p.box((0,-1.980,.415),(.317,.014,.161),m['chrome'])
    p.box((0,-1.988,.415),(.307,.013,.150),m['darkmetal'])
    p.box((0,-1.994,.5),(.132,.035,.019),m['chrome'])
    for x in (-.128,.128):
        p.rod((x,-1.991,.473),(x,-1.996,.473),.005,m['chrome'],8)
    p.save('Lucas lamps, fuel cap, quick jacks and cooler')


def sidepipes(p,m):
    for s in SIDES:
        def at(x,y,z):return s*x,y,z
        for i in range(4):
            # Four headers bend down and aft into a conical collector.
            u,v = (i//2)*.058,(i%2)*.058
            path = [at(.622,.616-v,.258-u),at(.801+v,.616-v,.258-u),
                    at(.816+v,.478-v,.212-u),at(.816+v,.312,.209-u)]
            p.pipe(rounded(path,.088),.0278,m['alloy'],14)
        # Warm, low-sheen aluminum tubes in the plate, with rolled bright ends.
        a = at(.846,0,.181)
        p.turn(a,(0,-1,0),[(-.360,.062),(-.325,.073),(-.265,.070),(-.226,.058),(.43,.059),(.461,.050)],m['alloy'])
        for y in (.284,.223,-.398,-.428):
            r = .058 if y<.27 else .069
            p.turn(a,(0,1,0),[(y-.005,r),(y-.004,r+.003),(y+.004,r+.003),(y+.005,r)],m['chrome'])
        tip = at(.948,-.630,.181)
        p.pipe(rounded([at(.846,-.429,.181),at(.846,-.556,.181),tip],.055),.050,m['alloy'],24,False)
        axis = Vector((s*.806,-.588,0))
        p.turn(tip,axis,[(-.010,.050),(0,.051),(.004,.048),(.002,.043),(-.006,.043)],m['chrome'],32)
        p.turn(tip,axis,[(-.028,.044),(-.004,.044)],m['darkmetal'],32,True)
        p.turn(tip,axis,[(-.024,.043),(-.014,.043)],m['recess'],32,True)
    p.save('Four into one side pipes')


def doors(p,m):
    for s in SIDES:
        def patch(y,z,d=.002):
            return (s*(side(y,z)+d), y,z)
        # Aluminium extractor blades in a slanted cut-out behind the front wheel.
        def vent(u,v,d):return patch(.410+.207*u+.05*v,.446+.125*v,d)
        p.strip([[vent(u,v,.0017) for u in steps(8)] for v in steps(6)],m['recess'],flip=s<0)
        border = [(u,0) for u in steps(10)]+[(1,v) for v in steps(8)[1:]]+[(1-u,1) for u in steps(10)[1:]]
        p.pipe([vent(u,v,.003) for u,v in border+[(0,1-v) for v in steps(8)[1:]]],.005,m['darkmetal'])
        for i in range(6):
            p.strip([[vent((i+t)/6,v,.005+.010*t) for t in (.08,.84)] for v in steps(6)],
                    m['alloy'],flip=s<0)
        # The descending cut line is projected into the shoulder of the door.
        path = [patch(.281,.709),patch(.276,.632),patch(.238,.427),
                patch(.196,.335),patch(.108,.296),patch(-.328,.296),
                patch(-.467,.316),patch(-.576,.371),patch(-.647,.482),
                patch(-.661,.579),patch(-.64,.692)]
        v = rounded(path,.072)
        p.pipe([patch(y,z,.0009) for x,y,z in v],.0033,m['recess'],8)
        # Circular painted number boards and the two digits hug the door.
        def plot(u,v,d=.004):
            return patch(-.131+s*u,.495+v,d)
        p.strip([[plot(r*cos(a),r*sin(a),.0024) for a in circle(72)]
                 for r in (.001,.025,.05,.075,.1,.13,.16,.171)],m['ivory'],wrap=True,cap=False,flip=True)
        def ring(u,v,rx,rz):
            p.strip([[plot(u+(rx-d)*cos(a),v+(rz-d)*sin(a)) for a in circle(42)]
                     for d in (0,.014,.031)],m['recess'],wrap=True)
        ring(-.067,.038,.059,.064)
        ring(.066,.05,.056,.053)
        ring(.066,-.044,.062,.06)
        # Curved bowl of the nine with an upturned terminal.
        def nine(t,shift):
            x0 = -.023 + shift
            x1 = -.023 + shift
            x2 = -.047 + shift*.5
            x3 = -.110 - shift*.35
            y0 = .038
            y1 = -.073 - shift*.5
            y2 = -.110 - shift
            y3 = -.077 - shift
            def cubic(a,b,c,d):
                return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
            return plot(cubic(x0,x1,x2,x3),cubic(y0,y1,y2,y3))
        p.strip([[nine(t,offset) for offset in (-.015,.015)] for t in steps(26)],m['recess'],flip=True)
    p.save('98 roundels, extractors and door reveals')


def windscreen(p,m):
    # A single raked pane, slightly bowed. The bottom rail follows the cowl.
    def screen(u,v):
        x = u*(.631-.037*v)
        y0 = .236-.146*u*u
        h = top(.631*u,y0)
        return Vector((x,y0-.216*v,h*(1-v)+(1.162-.018*u*u)*v))
    panes = [[screen(t*2-1,v) for t in steps(40)] for v in steps(9)]
    glass = m['lens'].copy()
    glass.name = 'Cobra | Laminated windscreen'
    glass.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = .018
    for k in (0,.004):
        p.strip([[v+Vector((0,k,0)) for v in row] for row in panes],glass,flip=k>0)
    for edge in (panes[0],panes[-1]):
        p.pipe(edge,.013,m['chrome'],12)
    p.pipe([v+Vector((0,.008,.006)) for v in panes[0]],.009,m['rubber'])
    for s in SIDES:
        edge = [screen(s,v) for v in steps(8)]
        p.pipe(edge,.014,m['chrome'],12)
        foot = Vector((.640*s,.162,top(.64,.162)-.015))
        p.rod(foot,edge[3],.016,m['alloy'])
        for v in (.11,.33,.76):
            a = screen(s,v)
            p.rod(a,a+Vector((s*.018,0,0)),.006,m['darkmetal'],8)
        # Stalk-mounted bullet mirror, with spun bright rim and silver glass.
        c = Vector((.738*s,.071,.817))
        n = Vector((s*.23,-1,.037)).normalized()
        p.rod((s*.605,.2,top(.605,.2)-.012),c-Vector((0,0,.044)),.009,m['chrome'])
        p.turn(c,n,[(-.098,.004),(-.093,.019),(-.074,.036),(-.043,.052),(-.007,.057),(.001,.056),(.005,.053),(.004,.049)],m['chrome'])
        p.turn(c,n,[(0,.052),(.002,.051)],m['alloy'],32,True)
        # Two wipers parked together.
        a = screen(.42*s-.17,.015)+Vector((0,.014,.01))
        b = screen(.42*s+.093,.076)+Vector((0,.016,0))
        p.rod(a,b,.005,m['chrome'])
        p.pipe([screen(.42*s-.11+.41*t,.093-.039*t)+Vector((0,.013,0)) for t in steps(8)],.005,m['rubber'],8)

    # Roll hoop on the driver's side only. Footplates follow the rear deck.
    hoop = [(-.554,-.867,.752),(-.554,-.867,1.016)]
    hoop += [(-.39-.164*cos(pi*u/2),-.867,1.016+.164*sin(pi*u/2)) for u in steps(18)[1:]]
    hoop += [(-.274+.164*sin(pi*u/2),-.867,1.016+.164*cos(pi*u/2)) for u in steps(18)]
    hoop += [(-.110,-.867,.746)]
    p.pipe(hoop,.026,m['chrome'],20)
    p.rod((-.146,-.872,1.121),(-.223,-1.386,.718),.025,m['chrome'],20)
    for x,y in ((-.554,-.867),(-.110,-.867),(-.215,-1.337)):
        h = top(x,y)
        p.rod((x,y,h-.016),(x,y,h+.012),.041,m['chrome'],28)
    p.save('Raked windshield, wing mirrors and single rollover hoop')


def interior(p,m):
    p.box((0,-.337,.231),(1.19,.883,.084),m['black'])
    p.box((0,-.321,.364),(.152,.834,.211),m['leather'])
    # Hand-stitched bucket seats with a low back and rolled bolsters.
    for s in SIDES:
        cx = .322*s
        def seat(z,w,d,cy,bow):
            return [(cx+w*sin(a),cy+d*cos(a)+bow*sin(a)**2,z) for a in circle(48)]
        cushion = [seat(*params) for params in ((.270,.186,.186,-.368,0),(.291,.237,.237,-.37,0),
                  (.378,.236,.244,-.369,0),(.395,.218,.218,-.371,0),(.403,.159,.156,-.371,0))]
        back = [seat(*params) for params in ((.326,.227,.058,-.543,.139),(.487,.241,.061,-.565,.110),
                (.688,.227,.069,-.619,.081),(.783,.193,.068,-.645,.062),(.820,.150,.06,-.647,.048),
                (.842,.097,.039,-.647,.022),(.844,.044,.024,-.647,.004))]
        for shell in (cushion,back):
            p.strip([r[::-1] for r in shell],m['leather'],wrap=True,cap=True)
        for t in SIDES:
            p.pipe(rounded([(cx+t*.199,-.294,.371),(cx+t*.201,-.454,.474),(cx+t*.150,-.533,.739),
                            (cx+t*.093,-.621,.814)],.051),.029,m['leather'],12)
        for i in range(-4,5):
            pts = []
            for r in back[1:-1]:
                pts.append(r[i])
            p.pipe(pts,.003,m['black'],6)
    # Instrument binnacle and a row of small gauges under the scuttle.
    p.box((0,.107,.617),(1.128,.092,.239),m['leather'])
    p.pipe([(x,.088,top(x,.111)-.026) for x in [-.486+.972*t for t in steps(26)]],.022,m['leather'])
    for x,z,r in ((-.414,.646,.05),(-.257,.653,.05),(-.089,.644,.031),(-.015,.644,.031),
                  (.058,.644,.031),(.131,.644,.031),(.207,.644,.031)):
        p.rod((x,.062,z),(x,.054,z),r+.004,m['chrome'],26)
        p.rod((x,.054,z),(x,.053,z),r,m['black'],24)
        p.rod((x,.052,z),(x-r*.57,.052,z+r*.42),.0018,m['ivory'],6)
        for i in range(11):
            a = i*.432-.58
            p.rod((x+r*.71*cos(a),.052,z+r*.71*sin(a)),(x+r*.86*cos(a),.052,z+r*.86*sin(a)),.0012,m['ivory'],5)
    for i in range(6):
        x = -.097+i*.051
        p.rod((x,.062,.551),(x,.043,.541),.006,m['chrome'],8)
    c = Vector((-.326,-.121,.678))
    n = Vector((0,-.885,.465)).normalized()
    def wheel(t,r):return c+r*Vector((cos(t),-n.z*sin(t),n.y*sin(t)))
    p.rod(c,c-n*.234,.029,m['darkmetal'])
    rim = [wheel(t,.169) for t in circle(56)]
    p.pipe(rim+[rim[0]],.013,m['leather'],12)
    for t in (.128,pi-.128,pi*.5):
        p.strip([[wheel(t+off/r,r)+n*h for off,h in ((.014,.004),(-.014,.004),(-.014,-.004),(.014,-.004))]
                 for r in (.031,.166)],m['alloy'],wrap=True,cap=True,smooth=False)
        for r in (.065,.091,.117,.139):
            v = wheel(t,r)
            p.rod(v,v+n*.005,.005,m['darkmetal'],8)
    p.turn(c,n,[(-.023,.041),(.021,.038),(.026,.026)],m['chrome'],32,True)
    p.turn(c,n,[(.025,.021),(.027,.019)],m['black'],24,True)
    p.rod((0,-.261,.460),(-.017,-.141,.601),.007,m['chrome'])
    p.turn((-.017,-.141,.601),(0,0,1),[(-.024,.008),(-.013,.021),(0,.025),(.015,.021),(.023,.01)],m['black'],24,True)
    p.save('Low back bucket seats, gauges and controls')


def panels(p,m):
    def line(x,y):return (x,y,top(x,y)+.0012)
    for s in SIDES:
        for coords in [[(0,.272),(.27,.272),(.441,.292),(.464,.37),(.464,.85),(.423,1.51),(.391,1.583),(0,1.598)],
                       [(0,-.969),(.377,-.969),(.432,-1.021),(.464,-1.542),(.426,-1.702),(0,-1.716)]]:
            path = rounded([(s*x,y,0) for x,y in coords],.063)
            pts = []
            for a,b in zip(path,path[1:]):
                pts += [line(v.x,v.y) for v in [a.lerp(b,t) for t in steps(1+int((a-b).length/.027))[:-1]]]
            p.pipe(pts+[line(*path[-1][:2])],.0028,m['recess'],8)
        # Riveted forward-facing scoop, including the center stripe.
        def scoop(x,y):
            r = (y-.398)/.591
            w = .164+.034*r
            high = .061*smooth(r*1.47)+.016*smooth(r)
            return (s*x,y,top(x,y)+.003+(high+.006)*(1-smooth((x/w-.73)/.27))+.007*(1-(x/w)**2))
        for k,mat in enumerate(('paint','ivory')):
            shell=[]
            for t in steps(26):
                y = .398+.591*t
                a,b = (.019,.164+.034*t) if k else (0,.019)
                shell.append([scoop(a+(b-a)*u,y) for u in steps(18 if k else 2)])
            p.strip(shell,m[mat],flip=s<0)
            lip = shell[-1]
            p.strip([lip, [(x,y-.008,top(x,y)+.002) for x,y,z in lip]],m['recess'],flip=s<0)
            p.pipe(lip,.0036,m[mat],6)
        for i in range(6):
            x = s*(.171+.0063*i)
            y = .441+i*.097
            z = top(x,y)
            p.rod((x,y,z),(x,y,z+.005),.004,m['alloy'],8)
    p.save('Bonnet scoop, deck and trunk seams')
