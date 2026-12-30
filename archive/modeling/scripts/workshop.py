"""Garage blockout modules. Metres, +Z up. No dependencies on scene state.

Cinema references: 00:59:59 (fleet), 01:00:05 (workstation), 01:04:39.7
(vehicle ordering). Generic proportion models, not manufacturer geometry.
The cars face +Y and the bench user faces +Y. Move/rotate the returned roots.
"""
from math import cos, sin, pi, sqrt, exp, radians
from mathutils import Euler, Vector
import bpy

# Linear grey values; rendered materials and workbench preview use the same palette.
_STOCK = {
    'Inox': (.52, .78, .25), 'Rim': (.66, .82, .19), 'Frame': (.21, .68, .31),
    'Black': (.047, .22, .36), 'Trim': (.018, .15, .34), 'Rubber': (.024, 0, .58),
    'Leather': (.082, 0, .46), 'Glass': (.052, .25, .13), 'Panel': (.134, .3, .19),
    'Light': (.80, .16, .21), 'Paper': (.76, 0, .68), 'Box': (.32, 0, .70),
    'Pearl': (.68, .38, .23), 'Ink': (.103, .33, .21), 'Clay': (.38, .39, .21),
    'Smoke': (.26, .5, .23),
}
_SIGNS = (-1, 1)


def _material(key):
    name = 'Workshop.Mat.' + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    value, metal, rough = _STOCK[key]
    m = bpy.data.materials.new(name)
    rgba = (value * .98, value, value * 1.015, 1)
    m.diffuse_color, m.metallic, m.roughness = rgba, metal, rough
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = rgba
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    return m


def _root(prefix, name):
    col = bpy.data.collections.new(prefix + '.' + name)
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new(prefix + '.Root', None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = .4
    col.objects.link(root)
    return root


class _Parts:
    """Batch each editable component, keeping draw calls low on the full set."""
    def __init__(self, root):
        self.root = root
        self.vertices, self.faces, self.info, self.palette = [], [], [], {}

    def face(self, vs, key, smooth=False):
        idx = self.palette.setdefault(key, len(self.palette))
        self.faces.append(vs)
        self.info.append((idx, smooth))

    def strip(self, rows, key, wrap=False, cap=False, smooth=True, flip=False):
        start, width = len(self.vertices), len(rows[0])
        for j, row in enumerate(rows):
            self.vertices.extend(row)
            if j:
                off = start+(j-1)*width
                for k in range(width if wrap else width-1):
                    a, b = off+k, off+(k+1)%width
                    f = (a, b, b+width, a+width)
                    self.face(f[::-1] if flip else f, key, smooth)
        if cap:
            end = len(self.vertices)
            self.face(tuple(range(start, start+width))[::-1 if not flip else 1], key)
            self.face(tuple(range(end-width, end))[::-1 if flip else 1], key)

    def box(self, center, size, key, angles=(0,0,0)):
        a, b, c = (s*.5 for s in size)
        base, rot = Vector(center), Euler(angles).to_matrix()
        self.strip([[base + rot @ Vector((x,y,z)) for x,y in
                     ((-a,-b),(a,-b),(a,b),(-a,b))] for z in (-c,c)],
                   key, wrap=True, cap=True, smooth=False)

    def pipe(self, points, radius, key, n=10, cap=True):
        path = [Vector(p) for p in points]
        rows = []
        side = None
        for j, p in enumerate(path):
            axis = (path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
            if side is None:
                side = axis.orthogonal().normalized()
            side = (side-axis.dot(side)*axis).normalized()
            up = axis.cross(side)
            rows.append([p+radius*(side*cos(2*pi*i/n)+up*sin(2*pi*i/n)) for i in range(n)])
        self.strip(rows, key, wrap=True, cap=cap)

    def rod(self, a, b, radius, key, n=12):
        self.pipe([a,b], radius, key, n)

    def flush(self, name, bevel=0):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices, [], self.faces)
        for key in self.palette:
            data.materials.append(_material(key))
        for face, (idx,smooth) in zip(data.polygons, self.info):
            face.material_index = idx
            face.use_smooth = smooth
        data.update()
        obj = bpy.data.objects.new(name, data)
        self.root.users_collection[0].objects.link(obj)
        obj.parent = self.root
        if bevel:
            mod = obj.modifiers.new('Edge fillets', 'BEVEL')
            mod.segments, mod.width = 3, bevel
            mod.harden_normals = True
        self.__init__(self.root)
        return obj


def _wheel(parts, radius, width, spokes, name):
    """Axis is X; one wheel mesh is shared at all four corners."""
    b, r, count = width/2, radius, 40
    rim = r * (.605 if spokes == 8 else .711)
    def turn(coords, material):
        rows = [[(x,rad*cos(2*pi*i/count),rad*sin(2*pi*i/count))
                 for i in range(count)] for x,rad in coords]
        parts.strip(rows, material, wrap=True)

    turn([(-b*.94,rim),(-b,rim+.024),(-b,r-.038),(-b*.9,r-.013),
          (-b*.65,r-.002), (0,r),(b*.65,r-.002),(b*.9,r-.013),
          (b,r-.038),(b,rim+.024),(b*.94,rim)],'Rubber')
    for x in (-.048,0,.048):
        turn([(x-.003,r-.00005),(x+.003,r-.00005)],'Trim')
    turn([(-b*.94,rim-.018),(-b,rim-.007),(-b*.94,rim),(b*.94,rim),
          (b,rim-.007),(b*.94,rim-.018),(-b*.94,rim-.018)],'Rim')
    for sign in _SIGNS:
        x = b*sign
        parts.rod((x*.34,0,0),(x*.45,0,0),rim*.78,'Frame',32)
        parts.rod((x*.45,0,0),(x*.86,0,0),.069,'Rim',20)
        parts.rod((x*.86,0,0),(x*.92,0,0),.043,'Black',16)
        for j in range(spokes):
            angle = j*2*pi/spokes
            def spoke(t,dx,dy):
                rad = rim*t
                return (x*dx,rad*cos(angle)-dy*sin(angle),rad*sin(angle)+dy*cos(angle))
            def section(t,u,w):
                row = [spoke(t,u+d,v) for d,v in
                       ((-.10,-w),(-.10,w),(.1,w),(.1,-w))]
                return row if sign>0 else row[::-1]
            parts.strip([section(.15,.68,.027),section(.62,.79,.019),section(.98,.90,.014)],
                        'Rim', wrap=True, cap=True, smooth=False)
    return parts.flush(name)


def _sample(pts, t):
    """Hermite interpolation along the car's longitudinal body stations."""
    for i, ((a, v), (b, w)) in enumerate(zip(pts,pts[1:])):
        if t <= b:
            prev, nxt = pts[max(0,i-1)], pts[min(len(pts)-1,i+2)]
            m0 = (w-prev[1])/(b-prev[0])*(b-a)
            m1 = (nxt[1]-v)/(nxt[0]-a)*(b-a)
            u = (t-a)/(b-a)
            return v+(w-v)*u*u*(3-2*u)+u*(u-1)*(m0*(u-1)+m1*u)
    return pts[-1][1]


# x, style, nominal length, width, roof height, tire radius, axle half-span, finish
_FLEET = (
    (4.65, 'Fastback', 4.53, 1.91, 1.295, .346, 1.342, 'Pearl'),
    (1.55, 'Roadster', 4.02, 1.78, 1.185, .345, 1.145, 'Ink'),
    (-1.55, 'Wedge',   4.57, 2.01, 1.128, .338, 1.365, 'Clay'),
    (-4.65, 'GT',      4.28, 1.89, 1.226, .336, 1.287, 'Smoke'),
)


def _car(group, spec):
    x, typ, length, width, height, r, axle, paint = spec
    prefix = 'Vehicles.'+typ
    root = bpy.data.objects.new(prefix,None)
    group.users_collection[0].objects.link(root)
    root.empty_display_size = .2
    root.parent = group
    root.location.x = x
    l, w = length/2, width/2
    road, wedge = typ=='Roadster', typ=='Wedge'
    parts = _Parts(root)
    tire_width = .252 if not wedge else .285
    track = w-tire_width*.5-.012
    tire = _wheel(parts,r,tire_width,{'Fastback':10,'Roadster':8,'Wedge':5,'GT':7}[typ],
                  prefix+'.Wheel')
    for k,(side,pos) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
        obj = tire if not k else tire.copy()
        if k:
            group.users_collection[0].objects.link(obj)
        obj.location = (side*track,pos*axle,r)
        obj.parent = root

    # Variable shoulder height follows each wheel arch. Lower quarter panels
    # terminate at the arch lip, exposing the tires rather than covering them.
    arch_radius = r+.037
    points = {-l+i*length/58 for i in range(59)}
    for sy in _SIGNS:
        for j in range(25):
            points.add(sy*axle+arch_radius*cos(pi*j/24))
        for dx in _SIGNS:
            points.update((sy*axle+dx*(arch_radius+.02),sy*axle+dx*(arch_radius+.065)))
    points = sorted(points)
    rear_h = .77 if not road else .69
    nose_h = .45 if wedge else (.585 if road else .535)
    waist_h = .735 if wedge else (.79 if road else .82)
    def station(y):
        t = y/l
        wy = w*_sample([(-1,.86),(-.85,.964),(-.60,1),(-.08,.95),
                        (.58,.993),(.84,.955),(.96,.84),(1,.734)],t)
        center = _sample([(-1,rear_h-.105),(-.8,rear_h),(-.53,waist_h-.042),
                          (0,waist_h),(.39,waist_h-.045),(.75,nose_h+.104),
                          (1,nose_h)],t)
        d = abs(abs(y)-axle)
        edge = _sample([(-1,rear_h-.085),(-.8,.811),(-.57,.833),(0,waist_h-.02),
                        (.56,.785),(.73,.727),(.89,nose_h+.105),(1,nose_h-.055)],t)
        edge += .063*exp(-(d/.42)**2)
        if d <= arch_radius:
            low = r+sqrt(max(0,arch_radius**2-d*d))
        else:
            low = .158+(r-.158)*max(0,1-(d-arch_radius)/.065)
        return wy,center,max(edge,low+.082),low
    def hood(y,u):
        wy,mid,edge,_ = station(y)
        return (wy*u,y,mid+(edge-mid)*abs(u/.82)**2)
    profile = []
    for yy in points:
        wy,mid,edge,lo = station(yy)
        depth = edge-lo
        a = [(.941*wy,yy,lo),(.974*wy,yy,lo+.016),(.987*wy,yy,lo+.17*depth),
             (wy,yy,lo+.56*depth),(.993*wy,yy,lo+.77*depth),
             (.965*wy,yy,lo+.89*depth),(.914*wy,yy,lo+.97*depth)]
        top = [hood(yy,u) for u in (-.82,-.68,-.55,-.36,-.2,0,.2,.36,.55,.68,.82)]
        profile.append([(-px,py,pz) for px,py,pz in a]+top+a[::-1])
    parts.strip(profile,paint,cap=True)
    for sy in _SIGNS:
        for side in _SIGNS:
            rim = []
            for j in range(29):
                angle = pi*j/28
                yy = sy*axle+arch_radius*cos(angle)
                wy,_,_,_ = station(yy)
                zz = r+arch_radius*sin(angle)
                rim.append([(side*wy*f,yy,zz) for f in (.68,.94,.971)])
            parts.strip(rim,'Trim',flip=side<0)
    parts.flush(prefix+'.SculptedBody')
    parts.box((0,0,.319),(width*.651,length*.95,.29),'Black')
    parts.box((0,0,.285),(width*.95,2*(axle-arch_radius-.03),.27),paint)
    for sy in _SIGNS:
        end = axle+arch_radius+.035
        parts.box((0,sy*(l+end)/2,.253),(width*.76,l-end,.19),paint)
        parts.box((0,sy*(l-.04),.145),(width*.8,.155,.041),'Trim')
    parts.flush(prefix+'.Undertray',.007)

    # Slightly recessed intakes with shaped bezels. The front graphic is
    # intentionally different for each blockout, even at thumbnail size.
    def intake(cx,cz,rx,rz,power,shear):
        def curve(x):
            return (1 if x>0 else -1)*abs(x)**power
        def ring(margin,dy):
            row=[]
            for j in range(36):
                theta=pi*j/18
                u,v=curve(cos(theta)),curve(sin(theta))
                row.append((cx+(rx+margin)*u*(1+shear*v),l+dy,cz+(rz+margin)*v))
            return row
        # Positive y is the outward normal in the local front view.
        contour=ring(0,.006)
        start=len(parts.vertices)
        parts.vertices.extend(contour)
        parts.face(tuple(range(start,start+36))[::-1],'Trim')
        parts.strip([contour,ring(-.005,.031),ring(.003,.04),
                     ring(.013,.038),ring(.023,-.002)],'Rim' if road else paint,wrap=True)
        for dh in (-.52,-.26,0,.26,.52):
            breadth=rx*(1+shear*dh)*(.96-.365*dh**2)
            parts.box((cx,l+.011,cz+dh*rz),(2*breadth,.006,.005),'Frame')
    if road:
        intake(0,.33,.346,.126,.92,.03)
    elif wedge:
        intake(0,.253,.425,.078,.29,.09)
    elif typ=='GT':
        intake(0,.315,.557,.117,.58,-.15)
    else:
        intake(0,.307,.349,.125,.33,.09)
    for side in _SIGNS:
        if typ=='Fastback':
            intake(side*.527,.296,.101,.079,.28,-.02)
        if wedge:
            intake(side*.57,.282,.067,.066,.46,.06)
        if road:
            parts.rod((side*.36,l+.017,.229),(side*.658,l-.042,.235),.024,'Rim')
    parts.flush(prefix+'.Intakes')
    for side in _SIGNS:
        parts.box((side*.503*w,-l-.009,.542),(.394,.023,.063),'Trim')
        parts.box((side*.503*w,-l-.021,.543),(.344,.004,.023),'Frame')
        if road:
            parts.rod((side*.64*w,l-.127,.504),(side*.64*w,l+.03,.536),.098,'Rim',24)
            parts.rod((side*.64*w,l+.02,.535),(side*.64*w,l+.037,.543),.084,'Light',24)
        else:
            lamp = []
            for j in range(10):
                t=j/9
                yy=l*(.796+.184*t)
                center=.726-.109*t if wedge else .676-.054*t
                h=(.16 if wedge else .116)*(sin(pi*t)**(.49 if not wedge else .29))+.003
                row=[]
                for u in (center-h,center,center+h):
                    xx,_,zz=hood(yy,side*u)
                    row.append((xx,yy,zz+.009))
                lamp.append(row)
            parts.strip(lamp,'Glass',flip=side<0)
            parts.pipe([row[0] for row in lamp[2:-1]],.008,'Light',6)
            if not wedge:
                for j in (3,6):
                    xx,yy,zz=lamp[j][1]
                    parts.rod((xx,yy-.002,zz-.009),(xx,yy+.003,zz+.007),.033,'Panel',16)

        parts.rod((side*.502,-l-.024,.242),(side*.502,-l+.061,.242),.064,'Rim',20)
        parts.rod((side*.502,-l-.028,.242),(side*.502,-l-.023,.242),.052,'Trim',20)
    parts.flush(prefix+'.Bumpers',.009)

    if road:
        parts.box((0,-.306,.803),(1.163,.865,.052),'Leather')
        for side in _SIGNS:
            parts.box((.312*side,-.571,.872),(.411,.121,.191),'Leather',(.165,0,0))
            parts.box((.312*side,-.606,1.015),(.23,.112,.147),'Leather',(.165,0,0))
        parts.flush(prefix+'.OpenSeats',.045)
        for side in _SIGNS:
            hoop = [(.312*side+.171,-.802,.736)]
            for j in range(13):
                t=pi*j/12
                hoop.append((.312*side+.171*cos(t),-.802,1.028+.171*sin(t)))
            parts.pipe(hoop+[(.312*side-.171,-.802,.736)],.019,'Rim')
            for a,b in ((.163,.998),(-.998,-.535)):
                stripe=[]
                for j in range(21):
                    yy=l*(a+(b-a)*j/20)
                    stripe.append([(x,y,z+.004) for x,y,z in
                                   [hood(yy,side*.033),hood(yy,side*.221)]])
                parts.strip(stripe,'Light',flip=side<0)
            parts.rod((side*w*.991,-.755,.193),(side*w*.991,.733,.193),.052,'Rim')
        wind=[[(u*w*(.773-.031*v),.35-v*.221-.101*u*u,.784+v*.392-.014*u*u)
               for u in [j/10 for j in range(-10,11)]] for v in (0,.5,1)]
        parts.strip(wind,'Panel',flip=True)
        for row in (wind[0],wind[-1]):
            parts.pipe(row,.016,'Rim')
        for i in (0,-1):
            parts.pipe([line[i] for line in wind],.021,'Rim')
        parts.flush(prefix+'.RollBars')
    else:
        # Rear glass, roof, windshield and quarter lights meet at shared rails.
        tail = -.737*l if typ=='Fastback' else -.662*l
        nose = (.525 if wedge else .434)*l
        back_ridge = -.342*l if typ=='Fastback' else -.288*l
        front_ridge = (.143 if wedge else .091)*l
        def canopy(y):
            u=(y-tail)/(nose-tail)
            ztop=_sample([(tail,rear_h-.045),(back_ridge,height-.032),
                          ((back_ridge+front_ridge)/2,height),
                          (front_ridge,height-.048),(nose,waist_h-.076)],y)
            half=w*(.704-.095*sin(u*pi))
            foot=w*(.775+.074*sin(u*pi))
            zbase=station(y)[1]-.032
            outer=max(zbase+.016,ztop-.044)
            return [(-foot,y,zbase),(-half-.035,y,outer-.03),(-half,y,outer),
                    (-half*.81,y,ztop-.018),(0,y,ztop),(half*.81,y,ztop-.018),
                    (half,y,outer),(half+.035,y,outer-.03),(foot,y,zbase)]
        for a,b,key in ((tail,back_ridge,'Glass'),(back_ridge,front_ridge,paint),
                        (front_ridge,nose,'Glass')):
            grid=[canopy(a+(b-a)*j/14) for j in range(15)]
            parts.strip([row[2:7] for row in grid],key)
            for side in _SIGNS:
                parts.strip([row[:3] if side<0 else row[6:] for row in grid],
                            paint if a==tail and wedge else 'Glass')
                parts.pipe([row[2 if side<0 else 6] for row in grid],.024,paint,8)
        for side in _SIGNS:
            frame=canopy(back_ridge+.091)
            parts.rod((side*w*.826,back_ridge+.03,waist_h-.045),
                      frame[2 if side<0 else 6],.027,'Trim')
        parts.flush(prefix+'.Greenhouse')
    for side in _SIGNS:
        y = .246 if road else .64
        parts.rod((side*w*.788,y,.742),(side*w*1.066,y,.9),.017,'Black')
        parts.box((side*w*1.046,y,.91),(.156,.11,.087),paint)
        parts.box((side*w*1.046,y-.054,.91),(.129,.009,.062),'Rim')
        if not road:
            # Dark sill runs below a shallow air inlet.
            parts.box((side*.965*w,0,.188),(.061,2*(axle-arch_radius-.035),.043),'Trim')
            for k in range(3 if wedge else 1):
                parts.box((side*.969*w,-.7+.064*k,.561),(.031,.031,.208),
                          'Trim',(-.45,0,0))
            parts.box((side*.958*w,-.421,.676),(.024,.142,.018),'Rim')
    parts.flush(prefix+'.MirrorsAndSills',.012)
    if wedge:
        for side in _SIGNS:
            parts.box((side*.537,-l+.23,.858),(.041,.206,.219),'Frame',(.31,0,0))
            parts.box((side*.849,-l+.245,1.00),(.026,.343,.136),paint)
        parts.box((0,-l+.23,.974),(1.71,.237,.046),paint,(.065,0,0))
        parts.flush(prefix+'.RearWing',.013)
    return root


def build_cars():
    root = _root('Vehicles','WindowLine')
    root['purpose'] = 'Four vehicle scale studies. 00:59:59 / 01:04:39.7. Front faces +Y.'
    for spec in _FLEET:
        _car(root,spec)
    return root


def _desk(parts):
    # Open stainless steel table, lower shelf and a pair of side cabinets.
    parts.box((0,0,.899),(1.96,.93,.052),'Inox')
    parts.box((0,0,.844),(1.908,.878,.064),'Frame')
    parts.box((0,0,.092),(1.884,.852,.056),'Inox')
    for side in _SIGNS:
        for depth in _SIGNS:
            x,y = side*.922,depth*.404
            parts.box((x,y,.465),(.043,.043,.826),'Inox')
            parts.rod((x,y,0),(x,y,.057),.026,'Black')
        x = side*1.519
        parts.box((x,-.495,.878),(.796,1.19,.046),'Inox')
        parts.box((x,-.495,.825),(.73,1.15,.06),'Frame')
        parts.box((x,-.487,.441),(.732,1.106,.704),'Frame')
        for dy in (-.905,-.08):
            for sign in _SIGNS:
                wx=x+sign*.302
                parts.rod((wx-.029,dy,.071),(wx+.029,dy,.071),.071,'Rubber',16)
        inner = x-side*.366
        for j in range(5):
            z=.204+j*.127
            parts.box((inner,-.487,z),(.025,1.066,.116),'Black')
            parts.box((inner-side*.023,-.487,z+.033),(.032,.813,.018),'Inox')
        for j in range(5):
            parts.box((x,-1.045,.48+j*.039),(.582,.013,.016),'Trim')
    parts.flush('Workshop.BenchFrame',.005)
    # Pressed sheet bins, card boxes, and paper cross-sections on the shelf.
    for j in range(5):
        x=-.708+.351*j
        h=.19+.045*(j%3)
        key='Black' if j<3 else 'Box'
        parts.box((x,0,.13),(.31,.61,.022),key)
        for side in _SIGNS:
            parts.box((x+side*.153,0,.12+h/2),(.009,.61,h),key)
            parts.box((x,side*.3,.12+h/2),(.30,.011,h),key)
        parts.box((x,-.307,h+.064),(.118,.005,.029),'Paper')
        if j in (0,3):
            for i in range(5):
                parts.box((x-.12+.046*i,.012,.242),(.027,.441,.242+.012*i),'Frame',
                          (0,.132,0))
    parts.flush('Workshop.ShelfBins',.003)


def _monitor(parts, sx):
    x,y=sx*1.75,.345
    prefix = 'Workshop.ScreenWest' if sx<0 else 'Workshop.ScreenEast'
    parts.rod((x,y,0),(x,y,.036),.273,'Frame',36)
    parts.rod((x,y,.036),(x,y,.063),.181,'Black',32)
    parts.rod((x,y,.062),(x,y,2.075),.026,'Inox',16)
    for h in (1.455,2.071):
        parts.rod((x,y,h-.057),(x,y,h+.057),.047,'Black',16)
        parts.rod((x,y,h),(x-.056*sx,y-.091,h),.029,'Frame',12)
    parts.flush(prefix+'.Post')
    # Each monitor is modelled around its pivot then pitched down and toed in.
    for j in range(2):
        parts.box((0,0,0),(.752,.058,.471),'Black')
        parts.box((0,.05,0),(.33,.061,.292),'Frame')
        parts.box((0,-.03,0),(.716,.008,.427),'Panel')
        parts.box((.326,-.034,-.223),(.021,.003,.004),'Light')
        parts.box((0,-.035,.188),(.677,.002,.01),'Frame')
        for col in _SIGNS:
            lx=col*.265
            parts.box((lx,-.035,.022),(.118,.002,.293),'Glass')
            for line in range(10):
                k=((line*3+col*5+j+sx)%7)*.009+.027
                parts.box((lx-.049+k*.5,-.037,.133-line*.022),
                          (k,.001,.003),'Inox' if line%4 else 'Rim')
        # Abstract instrument dials mark the scale of the visible display.
        for radius,thick in ((.133,.002),(.109,.0018),(.054,.0015)):
            arc=[(radius*cos(i*pi/20),-.037,radius*sin(i*pi/20)+.012)
                 for i in range(41)]
            parts.pipe(arc,thick,'Inox',5,cap=False)
        for i in range(27):
            h=.007+.011*(1+sin(i*.7+sx*j*3))
            parts.box((-.32+i*.024,-.036,-.188+h*.5),(.013,.001,h),'Inox')
        panel=parts.flush(prefix+'.Display.'+str(j+1),.0025)
        panel.location=(x-.061*sx,y-.149,1.455+.616*j)
        panel.rotation_euler=(radians(2+j*9),0,-sx*radians(17))
        parts.pipe([(x-.061*sx,y-.107,1.426+.616*j),(x-.09*sx,y,1.27+.616*j),
                    (x-.113*sx,y+.073,1.211+.616*j),(x-.051*sx,y+.109,1.135+.616*j),
                    (x+.034*sx,y+.069,1.101+.616*j),(x+.055*sx,y+.04,.905+.616*j)],
                   .006,'Rubber',7)
        parts.flush(prefix+'.VideoCable.'+str(j+1))


def _chair(parts):
    x,y=.14,-.984
    parts.rod((x,y,.123),(x,y,.326),.048,'Black',16)
    parts.rod((x,y,.313),(x,y,.453),.03,'Inox',16)
    for j in range(5):
        a=2*pi*j/5
        wx=x+.316*cos(a)
        wy=y+.316*sin(a)
        parts.pipe([(x,y,.184),((wx+x)*.5,(wy+y)*.5,.168),(wx,wy,.11),(wx,wy,.057)],
                   .02,'Frame',10)
        parts.rod((wx+.033*sin(a),wy-.033*cos(a),.047),
                  (wx-.033*sin(a),wy+.033*cos(a),.047),.047,'Rubber',14)
    parts.box((x,y,.418),(.296,.277,.08),'Black')
    for side in _SIGNS:
        s=x+side*.282
        parts.pipe([(s,y+.128,.665),(s,y+.14,.565),(s,y+.128,.453),
                    (s,y+.093,.428),(s,y-.174,.428),(s,y-.232,.459),
                    (s,y-.26,.555),(s,y-.274,.735),(s,y-.266,.763),
                    (s-side*.079,y-.254,.78)],.013,'Rim',10)
        parts.box((s,y+.012,.67),(.064,.321,.038),'Black')
    parts.flush('Workshop.ChairBase',.012)
    parts.box((x,y,.479),(.502,.482,.108),'Leather',(-.049,0,0))
    parts.box((x,y-.244,.751),(.492,.096,.538),'Leather',(.145,0,0))
    parts.flush('Workshop.Seat',.043)


def _accessories(parts):
    # Rolled plans, drawings and stacked storage cases.
    for j in range(3):
        parts.box((.234,.082,.928+j*.003),(.536,.512,.0025),'Paper',
                  (0,0,.069*j-.043))
    for j in range(2):
        x=.63+.082*j
        parts.rod((x,-.384,.961),(x+.052,.29,.961),.036,'Paper',20)
        parts.rod((x,-.385,.961),(x,-.383,.961),.022,'Frame',20)
    parts.box((-.559,.095,.972),(.552,.382,.09),'Frame')
    parts.box((-.559,.095,1.026),(.564,.384,.037),'Black')
    parts.box((-.559,.095,1.067),(.167,.053,.048),'Frame')
    for side in _SIGNS:
        parts.box((-.559+side*.183,-.10,1.005),(.04,.019,.067),'Inox')
    parts.box((1.488,-.514,.924),(.546,.202,.039),'Black')
    for row in range(4):
        for col in range(12):
            parts.box((1.272+.039*col,-.582+.041*row,.947),(.035,.032,.011),'Frame')
    parts.box((1.48,-.389,1.1),(.54,.028,.331),'Black',(radians(-18),0,0))
    parts.box((1.48,-.407,1.104),(.502,.015,.295),'Panel',(radians(-18),0,0))
    # Small electronic test station on the left rolling cabinet.
    parts.box((-1.44,-.282,1.016),(.468,.456,.231),'Frame')
    parts.box((-1.44,-.516,1.016),(.449,.021,.218),'Black')
    parts.box((-1.519,-.531,1.016),(.244,.012,.164),'Panel')
    for j in range(3):
        for k in range(2):
            x,z=-1.345+j*.047,.984+.072*k
            parts.rod((x,-.514,z),(x,-.552,z),.017,'Inox')
    for j in range(4):
        parts.box((-1.52,-.872,.913+j*.012),(.385,.293,.012),
                  'Box' if j%2 else 'Paper',(0,0,.05*j))
    parts.rod((-.836,-.284,.925),(-.836,-.284,1.05),.051,'Black',20)
    for j in range(6):
        x=-.866+.012*j
        parts.rod((x,-.288,.991),(x+.019*(j-3),-.307+.01*j,1.132+.012*(j%4)),.005,
                  'Box' if j%2 else 'Inox',7)
    parts.flush('Workshop.DrawingsAndTools',.003)
    # Articulated drafting lamp.
    cx,cy=-1.834,-.745
    parts.rod((cx,cy,.901),(cx,cy,.928),.088,'Frame',20)
    controls=[(cx,cy,.928),(cx-.092,cy,1.28),(cx+.281,cy,1.436)]
    for i,p in enumerate(controls):
        px,py,pz=p
        parts.rod((px,py-.029,pz),(px,py+.029,pz),.03,'Inox')
        if i:
            for d in _SIGNS:
                off=Vector((0,.014*d,0))
                parts.rod(Vector(controls[i-1])+off,Vector(p)+off,.009,'Frame')
    px,py,pz=controls[-1]
    parts.rod(controls[-1],(px,py,pz-.055),.018,'Frame')
    parts.strip([[(px+rad*cos(t*pi/12),py+rad*sin(t*pi/12),pz+zz) for t in range(24)]
                 for zz,rad in ((-.169,.115),(-.155,.117),(-.075,.061),(-.035,.044))],
                'Frame',wrap=True)
    parts.rod((px,py,pz-.153),(px,py,pz-.146),.081,'Light',24)
    parts.flush('Workshop.Lamp')
    for side in _SIGNS:
        p=side
        parts.pipe([(p*1.788,.385,.928),(p*1.81,.39,.519),(p*1.84,.495,.222),
                    (p*1.79,.606,.051),(p*1.701,.669,.009),
                    (p*1.494,.686,.009),(p*1.195,.61,.009),(p*1.091,.517,.009),
                    (p*1.063,.246,.009),(p*1.153,.035,.009),(p*1.214,-.18,.009)],
                   .008,'Black',8)
    parts.flush('Workshop.CableRuns')


def build_bench():
    root = _root('Workshop','Bench')
    root['purpose'] = 'Workstation blockout. 01:00:05. User sits at -Y looking +Y.'
    parts=_Parts(root)
    _desk(parts)
    for sx in _SIGNS:
        _monitor(parts,sx)
    _chair(parts)
    _accessories(parts)
    return root
