"""S7 Twin Turbo, Beryllium Orange. GARAGE_CARS for the wing profile and
vent runs, GARAGE_FALL and GARAGE_BACK for the nose, 2005 press photos for
the obscured quarter. Metres, +Y forward, origin between axles on the floor.
"""
from math import sin, cos, pi, exp, sqrt, copysign
from mathutils import Vector
from workshop import _sample
from fleet21 import Parts

BACK, FRONT = -2.315, 2.407

def steps(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def fit(rows):
    xs,*cols=zip(*rows)
    data=[list(zip(xs,c)) for c in cols]
    return lambda t: tuple(_sample(c,max(t,xs[0])) for c in data)

def through(points,n=5):
    f=fit([(i,*p) for i,p in enumerate(points)])
    return [f(t) for t in steps(0,len(points)-1,n*(len(points)-1))]

def ramp(t):
    t=min(max(t,0),1)
    return t*t*(3-2*t)

# Nominal Y, half width, centre of clamshell, shoulder crown, radius drop.
# Swept stations pull the outboard corners back progressively at each end.
section=fit([
    (BACK,.854,.765,.793,.060),(-2.265,.884,.773,.796,.061),
    (-2.11,.947,.771,.795,.073),(-1.855,.977,.763,.796,.070),
    (-1.49,.994,.750,.805,.051),(-1.23,.996,.745,.808,.051),
    (-.88,.978,.727,.792,.078),(-.52,.947,.702,.759,.080),
    (-.24,.929,.686,.732,.080),(.24,.917,.655,.695,.075),
    (.53,.933,.638,.689,.072),(.785,.957,.635,.715,.065),
    (1.06,.982,.641,.765,.063),(1.331,.995,.622,.783,.052),
    (1.53,.992,.588,.760,.053),(1.77,.983,.544,.706,.073),
    (1.99,.969,.482,.624,.084),(2.18,.947,.421,.510,.062),
    (2.313,.902,.374,.412,.049),(2.372,.85,.346,.366,.034),
    (2.399,.819,.321,.335,.020),(FRONT,.803,.297,.309,.012)])

def sweep(t,u):
    return t - .278*(.46*u*u+.54*u**5)*ramp((t-1.749)/.735) + .119*u**4*ramp((-t-1.87)/.55)

def top(t,u,offset=0):
    a=abs(u)
    w,c,f,drop=section(t)
    # A shallow valley at the bonnet shut line divides the two raised wings.
    crown=c+(f-c)*ramp((a-.37)/.48)-.014*(a/.85)**2*(1-ramp((a-.42)/.40))
    if a>.85:
        crown-=drop*(1-sqrt(max(0,1-((a-.85)/.15)**2)))
    return Vector((u*w,sweep(t,a),crown+offset))

def sill(t):
    return .100+.117*ramp((-t-1.72)/.59)+.009*ramp((t-1.92)/.486)

def side(t,z,sg,d=0):
    w,c,f,drop=section(t)
    q=max(0,(f-drop-z)/(f-drop-sill(t)))
    door=ramp((.99-abs(t))/.44)
    # Sculpted mid-door swage and a sharp return above the rocker.
    under=.021*ramp(q)+.024*q**3 + door*(.022*ramp(q*4)+.036*exp(-((q-.671)/.186)**2)-.022*ramp((q-.69)/.09))
    return Vector((sg*(w-under+d),sweep(t,1),z))

def arch(t):
    r=.338 if t>0 else .354
    dy=abs(sweep(t,1))-1.35
    rad=r+.028
    return r+sqrt(max(0,rad*rad-dy*dy)) if abs(dy)<=rad+.000001 else sill(t)

def shell(p,m):
    ts=set(steps(BACK,FRONT,161))
    for center,r in ((1.35,.366),(-1.35,.382)):
        for u in steps(0,pi,58):
            ts.add(center+r*cos(u))
        for edge in (center-r,center+r):
            ts.add(edge+(.0003 if edge>center else -.0003))
    ts=sorted(ts)
    us=steps(0,.85,30)[:-1]+[.85+.15*sin(a) for a in steps(0,pi*.5,14)]
    cols=[-u for u in us[:0:-1]]+us
    p.strip([[top(t,u) for u in cols] for t in ts], m['paint'])
    for sg in (-1,1):
        rows=[]
        for t in ts:
            a=top(t,sg).z
            b=arch(t)
            assert a>b,(t,a,b)
            rows.append([side(t,z,sg) for z in steps(a,b,24)]+[side(t,b,sg,-.012)])
        p.strip(rows,m['paint'],flip=sg<0)
        # Return the arch into a shadowed tub; separate panels for the well backs.
        for sign in (-1,1):
            seq=[t for t in ts if t*sign>0 and arch(t)>sill(t)]
            path=[(seq[0],sill(seq[0]))]+[(t,arch(t)) for t in seq]+[(seq[-1],sill(seq[-1]))]
            # The front tyre sits far outboard. Tuck the inner arch below
            # the valley on the bonnet instead of bridging through the paint.
            inner=.683 if sign>0 else .625
            p.strip([[side(t,z,sg,-.009),(sg*inner,sweep(t,1),z-.018),
                      (sg*inner,sweep(t,1),.114)] for t,z in path],m['recess'],flip=sg<0)
        for t,direction in [(BACK,-1),(FRONT,1)]:
            # End panel undercut rolls away from the leading edge.
            rows=[]
            for u in us:
                a=top(t,u*sg)
                row=[]
                for q in steps(0,1,12):
                    z=a.z+(sill(t)-a.z)*q
                    x=side(t,z,sg).x
                    row.append((x*u,a.y-direction*(.015*q+.018*q*q)*(1-u**10),z))
                rows.append(row)
            p.strip(rows,m['paint'],flip=sg==direction)
        rail=[]
        for t in steps(-.962,.985,35):
            v=side(t,.103,sg)
            rail.append([(v.x+sg*dx,t,z) for dx,z in [(-.065,.160),(.012,.184),(.035,.134),
                          (.043,.11),(.052,.102),(.05,.091),(-.045,.092)]])
        p.strip(rail,m['paint'],wrap=True,cap=True,flip=sg<0)
        p.strip([[(v[4][0]+sg*.003,v[4][1],z) for z in (.091,.079)] for v in rail],m['black'])
    p.box((0,0,.118),(1.19,3.62,.041),m['recess'])
    # Blade follows both swept bumper corners.
    for z,k,ext in ((.089,'black',.052),(.103,'paint',.041)):
        rows=[]
        for u in cols:
            a=side(FRONT,sill(FRONT),1)
            y=sweep(FRONT,abs(u))
            x=u*(a.x+ext)
            rows.append([(x,y+ext,z),(x,y+ext,z+.014),(x,y-.22,z+.014),(x,y-.22,z)])
        p.strip(rows,m[k],wrap=True,cap=True)
    shell=p.emit('S7 | Compound clamshells and wheel tubs')
    # Blend the edges between bonnet, bumper return and side panels.
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(shell.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
    bm.to_mesh(shell.data)
    bm.free()
    shell.data.update()

def canopy(p,m):
    # t, deck half breadth, crown Z, roof half breadth, shoulder tangent Z.
    cabin=fit([
        (-1.81,.520,.744,.448,.746),(-1.56,.565,.794,.462,.788),
        (-1.13,.618,.872,.482,.862),(-.795,.677,.952,.504,.932),
        (-.550,.714,.998,.514,.969),(-.360,.738,1.010,.515,.979),
        (-.106,.762,1.006,.509,.974),(.071,.768,.983,.508,.954),
        (.215,.765,.943,.517,.915),(.478,.749,.856,.549,.829),
        (.769,.701,.753,.584,.738),(1.003,.638,.654,.574,.642),(1.130,.525,.607,.478,.607)])
    def pos(t,u,d=0):
        w,c,r,h=cabin(t)
        a=abs(u)
        v=(a-.74)/.26
        z0=top(t,w/section(t)[0]).z-.004
        if v<=0:
            x=r*(a/.74)
            z=c-(c-h)*(.74*(a/.74)**2+.26*(a/.74)**8)
        else:
            x=r+(w-r)*(v*.82+.18*sin(v*pi*.5))
            z=h+(z0-h)*(v**1.4)
        return Vector((copysign(x+d*ramp(v),u),t,z+d*(1-ramp(v))))
    # Sweep edges into the A pillars and taper side glazing at both ends.
    def station(t,u):
        a=abs(u)
        return t-(.124*ramp((t+.16)/.92)+.049*ramp((t+.68)/.43))*(min(.806,a)/.806)**2
    def glass(t,u,d=0):
        return pos(station(t,u),u,d)
    bands=[(-1.81,-1.678,'paint'),(-1.678,-.609,'glass'),(-.609,.095,'paint'),
           (.095,.104,'black'),(.104,1.021,'glass'),(1.021,1.043,'black'),(1.043,1.13,'paint')]
    for a,b,k in bands:
        p.strip([[glass(t,u) for u in steps(-.815,.815,80)] for t in steps(a,b,max(2,round(30*(b-a))))],m[k])
    for sg in (-1,1):
        for a,b in ((-1.81,-.686),(-.686,-.56),(-.56,.815),(.815,1.13)):
            def bounds(t):
                if b==-.686:
                    return .846+.088*ramp((-t-.78)/.64), .975
                if a==-.56:
                    return (.842+.103*ramp((t-.11)/.737)+.054*ramp((-t-.38)/.20),
                            .98-.029*ramp((t-.42)/.43))
                return .869,.955
            ts=steps(a,b,max(4,int((b-a)*38)))
            for idx,k in enumerate(['paint','black','glass','black','paint']):
                rows=[]
                for t in ts:
                    l,h=bounds(t)
                    limits=[.815,l-.009,l,h-.009,h,1]
                    rows.append([glass(t,u*sg) for u in steps(limits[idx],limits[idx+1],10)])
                tag=k if a==-.56 or b==-.686 else 'paint'
                p.strip(rows,m[tag],flip=sg<0)
        for t in [-.56,.815,-.686]:
            p.pipe([glass(t,u*sg,.001) for u in steps(.824,.98,12)],.007,m['black'])
        p.pipe([glass(t,.819*sg,.001) for t in steps(.114,1.01,32)],.008,m['black'])
        p.pipe([glass(t,.978*sg,.003) for t in steps(-.567,.815,40)],.005,m['black'])
        # Mirror is mounted on an angled aerofoil, housing leans out at the tip.
        p.pipe([(sg*.824,.609,.662),(sg*.851,.614,.708),(sg*.927,.63,.795)],.024,m['paint'],14)
        p.strip([[(sg*(.95+rx*cos(a)),t,.804+.024*cos(a)+rz*sin(a)) for a in steps(0,2*pi,32)[:-1]]
                 for t,rx,rz in [(.565,.095,.04),(.571,.113,.046),(.599,.119,.052),(.639,.111,.051),
                                 (.683,.079,.036),(.701,.029,.015),(.703,.004,.002)]],
                m['paint'],wrap=True,cap=True,flip=sg>0)
        for y,k in ((.561,'black'),(.559,'chrome')):
            p.strip([[(sg*(.95+(.100 if k=='black' else .094)*cos(a)),t,.804+.024*cos(a)+.039*sin(a))
                     for a in steps(0,2*pi,32)[:-1]] for t in (y,y+.007)],m[k],wrap=True,cap=True,flip=sg>0)
        # Seats, head restraints, upper steering arc and curved dashboard under tinted glass.
        p.box((sg*.335,-.289,.742),(.38,.117,.289),m['leather'],(-.18,0,0))
        p.box((sg*.335,-.319,.868),(.219,.121,.14),m['black'])
        p.pipe([glass(1.034,.356*sg,.001),glass(.975,.121*sg,.010),glass(.987,.062*sg,.006)],.005,m['black'])
        p.pipe([glass(.987,u*sg,.005) for u in steps(.033,.745,26)],.005,m['black'])
    p.box((0,.649,.639),(1.297,.368,.102),m['black'])
    p.pipe([(-.358+.148*cos(a),.37-.046*sin(a),.673+.143*sin(a)) for a in steps(0,2*pi,40)],.016,m['black'])
    # Central air scoop and exhaust slots along the glass engine cover.
    p.strip([[(u*w,t,z-(.02+.022*u*u)*u*u) for u in steps(-1,1,22)]
             for t,w,z in [(-.866,.158,.908),(-.593,.19,1.007),(-.45,.187,1.036),(-.235,.17,1.047),
                          (-.18,.152,1.043),(-.164,.138,1.037)]],m['paint'])
    p.strip([[(u*.139,-.164,z-.038*u**4) for u in steps(-1,1,26)] for z in (1.005,1.037)],m['recess'])
    for sg in (-1,1):
        for t in steps(-1.554,-.808,14):
            p.pipe([glass(t+.019*u,sg*u,.004) for u in steps(.704,.808,7)],.007,m['recess'])
    p.emit('S7 | Roof feed, wraparound glazing and mirrors')

def nose(p,m):
    def at(x,z,d=0):
        u=abs(x)/.789
        q=max(0,(.304-z)/.195)
        return Vector((x,sweep(FRONT,u)-(.015*q+.018*q*q)*(1-u**10)+d,z))
    # Black perforated centre panel, laid back towards the chin.
    def center(u,v,d):
        return at((.545-.102*v)*u,.131+.012*u*u+v*(.138-.032*u**6),d)
    p.strip([[center(u,v,.006) for u in steps(-1,1,42)] for v in steps(0,1,12)],m['recess'],flip=True)
    for u in steps(-.98,.98,61):
        p.pipe([center(u,v,.008) for v in steps(.03,.97,5)],.0016,m['black'],5)
    for v in steps(.1,.9,8):
        p.pipe([center(u,v,.007) for u in steps(-.987,.987,42)],.0016,m['darkmetal'],5)
    for v in (0,1):
        p.pipe([center(u,v,.009) for u in steps(-1,1,40)],.006,m['black'])
    for sg in (-1,1):
        p.pipe([center(sg,v,.011) for v in steps(0,1,10)],.006,m['black'])
        # Outboard ducts with a diagonally twisted body-colour splitter.
        def duct(u,v,d):
            l=.564-.085*v
            h=.696+.049*sin(v*pi*.78)
            return at(sg*(l+(h-l)*u),.169+.007*u+(.104+.016*u)*v,d+.014*u**5)
        p.strip([[duct(u,v,.005) for u in steps(0,1,22)] for v in steps(0,1,9)],m['recess'],flip=sg>0)
        for v in (0,1):
            p.pipe([duct(u,v,.013) for u in steps(0,1,21)],.004,m['black'])
        p.strip([[duct(u,v,d) for u,d in ((.29,.011),(.49,.022),(.55,.022),(.65,.012))]
                 for v in steps(-.034,1.018,11)],m['paint'],flip=sg>0)
        # Bonnet and front fender joints, reflective markers above splitter strakes.
        p.pipe([top(t,sg*u,.001) for t,u in through([(.886,.563),(1.38,.524),(1.93,.443),
                  (2.146,.409),(2.222,.39),(2.232,.315),(2.231,.166),(2.228,0)],8)],.0025,m['black'],7)
        p.pipe([side(t,.362,sg,.001) for t in steps(1.72,2.242,29)],.0019,m['darkmetal'])
        for k,z,r in [('chrome',.315,.014),('amber',.315,.011)]:
            p.pipe([side(t,z,sg,.006 if k=='amber' else .001) for t in steps(1.884,2.044,17)],r,m[k])
        # Four blades ahead of the front wheel. Their silhouette shortens at the nose.
        def vent(u,v,d):
            t=1.754+u*.489-.093*v*u
            return side(t,.113+v*(.156-.059*u**3),sg,d)
        p.strip([[vent(u,v,.004) for u in steps(0,1,34)] for v in steps(0,1,10)],m['recess'],flip=sg<0)
        for a in (.155,.39,.621,.838):
            p.strip([[vent(a+d,v,h) for d,h in ((-.084,.003),(.015,.022),(.038,.022),(.067,.003))]
                    for v in steps(.0,1.006,7)],m['paint'],flip=sg<0)
        # Teardrop light wells are fitted to bonnet stations. Projector surrounds
        # and glass are bent through the same surface as the painted quarter.
        def light(u,v,h=0):
            t=2.238-.513*v-.018*u+.013*sin(u*pi)*v**5
            lo=.535+.168*v
            hi=.902+.045*sin(v*pi)
            bulge=.012*(1-v)**3+.097*(1-sqrt(max(0,1-v**4)))
            lo+=bulge
            hi-=.18*(1-sqrt(max(0,1-(1-v)**5)))+.078*(1-sqrt(max(0,1-v**5)))
            return top(t,sg*(lo+(hi-lo)*u),h)
        p.strip([[light(u,v,.004) for u in steps(0,1,19)] for v in [(.5-.5*cos(a)) for a in steps(0,pi,52)]],m['black'],flip=sg>0)
        for u in (0,1):
            p.pipe([light(u,v,.005) for v in [(.5-.5*cos(a)) for a in steps(0,pi,52)]],.004,m['recess'])
        for v in (0,1):
            p.pipe([light(u,v,.005) for u in steps(0,1,19)],.004,m['recess'])
        for i,(x,y,r) in enumerate(((.297,.477,.050),(.642,.585,.059),(.806,.411,.026))):
            for k,inner,outer,z in [('darkmetal',.82,1.12,.007),('chrome',.75,.87,.011),
                                    ('glass',.0,.76,.009),('alloy',.30,.38,.013)]:
                p.strip([[light(x+cos(a)*u*r*3.65,y+sin(a)*u*r*2.55,z+.002*(1-u*u))
                          for a in steps(0,2*pi,31)[:-1]] for u in (max(.001,inner),outer)],
                        m['amber' if i==2 and k=='chrome' else k],wrap=True,flip=sg<0)
        p.strip([[light(u,v,.008+.016*sin(pi*u)*sin(pi*v)) for u in steps(0,1,28)]
                 for v in [(.5-.5*cos(a)) for a in steps(0,pi,52)]],m['lens'],flip=sg>0)
        p.pipe([light(.075,v,.013) for v in steps(.061,.513,18)],.0026,m['alloy'])
        for t in (1.119,1.165,1.211,1.257):
            p.pipe([top(t+.03*u,sg*u,.002) for u in steps(.695,.91,14)],.006,m['recess'],9)
    # NACA feed and hood shield.
    for sign in (-1,1):
        p.strip([[top(t,sign*u*(.099+.046*v),.004+.013*v) for u in steps(0,1,12)]
                 for v,t in enumerate((1.313,1.412))],m['recess'],flip=sign<0)
        p.strip([[top(t,sign*(.099+.039*v),.004+.012*v),top(t,sign*(.135+.023*v),.003)]
                 for v,t in enumerate((1.313,1.412))],m['paint'],flip=sign<0)
    for s,k,d in ((.034,'chrome',.003),(.029,'black',.004)):
        p.strip([[top(t,u,d) for u in steps(-s,s,10)] for t in (2.248,2.248+s*1.1)],m[k])
    for i in range(-2,3):
        p.pipe([top(2.254,i*.009+.004,.005),top(2.272,i*.009-.003,.005)],.0026,m['alloy'])
    p.emit('S7 | Projector pods, bonnet and air dam')

def flanks(p,m):
    for sg in (-1,1):
        # Upper character line interrupted by the wheel openings.
        def belt(t):
            return section(t)[2]-.128+.048*ramp((-t-.55)/.66)
        for a,b in [(-2.233,-1.724),(-.995,1.052)]:
            path=[side(t,belt(t),sg,.0005) for t in steps(a,b,82) if belt(t)>arch(t)]
            if len(path)>2:p.pipe(path,.0028,m['darkmetal'],7)
        def flank(t,z,d):
            return side(t,z,sg,d)
        for path in [
            [(.671,.681),(.663,.586),(.64,.496),(.613,.361),(.598,.318),(.558,.311),(.18,.302),
             (-.186,.299),(-.342,.31),(-.377,.36),(-.435,.515),(-.479,.698)],
            [(.862,.233),(.704,.25),(.4,.261),(.04,.277),(-.317,.282),(-.822,.292)]]:
            p.pipe([flank(t,z,.0015) for t,z in through(path,8)],.0027,m['black'],7)
        # Deep vertical louvers behind the door and lower ram-air recess.
        def gill(u,v,d):
            t=-.376-.378*u-.093*v
            return flank(t,.299+.013*u+v*(belt(t)-.307-.013*u),d)
        p.strip([[gill(u,v,.005) for u in steps(0,1,24)] for v in steps(0,1,22)],m['recess'],flip=sg>0)
        for i in range(1,4):
            p.strip([[gill(i*.25+du,v,d) for du,d in ((-.112,.003),(-.05,.018),(-.018,.023),
                        (.004,.023),(.019,.019),(.021,.003))] for v in steps(-.012,1.008,22)],
                    m['paint'],flip=sg>0)
        p.strip([[flank(t-.035*v,.138+v*(.124-.036*ramp((t+.581)/.15)),.013)
                 for t in steps(-.873,-.421,27)] for v in steps(0,1,14)],m['recess'],flip=sg<0)
        for i in range(3):
            t=-.58-.097*i
            p.pipe([flank(t-.038*v,.151+v*.094,.015) for v in steps(0,1,10)],.006,m['darkmetal'])
        for t,z,r,k in ((.824,.506,.018,'amber'),(-.278,.683,.013,'chrome')):
            p.rod(flank(t,z,-.013),flank(t,z,.005),r,m[k],22)
        p.pipe([flank(t,.458,.002) for t in steps(-2.135,-1.93,15)],.009,m['red'])
    p.emit('S7 | Door cuts, side scoops and strakes')

def tail(p,m):
    def rear(x,z,d):
        u=abs(x)/.85
        q=(.77-z)/.55
        return (x,sweep(BACK,u)+(.015*q+.018*q*q)*(1-u**10)-d,z)
    def panel(a,b,l,h):
        p.strip([[rear(x,z,.009) for x in steps(a,b,48)] for z in steps(l,h,5)],m['recess'])
    panel(-.804,.804,.532,.722)
    panel(-.407,.407,.288,.487)
    for sg in (-1,1):
        panel(sg*.455,sg*.745,.327,.478)
        p.pipe([rear(sg*x,.402,.02) for x in steps(.445,.752,18)],.015,m['paint'])
        for x in (.568,.722):
            for r,d,k in ((.079,.021,'black'),(.072,.025,'chrome'),(.066,.027,'red'),
                          (.049,.029,'red'),(.022,.03,'red' if x<.72 else 'amber')):
                p.rod(rear(sg*x,.63,0),rear(sg*x,.63,d),r,m[k],48)
        for x in (.247,.356):
            p.rod(rear(sg*x,.375,0),rear(sg*x,.375,.052),.049,m['chrome'],30)
            p.rod(rear(sg*x,.375,.046),rear(sg*x,.375,.053),.043,m['recess'],30)
        for x in (.24,.57,.741):
            p.strip([[(sg*x+dx,t,z) for t,z in [(-1.83,.123),(-2.303,.122),(-2.344,.238),(-1.85,.225)]]
                     for dx in (-.005,.005)],m['black'],cap=True,wrap=True,smooth=False)
    for z in steps(.555,.71,5):
        p.pipe([rear(x,z,.016) for x in steps(-.48,.48,36)],.007,m['darkmetal'])
    for x in steps(-.47,.47,6):
        p.rod(rear(x,.54,.011),rear(x,.719,.011),.006,m['darkmetal'])
    p.box((0,-2.315,.39),(.311,.021,.137),m['black'])
    p.box((0,-2.328,.419),(.096,.005,.038),m['red'])
    # Swept moulded lip above the deck, and the dark rear diffuser.
    p.strip([[(x,y+.092*(x/.907)**4,z+.033*(x/.907)**4) for y,z in [
                (-2.132,.76),(-2.265,.809),(-2.34,.829),(-2.357,.818),(-2.344,.790),(-2.25,.746)]]
             for x in steps(-.907,.907,58)],m['paint'],cap=True,wrap=True)
    p.strip([[(x,y,z) for y,z in [(-1.85,.119),(-2.366,.216),(-2.351,.246),(-1.85,.19)]]
             for x in (-.782,.782)],m['black'],wrap=True,cap=True)
    p.emit('S7 | Kamm tail, exhausts and diffuser')

def build(root,m):
    p=Parts(root)
    shell(p,m)
    canopy(p,m)
    nose(p,m)
    flanks(p,m)
    tail(p,m)
