"""Malibu living-room studies in metres, using only Blender primitives and meshes.

F004 and 01:35:45 guide the furniture spacing, 01:04:37–38 the intact piano.
Dimensions are visual estimates. The salon faces +Y with the sea at -Y.
The piano keyboard faces -Y. Both builders return untransformed root Empties.
"""
from math import sin, cos, tau, radians
import bpy
import bmesh
from mathutils import Vector, Euler


class _Kit:
    """Create directly in a dedicated collection, without operator/context changes."""
    def __init__(self, prefix):
        self.prefix = prefix + '.'
        self.col = bpy.data.collections.new(self.prefix + 'Furnishings')
        bpy.context.scene.collection.children.link(self.col)
        self.root = self.obj('Origin', None, (0, 0, 0))
        self.root.empty_display_size = .22
        self.root["scale_basis"] = "Estimated from first-film reference frames, metres"

    def mat(self, name, color, metal=0., rough=.53):
        m = bpy.data.materials.new(self.prefix + name)
        m.use_nodes = True
        node = m.node_tree.nodes.get('Principled BSDF')
        m.diffuse_color = (*color, 1)
        m.metallic, m.roughness = metal, rough
        node.inputs['Base Color'].default_value = m.diffuse_color
        node.inputs['Metallic'].default_value = metal
        node.inputs['Roughness'].default_value = rough
        return m

    def obj(self, name, data, center, rot=(0., 0., 0.), parent=None):
        ob = bpy.data.objects.new(self.prefix + name, data)
        self.col.objects.link(ob)
        ob.parent = parent or getattr(self, 'root', None)
        ob.location = center
        ob.rotation_euler = rot
        if data is None:
            ob.empty_display_size = .08
        return ob

    def mesh(self, name, mat, verts, faces, loc=(0,0,0), rot=(0,0,0),
             bevel=0., smooth=False, parent=None):
        me = bpy.data.meshes.new(self.prefix + name)
        me.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(me)
        bm.free()
        me.update()
        if smooth:
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=radians(52))
        me.materials.append(mat)
        ob = self.obj(name, me, loc, rot, parent)
        if bevel:
            mod = ob.modifiers.new('Edge radius', 'BEVEL')
            mod.width = bevel
            mod.segments = 4
            mod.harden_normals = True
            mod.angle_limit = radians(25)
        return ob

    def skin(self, name, mat, loops, closed=False, **kwargs):
        n = len(loops[0])
        verts = [v for row in loops for v in row]
        count = len(loops)
        faces = []
        for i in range(count if closed else count-1):
            a, b = n*i, n*((i+1)%count)
            for j in range(n):
                k = (j+1) % n
                faces.append((a+j, a+k, b+k, b+j))
        if not closed:
            faces += [tuple(reversed(range(n))), tuple(range(n*(count-1), n*count))]
        return self.mesh(name, mat, verts, faces, **kwargs)

    def boxes(self, name, mat, parts, bevel=.005, **kwargs):
        verts, faces = [], []
        for (x,y,z),(w,d,h) in parts:
            i = len(verts)
            verts.extend((x+a*w*.5,y+b*d*.5,z+c*h*.5)
                         for c in [-1,1] for a,b in [(-1,-1), (1,-1),(1,1),(-1,1)])
            faces.extend(tuple(i+j for j in f) for f in
                         [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        return self.mesh(name,mat,verts,faces,bevel=bevel,**kwargs)

    def box(self, name, mat, center, size, bevel=.005, **kwargs):
        return self.boxes(name,mat,[((0,0,0),size)],loc=center,bevel=bevel,**kwargs)

    def lathe(self, name, mat, loc, rings, steps=48, **kwargs):
        return self.skin(name,mat,[[(r*cos(tau*i/steps),r*sin(tau*i/steps),z)
                                   for i in range(steps)] for r,z in rings],
                         loc=loc,smooth=True,**kwargs)

    def rod(self, name, mat, start, end, radius, **kwargs):
        v = Vector(end) - Vector(start)
        return self.lathe(name,mat,start,[(radius,0),(radius,v.length)],16,
                          rot=v.to_track_quat('Z','Y').to_euler(), **kwargs)

    def curve(self, name, mat, points, radius, loop=False, **kwargs):
        data = bpy.data.curves.new(self.prefix + name, 'CURVE')
        data.dimensions = '3D'
        data.bevel_depth, data.bevel_resolution = radius, 3
        data.use_fill_caps = True
        sp = data.splines.new('POLY')
        sp.points.add(len(points)-1)
        for p,co in zip(sp.points,points):
            p.co = (*co,1.)
        sp.use_cyclic_u = loop
        data.materials.append(mat)
        return self.obj(name, data, (0.,0.,0.), **kwargs)


def _sofa(k, fabric, base, steel, linen, dark):
    # Radial profiles follow the exterior window arc while keeping the seating
    # independent of the glazing. Four separate upholstered sections.
    def pos(a,r,z):
        a *= .89
        return ((r+.86)*sin(a), 5.88-(r+.86)*cos(a), z)

    half = .555
    for i in range(4):
        a0 = half*(i/2-1) + .00055
        a1 = a0+half/2 - .0011
        angles = [a0+(a1-a0)*j/24 for j in range(25)]
        profiles = [('Base',base,[(6.55,.148),(7.48,.148),(7.48,.30),(6.55,.30)],.018),
                    ('Seat',fabric,[(6.51,.294),(7.27,.294),(7.27,.424),
                                    (7.05,.444),(6.75,.448),(6.51,.441)],.035),
                    ('Back',fabric,[(7.19,.291),(7.49,.291),(7.49,.899),
                                    (7.39,.915),(7.29,.900),(7.22,.67)],.035)]
        for name,mat,profile,rad in profiles:
            k.skin('Sofa.'+name,mat,[[pos(a,r,z) for r,z in profile] for a in angles],
                   bevel=rad,smooth=True)
        k.curve('Sofa.Welt',fabric,[pos(a,6.508,.384) for a in angles],.003)
        for a in [a0+.015,a1-.015]:
            for r in [6.62,7.38]:
                k.rod('Sofa.Leg',steel,pos(a,r,0),pos(a,r,.148),.018)

    # Soft envelope shape with a pinched seam and irregular, raised corners.
    for i,(a,w,h,tilt,roll,mat) in enumerate([
            (-.43,.54,.46,.55,-.25,linen),(-.367,.51,.39,.58,.18,fabric),
            (-.304,.47,.42,.53,-.09,dark),(.364,.53,.48,.63,.16,dark),
            (.428,.55,.49,.54,-.25,linen),(.489,.49,.375,.66,.21,base)]):
        mesh, faces, n = [], [], 20
        for side in [-1,1]:
            for j in range(n+1):
                u=j*2./n-1.
                for q in range(n+1):
                    v=q*2./n-1.
                    puff = ((1-u*u)*(1-v*v))**.54
                    crease = sin(21*u+i+v*2.)*v**8 + sin(15*v+u)*u**8
                    mesh.append((w*.5*u*(.94+.11*v*v),
                                 side*(.008+.12*puff)+.007*crease,
                                 h*.5*v*(.94+.10*u*u)+.002*crease))
        m = n+1
        for layer in [0,m*m]:
            for j in range(n):
                for q in range(n):
                    a0 = layer+j*m+q
                    faces.append((a0,a0+1,a0+m+1,a0+m))
        edge = ([i*m for i in range(n)]+[n*m+i for i in range(n)]+
                [m*m-1-i*m for i in range(n)]+[n-i for i in range(n)])
        for b,c in zip(edge,edge[1:]+edge[:1]):
            faces.append((b,c,c+m*m,b+m*m))
        throw=k.mesh('Sofa.Throw',mat,mesh,faces,loc=pos(a,6.986,.44+h*.44),
                     rot=(tilt,roll,a*.89),smooth=True)
        throw.modifiers.new('Rounded seams','SUBSURF').render_levels=1

    # The draped textile in both day and night shots. Closely spaced edge
    # folds follow the back, seat and front independently.
    path = [(7.54,.56),(7.54,.815),(7.52,.9),(7.46,.94),(7.41,.955),
            (7.32,.955),(7.26,.925),(7.203,.80),(7.16,.63),(7.135,.50),
            (7.07,.49),(6.82,.491),(6.58,.49),(6.486,.47),(6.449,.388),
            (6.44,.29),(6.42,.185),(6.41,.11)]
    verts, faces = [], []
    for i,(r,z) in enumerate(path):
        for j in range(65):
            u = j/64.
            fold = .016*cos(42*u+i*.13)+.009*sin(82*u+i*.25)+.008*cos(19*u-i*.4)
            drop = (i/17)**8
            verts.append(pos(-.268+.155*u+.009*sin(i*.25+u*4),
                             r+fold, z+fold*.75+drop*(.049*sin(11*u)+.02*cos(27*u))))
            b=i*65+j
            if i*j:
                faces.append((b-66,b-65,b,b-1))
    textile = k.mesh('Sofa.Blanket',dark,verts,faces,smooth=True)
    sub = textile.modifiers.new('Soften folds','SUBSURF')
    sub.levels = sub.render_levels = 1
    solid = textile.modifiers.new('Hem','SOLIDIFY')
    solid.thickness = .011


def _lamp(k,metal,inside,stone):
    x,y=4.175,-.82
    k.box('Arc.Base',stone,(x,y,.273),(.23,.255,.546),.007)
    k.rod('Arc.Mount',metal,(x,y+.123,.398),(x,y+.13,.398),.024)
    k.rod('Arc.Foot',metal,(x,y,.54),(x,y,1.17),.016)
    path = [(x-1.288*(1-cos(t)),y+.26*(1-cos(t)),1.17+1.195*sin(t))
            for t in [2.39*i/64 for i in range(65)]]
    k.curve('Arc.Bow',metal,path,.010)
    tilt = .285
    origin = Vector(path[-1])-Euler((0,tilt,0)).to_matrix() @ Vector((0,0,.168))
    dome = [(.172*cos(t),.172*sin(t)) for t in [-.18+1.73*i/24 for i in range(25)]]
    k.lathe('Arc.Shade',metal,origin,dome,rot=(0,tilt,0))
    k.lathe('Arc.Lens',inside,origin,[(.15,-.04),(.162,-.037),(.17,-.03)],
            rot=(0,tilt,0))


def _rug(k,mat):
    # Two small hide-like silhouettes flank the table, leaving its centre bare.
    specs = [(2.67,.59,1.08,1.48),(-2.96,.625,1.17,1.418)]
    for x,y,w,d in specs:
        path=[]
        for i in range(128):
            t=tau*i/128
            r=.87+.098*cos(4*t+.4)+.079*sin(6*t)-.052*cos(3*t)+.022*sin(29*t)
            path.append((x+w*r*cos(t),y+d*r*sin(t)))
        k.skin('Rug.Hide',mat,[[(a,b,z) for a,b in path] for z in [.001,.008]])


def _table(k,wood,bark,steel,stone,dark):
    # Live edge timber sections surrounding an irregular through-opening.
    def perimeter(t,h,inner=False):
        waves = .12*sin(6*t)+.063*sin(11*t+.9)+.04*sin(18*t)+.022*sin(31*t+.6)
        if inner:
            r=.35+waves*.65+.02*sin(23*t+h)
            return (1.49*r*cos(t)-.035,.89*r*sin(t)+.075,h)
        r=.948+waves+.014*sin(29*t+h*6)
        return (1.49*r*cos(t),.83*r*sin(t),h)
    angles = [-.25,1.28,2.53,4.015,tau-.25]
    top = .364
    for j in range(4):
        a,b=angles[j:j+2]
        rows=[]
        for i in range(64):
            t = a+.003+(b-a-.006)*i/63
            rows.append([perimeter(t,.196),perimeter(t,top),
                         perimeter(t,top,True),perimeter(t,.196,True)])
        ob=k.skin('Coffee.Slab',wood,rows,bevel=.004)
        ob.data.materials.append(bark)
        for p in ob.data.polygons:
            if abs(p.normal.z)<.2:
                p.material_index=1
    for i in range(6):
        a=tau*i/6+.19
        x=1.04*cos(a)
        y=.517*sin(a)
        k.rod('Coffee.Foot',steel,(x,y,0),(x,y,.197),.017)
    for x,y,z in [(2.023,-.455,.008),(1.307,1.182,0)]:
        k.lathe('Pouffe',wood,(x,y,z),[(.161,0),(.21,.007),(.25,.03),(.28,.081),
                (.294,.15),(.294,.25),(.278,.312),(.25,.352),(.22,.366),(.137,.376)])
    for i in range(2):
        rot=(0,0,radians(-16+7*i))
        k.boxes('Book.Jacket',dark,[((0,0,.021*s),(.373,.256,.005)) for s in (-1,1)],
                loc=(.856,.084,top+.0235+.047*i),bevel=.001,rot=rot)
        k.box('Book.Pages',stone,(.856,.084,top+.0235+.047*i),(.364,.25,.037),.002,rot=rot)
    k.lathe('Coffee.Bowl',dark,(-.05,.49,top),[(.066,0),(.085,.012),(.181,.072),
            (.178,.079),(.165,.074),(.088,.03),(.057,.029)])
    k.lathe('Coffee.Planter',bark,(-.722,.42,top),
            [(.112,0),(.151,.019),(.16,.056),(.151,.068)])
    k.lathe('Coffee.Topiary',dark,(-.722,.42,top+.062),
            [(.166*cos(t),.166*sin(t)) for t in [1.55*i/16 for i in range(17)]])


def _chair(k,leather,wood,metal):
    # Local +Y looks toward the table. A matched inclined footrest is forward.
    seat=k.obj('Chair.Origin',None,(-3.025,.54,.008),(0,0,-1.06))
    for y,n,h in [(0,5,.245),(.978,4,.244)]:
        k.rod('Chair.Spindle',metal,(0,y,.069),(0,y,h),.033,parent=seat)
        for i in range(n):
            x0,y0=cos(tau*i/n),sin(tau*i/n)
            k.rod('Chair.Star',metal,(0,y,.086),(.32*x0,y+.32*y0,.016),.014,parent=seat)
            k.rod('Chair.Pad',metal,(.32*x0,y+.32*y0,0),(.32*x0,y+.32*y0,.024),.02,parent=seat)
    for y,z,w,d,r in [(0,.327,.69,.63,.105),(.977,.315,.624,.484,-.075),
                      (-.312,.55,.627,.305,-1.24),(-.425,.853,.626,.248,-1.24)]:
        normal = Vector((0,-sin(r),cos(r)))
        p=Vector((0,y,z))
        for suffix,material,size,off,rad in [('Shell',wood,(w+.012,d+.012,.036),-.079,.015),
                ('Cushion',leather,(w,d,.155),0,.07)]:
            k.box('Chair.'+suffix,material,p+normal*off,size,rad,rot=(r,0,0),parent=seat)
        for x in [-w*.235,w*.235]:
            k.lathe('Chair.Button',leather,p+Vector((x,0,0))+normal*.077,
                    [(.015,0),(.012,.005)],16,rot=(r,0,0),parent=seat)
    for s in [-1,1]:
        k.box('Chair.Arm',leather,(s*.375,.016,.521),(.117,.425,.082),.039,
              rot=(.06,0,0),parent=seat)
        k.rod('Chair.ArmSupport',metal,(s*.27,0,.28),(s*.385,-.1,.524),.024,parent=seat)
        k.rod('Chair.Spine',metal,(s*.19,-.282,.28),(s*.19,-.514,.849),.017,parent=seat)


def _end_table(k,metal,stone,dark):
    # F004, right of the lounge chair. Tripod side table and inclined task lamp.
    x,y,z=-3.756,.894,.008
    k.lathe('Side.Tray',dark,(x,y,z),[(.242,.394),(.263,.404),(.263,.42)])
    for i in range(3):
        t=.23+i*tau/3
        a,b=x+.21*cos(t),y+.21*sin(t)
        k.rod('Side.Leg',metal,(a,b,z),(a,b,z+.405),.009)
    k.lathe('Side.Bowl',dark,(x+.098,y-.01,z+.42),
            [(.044,0),(.061,.01),(.103,.081),(.098,.083),(.082,.066),(.047,.024)])
    k.lathe('Side.LightBase',metal,(x-.119,y,z+.42),[(.067,0),(.064,.013),(.027,.025)])
    joint=(x-.065,y,.88)
    k.rod('Side.Arm',metal,(x-.119,y,z+.442),joint,.009)
    k.rod('Side.Shade',metal,(x-.064,y,.905),(x+.134,y,.847),.021)
    k.rod('Side.Diffuser',stone,(x-.025,y,.888),(x+.11,y,.848),.016)


def build_lounge():
    k=_Kit('Lounge')
    fabric=k.mat('Seat',(.41,.358,.274),rough=.84)
    base=k.mat('SeatBase',(.24,.192,.137),rough=.73)
    steel=k.mat('Brushed',(.26,.251,.239),.8,.27)
    linen=k.mat('Linen',(.71,.672,.562),rough=.84)
    dark=k.mat('Umber',(.113,.087,.061),rough=.74)
    stone=k.mat('Stone',(.641,.61,.554))
    leather=k.mat('Hide',(.029,.025,.02),rough=.365)
    wood=k.mat('Wood',(.257,.158,.087),rough=.38)
    bark=k.mat('Edge',(.201,.107,.049),rough=.48)
    _sofa(k,fabric,base,steel,linen,dark)
    _lamp(k,steel,linen,stone)
    _rug(k,linen)
    pivot=k.obj('Coffee.Origin',None,(0,.414,0))
    parts_before=len(k.col.objects)
    _table(k,wood,bark,steel,stone,dark)
    for obj in list(k.col.objects)[parts_before:]:
        obj.parent=pivot
    _chair(k,leather,wood,steel)
    _end_table(k,steel,linen,leather)
    return k.root


def _piano_case(k,ebony,brass):
    # Closed lid, as in the shot just before the ceiling gives way.
    # The treble-side waist is independently shaped from the rounded tail.
    rim = [(-.759,-.932),(.759,-.932),(.759,-.50)]
    def arc(b,c,d,steps=24):
        a = rim[-1]
        for i in range(1,steps+1):
            t = i/steps
            r = 1.-t
            rim.append(tuple(r**3*a[j]+3*r*r*t*b[j]+3*r*t*t*c[j]+t**3*d[j]
                             for j in range(2)))
    arc((.759,.056),(.295,-.045),(.178,.484))
    arc((.088,.901),(.053,1.15),(-.33,1.15))
    arc((-.63,1.15),(-.759,.994),(-.759,.716))

    for name,scale,z1,z2,radius in [('Rim',1.,.665,.968,.006),
                                    ('LowerLip',1.003,.656,.673,.004),
                                    ('Lid',1.011,.974,1.002,.006)]:
        k.skin(name,ebony,[[(scale*x,scale*y,z) for x,y in rim] for z in [z1,z2]],
               smooth=True,bevel=radius)
    k.box('Bed',ebony,(0,-1.035,.682),(1.518,.243,.056),.007)
    k.box('KeySlip',ebony,(0,-1.15,.715),(1.502,.026,.04),.005)
    k.box('Fallboard',ebony,(0,-.958,.856),(1.323,.053,.203),.014,rot=(-.12,0,0))
    k.box('Lid.FrontFold',ebony,(0,-.826,1.017),(1.53,.223,.029),.005)
    k.box('Lid.FrontHinge',brass,(0,-.714,1.003),(1.496,.008,.008),.003)
    for y in [-.62,.062,.58]:
        k.box('Lid.Hinge',brass,(-.764,y,.966),(.014,.108,.02),.003)
    for side in [-1,1]:
        cheek = [(-1.154,.672),(-1.154,.785),(-1.145,.816),(-1.118,.835),
                 (-1.069,.837),(-1.036,.863),(-1.006,.926),(-.986,.963),
                 (-.97,.968),(-.93,.968),(-.93,.672)]
        k.skin('Cheek',ebony,[[(side*x,y,z) for y,z in cheek] for x in [.622,.759]],
               smooth=True,bevel=.006)


def _keyboard(k,ebony,ivory):
    # MIDI 21 to 108 inclusive. Aggregate the meshes by material.
    natural, sharp = [], []
    pitch = 1.242/52
    for note in range(21,109):
        if note%12 in (1,3,6,8,10):
            sharp.append((((len(natural)-26)*pitch,-1.011,.766),(.0126,.096,.022)))
        else:
            natural.append((((len(natural)-25.5)*pitch,-1.043,.735),(.02296,.192,.04)))
    k.boxes('Keybed.52_Naturals',ivory,natural,.0008)
    k.boxes('Keybed.36_Sharps',ebony,sharp,.0013)


def _legs(k,ebony,brass,leather):
    for x,y in [(-.677,-.86),(.677,-.86),(-.319,.934)]:
        # Square, tapered legs like the intact instrument in the low reverse.
        def square(s,z):
            return [(x+s*a,y+s*b,z) for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        k.skin('Leg',ebony,[square(w,z) for w,z in
               [(.042,.105),(.046,.20),(.067,.556),(.084,.592),(.084,.657)]],bevel=.005)
        k.box('Leg.Cuff',ebony,(x,y,.16),(.109,.11,.112),.008)
        k.box('Leg.Shoe',brass,(x,y,.101),(.101,.101,.028),.005)
        k.rod('Caster.Stem',brass,(x,y,.037),(x,y,.091),.014)
        for s in [-1,1]:
            k.rod('Caster.Wheel',brass,(x+.007*s,y,.038),(x+.035*s,y,.038),.038)
    k.box('Lyre.Base',ebony,(0,-.843,.11),(.272,.119,.073),.013)
    k.box('Lyre.Top',ebony,(0,-.839,.624),(.315,.137,.065),.009)
    for s in [-1,1]:
        k.box('Lyre.Column',ebony,(.104*s,-.841,.37),(.044,.064,.459),.007)
        k.rod('Lyre.Brace',ebony,(s*.077,-.829,.12),(s*.156,-.294,.673),.011)
    for x in [-.061,0.,.061]:
        k.rod('Lyre.Tie',brass,(x,-.838,.14),(x,-.838,.60),.005)
        k.box('Lyre.Pedal',brass,(x,-.939,.086),(.029,.148,.025),.007,rot=(.13,0,0))
    k.box('Bench.Rail',ebony,(0,-1.526,.372),(.628,.342,.084),.009)
    k.box('Bench.Cushion',leather,(0,-1.526,.454),(.653,.369,.089),.038)
    for x in [-.261,.261]:
        for y in [-1.655,-1.397]:
            k.lathe('Bench.Leg',ebony,(x,y,0),
                    [(.018,0),(.022,.009),(.022,.048),(.016,.072),
                     (.016,.093),(.022,.109),(.019,.129),(.03,.308),(.03,.35)],24)
    for x in [-.204,0,.204]:
        for y in [-1.61,-1.44]:
            k.lathe('Bench.Tuft',leather,(x,y,.498),[(.009,0),(.006,.003)],16)


def build_piano():
    k=_Kit('Piano')
    ebony=k.mat('Ebonized',(.016,.017,.018),rough=.135)
    brass=k.mat('Castors',(.47,.30,.135),.74,.25)
    ivory=k.mat('Keys',(.84,.819,.771),rough=.235)
    leather=k.mat('Leather',(.039,.035,.032),rough=.47)
    _piano_case(k,ebony,brass)
    _keyboard(k,ebony,ivory)
    _legs(k,ebony,brass,leather)
    return k.root
