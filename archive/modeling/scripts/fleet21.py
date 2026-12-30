"""Materials, running gear and standalone look-development for the four garage cars.
All dimensions in metres. +Y is the nose, origin halfway between axle centres.
"""
import sys, importlib
from pathlib import Path
from math import sin, cos, pi, radians
import bpy
from mathutils import Vector
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import _Parts

# Original layout object, display name, colour, axle spacing / 2,
# (tyre radius, section, lateral envelope, rim diameter in inches) at front and rear.
CARS = {
    'audi': ('Fastback', 'Audi R8', (.63, .676, .716), 1.325,
             (.334, .235, .932, 19), (.344, .295, .944, 19)),
    'cobra': ('Roadster', 'Shelby Cobra', (.009, .051, .345), 1.143,
              (.334, .237, .833, 15), (.348, .288, .876, 15)),
    'saleen': ('Wedge', 'Saleen S7', (.95, .139, .009), 1.350,
               (.338, .275, .984, 19), (.354, .335, .988, 20)),
    'tesla': ('GT', 'Tesla Roadster', (.147, .169, .176), 1.176,
              (.308, .185, .820, 16), (.321, .225, .855, 17)),
}

def finish(name, rgb, rough=.33, metal=0, coat=0, transmission=0):
    m = bpy.data.materials.new('Motor pool | ' + name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1.)
    m.metallic, m.roughness = metal, rough
    bs = m.node_tree.nodes.get('Principled BSDF')
    for k, v in [('Base Color', m.diffuse_color), ('Roughness', rough),
                 ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .085),
                 ('Transmission Weight', transmission)]:
        bs.inputs[k].default_value = v
    return m

def palette():
    return dict(
        ivory=finish('Wimbledon white', (.92,.91,.857), .20, .16, .75),
        chrome=finish('Polished nickel', (.82,.847,.865), .117, .96),
        alloy=finish('Spin finish', (.57,.596,.61), .227, .80, .22),
        darkmetal=finish('Graphite', (.075,.087,.095), .29, .73),
        black=finish('Satin black', (.012,.014,.015), .295, .18),
        recess=finish('Intake shadow', (.0025,.003,.003), .64),
        rubber=finish('Tyre', (.014,.0145,.015), .485),
        leather=finish('Nappa', (.032,.026,.023), .425),
        glass=finish('Solar bronze', (.012,.016,.021), .072, .09, .16, .38),
        lens=finish('Optical clear', (.91,.95,.976), .068, 0, .23, .97),
        red=finish('Ruby', (.42,.005,.005), .17, .34, .82),
        amber=finish('Reflector', (.96,.212,.011), .156, .31, .74),
        white=finish('Silvered bulb', (.89,.927,.96), .188, .45, .32),
        rotor=finish('Sintered disc', (.265,.245,.215), .416, .72),
        casting=finish('Magnesium', (.083,.078,.068), .318, .61),
        ink=finish('Sidewall ink', (.756,.726,.665), .56)
    )

class Parts(_Parts):
    def emit(self, label, bevel=0):
        data = bpy.data.meshes.new(label)
        data.from_pydata(self.vertices, [], self.faces)
        for mat in self.palette:
            data.materials.append(mat)
        for f,(index,smooth) in zip(data.polygons,self.info):
            f.material_index, f.use_smooth = index, smooth
        data.update()
        o = bpy.data.objects.new(label,data)
        self.root.users_collection[0].objects.link(o)
        o.parent = self.root
        if bevel:
            mod = o.modifiers.new('Radiused edges','BEVEL')
            mod.width, mod.segments, mod.harden_normals = bevel, 3, True
        self.__init__(self.root)
        return o

def lettering(p, m, rad):
    """Bend actual mesh lettering around the bulge. No external font in the file."""
    for word,sign in [('GOODYEAR',1), ('EAGLE',-1)]:
        font = bpy.data.curves.new('sidewall','FONT')
        font.body, font.align_x, font.align_y = word, 'CENTER', 'CENTER'
        font.size, font.space_character, font.resolution_u = .047, 1.31, 4
        font.shear, font.offset = .14, .0006
        tmp = bpy.data.objects.new('type mould',font)
        p.root.users_collection[0].objects.link(tmp)
        bpy.context.view_layer.update()
        obj = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = obj.to_mesh()
        start = len(p.vertices)
        for v in mesh.vertices:
            x, y, _ = v.co
            t = sign*(pi*.5 - x*1.28/rad)
            p.vertices.append((.001, (rad+sign*y)*cos(t), (rad+sign*y)*sin(t)))
        for f in mesh.polygons:
            p.face(tuple(i+start for i in f.vertices),m['ink'])
        obj.to_mesh_clear()
        bpy.data.objects.remove(tmp,do_unlink=True)
        bpy.data.curves.remove(font)

def wheel(root, m, key, front):
    """One linked left/right pair per axle. Local x=0 at maximum sidewall bulge."""
    _, name, _, axle, *specs = CARS[key]
    r, w, x, inch = specs[0 if front else 1]
    lip = inch*.0127+.011
    cobra, s7 = key=='cobra', key=='saleen'
    p = Parts(root)
    def ring(profile, mat, n=80):
        p.strip([[(d,u*cos(t*2*pi/n),u*sin(t*2*pi/n)) for t in range(n)]
                 for d,u in profile],m[mat],wrap=True,flip=True)
    def disc(d, rr, thick, mat, n=48):
        p.rod((d-thick,0,0),(d,0,0),rr,m[mat],n)
    # Sidewall curvature, two moulded bead lines and recessed tread channels.
    profile=[(-.019,lip-.006),(-.013,lip+.002),(-.008,lip+.006),(-.004,lip+.012),
             (-.001,lip+.02),(0,(lip+r)*.5),(-.001,r-.031),(-.006,r-.021),
             (-.012,r-.012),(-.021,r-.005),(-.03,r-.001)]
    tread=[(-t*w+u,r-h) for t in ((.5,) if cobra else (.29,.5,.71))
           for u,h in ((.006,0),(.004,.001),(.003,.006),(-.003,.006),(-.004,.001),(-.006,0))]
    ring(profile+tread+[(-w-d,a) for d,a in reversed(profile)],'rubber',96)
    for rad, offset in ((lip+.013,-.003),(r-.032,-.0004)):
        ring([(offset-.001,rad-.001),(offset+.0008,rad),(offset-.001,rad+.001)],'rubber')
    if cobra:
        lettering(p, m, (lip+r)*.5+.003)
    # Turned bead seat and recessed inner barrel.
    rim = 'chrome' if s7 or cobra else 'alloy'
    depth = -.071 if cobra else -.028
    ring([(-w+.017,lip-.007),(-w+.022,lip-.018),(depth-.002,lip-.018),
          (depth,lip-.018),(-.014,lip-.009),(-.010,lip-.006),(-.009,lip-.002),
          (-.01,lip),(-.014,lip+.0015),(-.019,lip-.001)], rim)
    disc(-w+.02,lip-.013,.01,'recess')
    dr = lip*.73
    brake = depth-.047
    disc(brake, dr, .024,'rotor',72)
    disc(brake+.005,dr*.55,.015,'darkmetal')
    if not cobra:
        for i in range(28):
            for j in range(3):
                rr, t = dr*(.69+j*.119), i*pi/14+j*.05
                u, v = rr*cos(t), rr*sin(t)
                p.rod((brake-.0001,u,v),(brake+.0005,u,v),.0035,m['black'],7)
    angle = (1 if front else -1)*.29
    p.box((brake,-dr*.88*cos(angle),-dr*.88*sin(angle)),(.044,.053,.117),
          m['red' if s7 else 'darkmetal'],(angle,0,0))
    disc(depth-.008,.067,.063,'darkmetal')
    disc(depth+.003,.058,.017,rim)
    if cobra:
        disc(-.014,.039,.064,'chrome')
        for i in range(3):
            t=2*pi*i/3+.24
            p.rod((-.018,.023*cos(t),.023*sin(t)),(-.003,.091*cos(t+.35),.091*sin(t+.35)),
                  .0105,m['chrome'],12)
    elif s7:
        disc(depth+.008,.046,.009,'darkmetal')
        disc(depth+.014,.033,.01,'chrome',6)
        disc(depth+.015,.021,.005,'casting')
    else:
        disc(depth+.006,.032,.007,'black')
        disc(depth+.008,.024,.003,'alloy')
        for i in range(5):
            u,v=.045*cos(i*2*pi/5),.045*sin(i*2*pi/5)
            p.rod((depth,u,v),(depth+.004,u,v),.009,m['recess'])
            p.rod((depth,u,v),(depth+.006,u,v),.006,m['darkmetal'],6)
    # Slightly dished webs. Sections specify radial station, width, sweep and dish.
    groups={'audi':5,'tesla':8,'saleen':7,'cobra':8}[key]
    for i in range(groups):
        for branch in ([-1,1] if key=='audi' else [1]):
            sections={
                'audi':[(.18,.025,.08,0),(.36,.022,.149,.009),(.85,.016,.194,.011),(.965,.022,.20,0)],
                'saleen':[(.18,.047,0,0),(.38,.043,0,.006),(.83,.041,.022,.008),(.97,.061,.024,0)],
                'tesla':[(.19,.045,-.015,0),(.48,.033,.079,.011),(.84,.026,.102,.009),(.97,.04,.102,0)],
                'cobra':[(.19,.036,0,-.006),(.5,.043,0,.009),(.86,.035,0,.003),(.98,.044,0,0)]
            }[key]
            rows=[]
            for scale,span,sweep,bow in sections:
                t = i*2*pi/groups + branch*sweep + .165
                def at(d, u):
                    return (depth+bow+d, scale*lip*cos(t)-u*span*sin(t), scale*lip*sin(t)+u*span*cos(t))
                rows.append([at(d,u) for d,u in [(-.024,-.49),(-.024,.49),(-.004,.5),
                                (0,.38),(.001,0),(0,-.38),(-.004,-.5)]])
            p.strip(rows,m['casting' if cobra else rim],wrap=True,cap=True,smooth=False)
    label = name + ' | ' + ('Front' if front else 'Rear')
    obj = p.emit(label+' R')
    obj.location = (x,axle if front else -axle,r)
    other = obj.copy()
    root.users_collection[0].objects.link(other)
    other.name = label+' L'
    other.location.x = -x
    other.rotation_euler.z = pi

def assemble(key, root, materials, body=True):
    _,name,rgb,*_ = CARS[key]
    paint=finish(name,rgb,.208,.65 if key=='audi' else .55,.86) if key in ('audi','cobra') else finish(name,rgb,.154,.34,.4)
    m=dict(materials,paint=paint)
    root['Model'] = name
    for front in (True,False):
        wheel(root,m,key,front)
    if body:
        importlib.import_module(key+'21').build(root,m)
    bpy.context.view_layer.update()
