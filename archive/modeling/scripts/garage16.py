"""Refine the basement shop in the 14 shell. Caller owns the file and camera.

The bench axis, window line and cast-in floor stay in place. The lighting rails,
furniture detail, colours and the exact opening for the driveway are inferred
from GARAGE, GARAGE_BEAMS, GARAGE_CARS and WORKSTATION.
"""
from math import cos, sin, pi, radians
from mathutils import Vector
import bpy
from workshop import _Parts, _FLEET

B = -4.68
PREFIX = 'Atelier | '


class Batch(_Parts):
    """Use workshop's sections and tubing, with independent finish slots."""
    def flush(self, name, bevel=0):
        name = PREFIX + name
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices, [], self.faces)
        for material in self.palette:
            data.materials.append(material)
        for face,(index,smooth) in zip(data.polygons,self.info):
            face.material_index = index
            face.use_smooth = smooth
        data.update()
        obj = bpy.data.objects.new(name,data)
        self.root.objects.link(obj)
        if bevel:
            mod = obj.modifiers.new('Machined edge','BEVEL')
            mod.segments,mod.width,mod.harden_normals = 2,bevel,True
        self.__init__(self.root)
        return obj


def material(name, rgb, rough=.38, metal=0, coat=0, light=0, grain=0):
    m = bpy.data.materials.new(PREFIX+name)
    m.use_nodes = True
    m.diffuse_color = (*rgb,1)
    m.metallic, m.roughness = metal, rough
    t = m.node_tree
    shader = t.nodes.get('Principled BSDF')
    for key,value in [('Base Color',m.diffuse_color),('Metallic',metal),('Roughness',rough),
                      ('Coat Weight',coat),('Coat Roughness',.13)]:
        shader.inputs[key].default_value = value
    if light:
        shader.inputs['Emission Color'].default_value = m.diffuse_color
        shader.inputs['Emission Strength'].default_value = light
    if name.startswith('Field '):
        shader.inputs['Specular IOR Level'].default_value = .063
    if grain:
        # World space lets adjacent concrete modules share the same aggregate scale.
        coords = t.nodes.new('ShaderNodeNewGeometry')
        coords.location = (-1050,0)
        noise = t.nodes.new('ShaderNodeTexNoise')
        noise.location = (-820,0)
        noise.inputs['Scale'].default_value = grain
        noise.inputs['Roughness'].default_value = .68
        noise.inputs['Detail'].default_value = 6.
        t.links.new(coords.outputs['Position'], noise.inputs['Vector'])
        hue = t.nodes.new('ShaderNodeValToRGB')
        hue.location = (-565,170)
        for e,w in zip(hue.color_ramp.elements,(.26,1.83)):
            e.color = (*[c*w for c in rgb],1)
        t.links.new(noise.outputs['Fac'],hue.inputs['Fac'])
        t.links.new(hue.outputs[0],shader.inputs['Base Color'])
        bump = t.nodes.new('ShaderNodeBump')
        bump.location = (-535,-135)
        bump.inputs['Distance'].default_value = .0026
        bump.inputs['Strength'].default_value = .34
        t.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        t.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
        vary = t.nodes.new('ShaderNodeMapRange')
        vary.location = (-285,-330)
        vary.inputs['To Min'].default_value = rough-.11
        vary.inputs['To Max'].default_value = rough+.11
        t.links.new(noise.outputs['Fac'],vary.inputs[0])
        t.links.new(vary.outputs[0],shader.inputs['Roughness'])
    return m


def finishes():
    return dict(
        floor=material('Buffed graphite screed',(.102,.096,.082),.303,.11,.07,grain=3.6),
        cement=material('Warm cast limestone',(.223,.153,.091),.515,grain=2.4),
        panels=material('Buff formwork',(.30,.232,.161),.63,grain=3.4),
        bolted=material('Flamed steel',(.061,.061,.057),.351,.67,grain=8.),
        ramp=material('Honed tunnel slate',(.173,.191,.213),.459,.149,grain=1.568),
        tile=material('Registration mat',(.013,.02,.024),.413),
        chalk=material('Brass registration',(.55,.387,.18),.34,.34),
        lacquer=material('Oxblood enamel',(.347,.028,.009),.242,.23,.47),
        warm=material('Recessed tungsten', (1.,.61,.27),.26,light=8.5),
        white=material('Frosted fluorescent',(.81,.939,1.),.29,light=6.1),
        day=material('Porcelain reflector',(1.,.866,.658),.31,light=9.2),
        Frame=material('Black oxide',(.058,.066,.069),.32,.55),
        Inox=material('Brushed nickel',(.46,.483,.471),.326,.72),
        Rim=material('Polished alloy',(.68,.694,.73),.147,.91),
        Black=material('Powder coat',(.016,.02,.023),.323,.38),
        Rubber=material('Carbon',(.008,.009,.009),.55),
        Leather=material('Oiled leather',(.034,.019,.011),.421,grain=94.),
        Trim=material('Recess',(.005,.006,.007),.38),
        Pearl=material('Pearlescent silver',(.598,.622,.612),.234,.678,.88),
        Ink=material('Atlantic blue',(.009,.037,.237),.236,.595,.87),
        Clay=material('Tangerine',(.794,.134,.018),.233,.557,.89),
        Smoke=material('Graphite olive',(.114,.142,.122),.212,.681,.91),
        Light=material('Race ivory',(.773,.764,.696),.216,.21,.75),
        Glass=material('Dipped smoke',(.009,.015,.020),.126,.26,.831),
        Panel=material('Cold blue',(.014,.066,.091),.22,.32),
        phosphor=material('Field blue',(.002,.014,.029),.357,.01,light=1.02),
        phosphor2=material('Field cyan',(.001,.037,.074),.357,.01,light=.83),
        line=material('Phosphor',(.034,.481,.661),.24,light=1.98),
        bright=material('Active trace',(.562,.912,1.),.19,light=2.75),
        amber=material('Status amber',(.99,.192,.02),.22,light=2.3),
        linen=material('Plan stock',(.72,.666,.515),.71),
        clay=material('Boxboard',(.276,.139,.078),.751),
        brass=material('Anodised copper',(.54,.214,.062),.284,.78),
        ground=material('Cable trunk',(.026,.032,.038),.502,.41),
    )


def lamp(col,label,location,target,power,w,h,tint,spot=0):
    name = PREFIX+label
    data = bpy.data.lights.new(name,'SPOT' if spot else 'AREA')
    data.energy = power
    data.color = tint
    if spot:
        data.spot_size = radians(spot)
        data.spot_blend = .84
        data.shadow_soft_size = w
    else:
        data.shape = 'RECTANGLE'
        data.size,data.size_y = w,h
    o = bpy.data.objects.new(name,data)
    col.objects.link(o)
    o.location = location
    o.rotation_euler = (Vector(target)-Vector(location)).to_track_quat('-Z','Y').to_euler()
    return o


def resurface(s,m):
    slab = s.objects['Garage slab']
    # Only the interior horizontal faces get the polished finish. Leave the
    # exposed lip, bearing and stair pocket intact for the exterior checks.
    floor = len(slab.data.materials)
    slab.data.materials.append(m['floor'])
    for f in slab.data.polygons:
        if f.normal.z>.999 and abs(f.center.z-B)<.0003:
            f.material_index=floor
    assert any(f.material_index==floor for f in slab.data.polygons)
    # Remove only the schematic light rectangles. The ceiling skin belongs
    # to the floor above and the replacement fittings are suspended below it.
    for o in list(bpy.data.collections['40 / Garage shell'].objects):
        tag = o.name.split('.')[0]
        if tag in {'T-bar','Panel aperture','Ceiling lamp','Perimeter lamp','Workshop strip'}:
            bpy.data.objects.remove(o,do_unlink=True)
        elif tag=='Garage retaining' or tag=='Store partition':
            o.material_slots[0].material=m['cement']
        elif tag in {'Tool cabinet','Service drawers'}:
            o.active_material=m['Black']
        elif tag in {'Cabinet reveal','Drawer line'}:
            o.active_material=m['Inox']
        elif tag=='Shelf':
            o.active_material=m['Frame']
        elif tag=='Service bin':
            o.active_material=m['clay' if 'Travertine' in o.active_material.name else 'ground']
        elif tag=='Mat':
            o.active_material=m['tile']
        elif tag=='Mat lines':
            o.active_material=m['chalk']
    for n in ('Ramp','Ramp wall','Ramp wall.001'):
        mesh=s.objects[n].data
        idx=len(mesh.materials)
        mesh.materials.append(m['ramp' if n!='Ramp' else 'floor'])
        for f in mesh.polygons:
            if f.center.y<19.4:f.material_index=idx
    for o in s.objects:
        if o.type=='LIGHT' and o.name.split('.')[0] in {'Wash','Service'}:
            # Replace the blockout fill locally without touching shared lamp IDs.
            o.hide_render=o.hide_viewport=True
        if o.name.startswith('Wall washer'):
            o.active_material=m['white']
    # The previous palette study left the tyres and workbench 12 / 18 mm
    # above the slab to allow for finish thickness. Seat both on the finish.
    s.objects['Vehicles.Root'].location.z=B+.0002
    s.objects['Workshop.Root'].location.z=B+.0002
    for o in bpy.data.collections['Vehicles.WindowLine'].objects:
        for slot in o.material_slots:
            tag = slot.material.name.rsplit('.',1)[-1]
            if tag in m:
                slot.material = m[tag]
    for o in bpy.data.collections['Workshop.Bench'].objects:
        for slot in o.material_slots:
            tag = slot.material.name.rsplit('.',1)[-1]
            if '.Display.' in o.name:
                tag = dict(Panel='phosphor',Glass='phosphor2',Inox='line',
                           Rim='bright',Light='amber').get(tag,tag)
            elif tag=='Panel':tag='phosphor2'
            elif tag=='Light':tag='warm'
            elif tag=='Paper':tag='linen'
            elif tag=='Box':tag='clay'
            if tag in m:slot.material=m[tag]


def overhead(col,m):
    p=Batch(col)
    # Longitudinal black steel channels with bottom flange and raised joint.
    for i,y in enumerate((3.88,6.46,9.1,11.74)):
        x=0 if i==0 else .55
        span=19.53 if i==0 else 22.4
        for depth,h,z,mat in ((.132,.19,-.985,'Frame'),(.204,.034,-1.083,'bolted'),(.21,.012,-1.099,'Black')):
            p.box((x,y,z),(span,depth,h),m[mat])
        for x in (-8.3,-4.1,.1,4.3,8.5):
            p.box((x,y,-1.10),(.143,.214,.016),m['Frame'])
            for u in (-.044,.044):p.rod((x+u,y,-1.106),(x+u,y,-1.116),.011,m['Inox'],8)
    p.flush('Spanning rails',.004)
    for y,xa,xb in ((2.58,-7.74,7.74),(5.17,-10.20,11.29),
                                   (7.78,-10.70,11.92),(10.42,-10.70,11.92),(13.,-10.7,11.9)):
        pitch=(xb-xa)/10
        for k in range(10):
            p.box((xa+(k+.5)*pitch,y,-.886),(pitch-.012,2.545,.096),m['panels'])
    p.flush('Soffit panels',.005)
    # Alternating side-lit cassettes and continuous task tubes over the service wall.
    for x in (-8.10,-4.18,-.26,3.66,7.58,10.23):
        for y in (5.34,7.86,10.39):
            p.box((x,y,-.949),(.864,.46,.053),m['Frame'])
            p.box((x,y,-.978),(.789,.399,.016),m['Inox'])
            for v in (-.103,0,.103):
                p.box((x,y+v,-.99),(.722,.085,.016),m['day'])
    for i in range(16):
        x=-9.15+i*1.269
        p.box((x,12.86,-1.019),(.537,1.756,.136),m['Inox'])
        for k in range(4):
            p.rod((x-.17+.113*k,12.08,-1.115),(x-.17+.113*k,13.64,-1.115),.026,m['white'])
        for y in (12.05,13.67):p.box((x,y,-1.1),(.546,.105,.113),m['Frame'])
    for y in (12.32,13.43):
        p.box((.446,y,-.966),(20.86,.086,.104),m['Black'])
    p.flush('Lamp cassettes',.004)
    for x in (-7.55,-3.3,.95,5.2,9.45):
        lamp(col,'Bay key',(x,7.87,-1.055),(x,6.8,B),74,2.6,.724,(1.,.871,.679))
        lamp(col,'Bench spill',(x,12.88,-1.21),(x,12.,B),76,2.7,1.59,(.735,.929,1.))
    for x in (-6.,-.2,5.6):
        lamp(col,'Clerestory bounce',(x,2.87,-2.36),(x,7.43,-4.04),115,3.98,.81,(.923,.973,1.))
    # Raked reveal follows the existing garage window path, never the exterior fascia.
    head=bpy.context.scene.objects['Window header'].data
    wall=bpy.context.scene.objects['Spandrel below'].data
    for source,ztop,zbot,inset in ((head,-.88,-1.916,.169),(wall,-3.096,B,.211)):
        assert len(source.vertices)==98
        def section(z1,z2,front,back):
            # Copy both edges of the splayed wall at the *same* station.
            # Rectangular approximations stepped through the curved sill.
            rows=[]
            for a,b in zip(source.vertices[:49],source.vertices[49:]):
                if abs(a.co.x)>9.62:continue
                def point(z,offset):
                    v=a.co.lerp(b.co,(z-a.co.z)/(b.co.z-a.co.z))
                    return (v.x,v.y+inset+offset,z)
                rows.append([point(z1,back),point(z1,front),point(z2,front),point(z2,back)])
            return rows
        p.strip(section(zbot,ztop,0,-.048),m['cement'],wrap=True,cap=True,smooth=False)
        seam=ztop-.027 if source==wall else zbot+.009
        p.strip(section(seam,seam+.021,.022,-.028),m['Frame'],wrap=True,cap=True,smooth=False)
    for sign in (-1,1):
        p.box((sign*9.38,3.889,-2.764),(.163,1.647,3.82),m['cement'])
        p.box((sign*9.30,3.082,-2.764),(.038,.049,3.82),m['Frame'])
    p.flush('Raked interior liner',.003)
    for j in range(10):
        x=-8.19+1.82*j
        y=1.072+.0169*x*x
        p.rod((x,y+.802,-.938),(x,y+.802,-.981),.118,m['Black'],20)
        p.rod((x,y+.802,-.98),(x,y+.802,-.989),.075,m['warm'],20)
        lamp(col,'Sill scallop',(x,y+.802,-1.012),(x,y-.095,-1.51),51,.066,0,(1.,.644,.351),84)
    p.flush('Wall graze downlights')


def portal(col,m):
    p=Batch(col)
    # Continuation of the internal lining around the six-metre ramp mouth.
    # Leave a 2.86 m clear opening along the entire driving axis.
    for y in (5.405,13.12):
        p.box((11.414,y,B+1.416),(.213,1.701,2.832),m['cement'])
        p.box((11.298,y,B+.115),(.05,1.722,.23),m['Frame'])
    p.box((11.414,9.25,-1.358),(.213,9.34,.99),m['cement'])
    p.box((11.64,9.25,-1.854),(.733,6.075,.084),m['Frame'])
    for j in range(7):
        p.box((11.301,5.29+j*1.32,-1.355),(.037,1.31,.982),m['panels'])
    for y in (6.265,12.235):
        p.box((11.642,y,B+1.404),(.751,.115,2.81),m['Frame'])
        p.box((11.262,y,B+1.404),(.036,.046,2.81),m['Inox'])
    # Corner returns close the interior ends of the inclined glazing at the ramp.
    for x,w in ((-10.096,1.66),(10.31,2.058)):
        p.box((x,4.68,-2.765),(w,.235,3.82),m['cement'])
        p.box((x,4.812,-4.55),(w,.048,.247),m['Frame'])
        for v in (-.36,.36):
            p.box((x+v*w,4.808,-2.705),(.012,.015,3.666),m['Frame'])
    p.flush('Motor court reveal',.008)
    # Low grazing pools on the circular ramp, as seen through the portal.
    for o in bpy.context.scene.objects:
        if not o.name.startswith('Wall washer'):continue
        verts=o.data.vertices
        origin=sum((o.matrix_world@v.co for v in verts), Vector())/len(verts)
        if origin.x<18:normal=Vector((0,-1,0))
        else:normal=(origin-Vector((18.4,19.25,origin.z))).normalized()
        if origin.y>19.25:normal=Vector((1,0,0))
        if origin.y>21.35:continue
        start=origin+Vector((0,0,.079))-normal*.23
        end=start+normal*.578+Vector((0,0,1.48))
        lamp(col,'Approach fan',start,end,266,.057,0,(.682,.87,1.),46)
    for x,y in ((11.25,5.73),(11.25,12.92)):
        lamp(col,'Portal pool',(x-.72,y,-1.01),(x,y,-2.11),45,.091,0,(1.,.642,.337),72)


def bench(s,col,m):
    p=Batch(col)
    # Instrument traces sit on the four actual pivots, so that a later
    # adjustment of the display angle also moves its optical overlay.
    monitors=[o for o in s.objects if o.name.startswith('Workshop.Screen') and '.Display.' in o.name]
    for j,monitor in enumerate(sorted(monitors,key=lambda ob:ob.name)):
        for sign in (-1,1):
            for i in range(17):
                x=sign*.246+(i%4)*.009
                p.box((x,-.038,.134-i*.0161),(.028+.033*(.5+.5*cos(i+.9*j)),.001,.0026),
                      m['bright' if i%5==0 else 'line'])
        for k in range(56):
            t=k*pi/28
            w=.016 if k%7==0 else .006
            p.box((.145*cos(t),-.038,.145*sin(t)+.012),(w,.002,.0029),m['line'],(0,-t,0))
        if j%2:
            for i in range(4):
                p.pipe([(.185-.37*k/60,-.039,.017+.048*sin(.26*k+.43*j+i*.8)*cos(.039*k*j+.3))
                        for k in range(61)],.0014,m['bright' if i==0 else 'line'],5)
        else:
            for i in range(12):
                t=.167*j+pi*i/6
                pts=[(.059*cos(t),-.038,.012+.059*sin(t)),
                     (.093*cos(t+.26),-.038,.012+.093*sin(t+.26)),
                     (.123*cos(t+.29),-.038,.012+.123*sin(t+.29))]
                p.pipe(pts,.004,m['bright' if i%3==0 else 'line'],6)
        p.box((-.217,-.039,.188),(.231,.001,.006),m['line'])
        for i in range(4):
            p.box((.298-i*.027,-.039,.188),(.018,.002,.009),m['amber' if i==j else 'bright'])
        p.box((0,.086,0),(.221,.045,.143),m['Black'])
        for i in range(8):
            p.box((0,.11,.051-i*.014),(.171,.005,.005),m['Frame'])
        p.flush('Blue phosphor scope %d'%(j+1)).parent=monitor
    # Oscilloscope, laptop display and two paper engineering plans.
    for i in range(7):
        p.box((-1.519+i*.031-.093,-.538,1.016),(.001,.001,.16),m['Panel'])
    for i in range(5):
        p.box((-1.519,-.538,.954+.031*i),(.24,.001,.001),m['Panel'])
    for j in range(2):
        p.pipe([(-1.631+.0045*i,-.54,1.015+.033*sin(i*.69+j*2)+.013*cos(i*.156))
                for i in range(51)],.00165,m['amber' if j else 'line'],6)
    for i in range(17):
        z=.984+.0141*i
        y=-.422+(z-1.104)*.325
        length=.073+.115*(.5+.5*cos(i*2))
        p.box((1.257+.5*length,y,z),(length,.002,.0032),
              m['amber' if i%4==1 else 'line'],(-.314,0,0))
    for j in range(35):
        h=.028+.115*(.39+.24*sin(.23*j)+.11*cos(.73*j)+.20*cos(.107*j))
        p.box((1.493+.00576*j,-.471+h*.161,.993+.5*h),(.0033,.002,h),
              m['bright' if j%7==2 else 'line'],(-.314,0,0))
    for i in range(6):
        p.box((.215,.104+.023*i,.9357),(.323,.001,.0006),m['Frame'],(0,0,.095))
    for r in (.023,.032,.089,.102):
        p.pipe([(.18+r*cos(k*pi/24),-.020+r*sin(k*pi/24),.9357)
                for k in range(49)],.00061,m['Frame'],5)
    p.rod((.363,-.182,.942),(.481,.118,.942),.006,m['brass'])
    p.rod((.481,.118,.942),(.499,.165,.942),.006,m['Frame'])
    p.rod((.363,-.182,.942),(.358,-.199,.942),.003,m['Black'])
    p.flush('Traces and plans').parent=s.objects['Workshop.Root']
    lamp(col,'Bench task',(-6.935,10.735,-3.414),(-6.891,10.69,-3.763),6.3,.121,.122,(1.,.67,.371))
    lamp(col,'Scope glow',(-6.18,10.86,-3.242),(-7.29,10.77,-3.63),4.8,.42,.53,(.084,.584,1.))
    lamp(col,'Scope glow',(-6.18,7.65,-3.242),(-7.29,7.88,-3.63),4.8,.42,.53,(.084,.584,1.))


def cabinets(col,m):
    p=Batch(col)
    # Stacked sheet stock, instruments and bins on the existing west wall.
    for j in range(4):
        y=6.5+j*1.65
        p.box((-10.61,y,B+1.804),(.067,1.613,1.416),m['bolted'])
        p.box((-10.006,y,B+2.458),(.037,1.459,.025),m['white'])
        p.box((-10.006,y,B+1.766),(.037,1.459,.025),m['white'])
        for k in range(4):
            v=y+.32*(k-1.5)
            p.box((-10.138,v,B+1.326),(.011,.136,.036),m['linen'])
            p.box((-10.13,v,B+1.361),(.011,.171,.033),m['Black'])
            p.box((-9.938,y,B+.233+.235*k),(.042,1.524,.182),m['lacquer' if j==2 else 'bolted'])
            p.box((-9.90,y,B+.301+.235*k),(.046,1.29,.035),m['Inox'])
        if j%2==0:
            for k in range(11):
                v=y+.112*(k-5)
                h=.29+.058*(.5+.5*cos(k*2.2))
                p.box((-10.33,v,B+1.86+h*.5),(.32,.098,h),
                      m[['lacquer','clay','Black','Smoke','ground'][k%5]],(0,0,0))
                p.box((-10.16,v,B+2.037),(.021,.051,.109),m['linen'])
                p.rod((-10.17,v,B+1.932),(-10.155,v,B+1.932),.013,m['Rim'])
        else:
            for sign in (-1,1):
                v=y+.335*sign
                p.box((-10.29,v,B+2.012),(.524,.632,.291),m['Frame'])
                p.box((-10.021,v,B+2.012),(.027,.587,.257),m['Black'])
                p.box((-10.006,v+.103,B+2.012),(.009,.318,.195),m['phosphor'])
                for k in range(4):
                    p.box((-9.999,v+.085,B+1.966+.024*k),(.007,.162+.079*cos(k+j),.006),m['line'])
                for k in range(3):
                    p.rod((-10.013,v-.116-k*.055,B+2.044),(-9.969,v-.116-k*.055,B+2.044),.019,m['Inox'])
        for i in range(2+j%3):
            h=.121
            p.box((-10.343,y-.329+.031*i,B+2.548+.121*i+h*.5),(.364,.641,h),m['Black'])
            for v in (y-.513,y-.16):p.box((-10.15,v+.031*i,B+2.592+.122*i),(.019,.065,.055),m['Inox'])
        for k in range(3):
            v=y+.112+.178*k
            h=.164+.161*(.5+.5*sin(k+j*2))
            p.rod((-10.287,v,B+2.551),(-10.287,v,B+2.551+h),.059,m['Inox' if j%2 else 'brass'],20)
            p.rod((-10.287,v,B+2.551+h),(-10.287,v,B+2.59+h),.034,m['Black'],18)
        lamp(col,'Shelf wash',(-10.062,y,B+2.425),(-10.309,y,B+1.846),9,.073,1.262,(1.,.762,.423))
    p.flush('West drawer bank',.0035)

    # Mobile equipment chest sits outside the driving envelope.
    x,y=8.766,12.95
    p.box((x,y,B+.611),(.766,1.347,.895),m['lacquer'])
    for dx in (-.265,.265):
        for dy in (-.54,.54):
            for r,key in ((.082,'Rubber'),(.038,'Rim')):
                p.rod((x+dx-.043,y+dy,B+.082),(x+dx+.043,y+dy,B+.082),r,m[key],16)
            p.box((x+dx,y+dy,B+.157),(.107,.112,.086),m['Frame'])
    for j in range(6):
        z=B+.248+j*.143
        p.box((x-.395,y,z),(.046,1.251,.131),m['lacquer'])
        p.box((x-.422,y,z+.045),(.027,1.186,.022),m['Inox'])
    p.box((x,y,B+1.098),(.85,1.39,.08),m['Black'])
    p.box((x,y,B+1.136),(.821,1.359,.022),m['Inox'])
    p.pipe([(x-.3,y-.66,B+.968),(x-.3,y-.76,B+.968),(x+.3,y-.76,B+.968),(x+.3,y-.66,B+.968)],.022,m['Rim'])
    # Task lamp, recessed ring and case.
    p.rod((x,y+.36,B+1.148),(x,y+.36,B+1.235),.196,m['Frame'],24)
    p.box((x,y-.254,B+1.249),(.515,.547,.20),m['Black'])
    p.box((x,y-.254,B+1.379),(.512,.541,.057),m['ground'])
    p.rod((x,y+.36,B+1.225),(x,y+.36,B+1.676),.039,m['Inox'])
    p.rod((x,y+.36,B+1.676),(x-.29,y+.069,B+1.923),.025,m['Black'])
    p.box((x-.301,y+.07,B+1.938),(.32,.21,.051),m['Frame'])
    p.box((x-.301,y+.07,B+1.91),(.278,.176,.012),m['warm'])
    p.flush('Enamel rolling chest',.006)
    lamp(col,'Chest light',(x-.286,y+.04,B+1.887),(x,y-.289,B+1.40),11,.319,.186,(1.,.641,.42))


def measuring_station(col,m):
    # The portable measuring stand and rotary inspection head sit in the
    # service aisle. Keep the two metre wide through-lane clear.
    p=Batch(col)
    x,y=-1.25,12.05
    def at(u,v,h):
        return Vector((x+u,y+v,B+h))
    for h,r,d,mat in ((0,.465,.084,'Rubber'),(.076,.393,.086,'Frame'),(.155,.315,.087,'Inox'),
                      (.239,.292,.245,'Black'),(.479,.295,.04,'brass'),(.516,.258,.138,'Frame')):
        p.rod(at(0,0,h),at(0,0,h+d),r,m[mat],36)
    for j in range(9):
        p.rod(at(.35*cos(.698*j),.35*sin(.698*j),.158),at(.35*cos(.698*j),.35*sin(.698*j),.176),.022,m['Rim'],6)
    pivots=[at(0,0,.641),at(-.118,.398,1.92),at(.067,-.731,2.089),at(.071,-1.041,1.787)]
    for j,(a,b) in enumerate(zip(pivots,pivots[1:])):
        axis=(b-a).normalized()
        span=axis.cross(Vector((1,0,0))).normalized()
        r=(.132,.093,.067)[j]
        for sign in (-1,1):
            side=Vector((sign*r*.78,0,0))
            outline=[(a.lerp(b,t)+side)+u*Vector((.025,0,0))+v*span*w*r
                     for t,w in ((0,1.15),(.158,.861),(.775,.648),(1,.93))
                     for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
            p.strip([outline[i:i+4] for i in range(0,16,4)],m['Frame'],wrap=True,cap=True,smooth=False)
            p.rod(a+side+axis*.11,b+side-axis*.13,.017,m['Rim'])
        p.rod(a,b,r*.646,m['Black'],18)
        p.rod(a+axis*.113,b-axis*.264,r*.586,m['Inox'],18)
        p.rod(a+axis*.154+span*r,b-axis*.304+span*r,.049,m['Black'],16)
        p.rod(b-axis*.305+span*r,b+span*r,.024,m['Rim'],14)
        for k in range(2):
            cable=[a.lerp(b,t/16)+span*r*(1.117+.765*sin(pi*t/16))+Vector((k*.056-.026,0,0))
                   for t in range(17)]
            p.pipe(cable,.016,m['Rubber' if k==0 else 'brass'],8)
    for j,(point,r) in enumerate(zip(pivots,(.198,.157,.123,.086))):
        for h,key,hull in ((1.,'Black',1.122),(.874,'Inox',1.147),(.753,'Frame',1.177),(.357,'brass',1.203)):
            dx=Vector((r*hull,0,0))
            p.rod(point-dx,point+dx,r*h,m[key],24)
        for i in range(6):
            seed=point+Vector((0,.585*r*cos(i*pi/3),.585*r*sin(i*pi/3)))
            dx=Vector((r*1.196,0,0))
            p.rod(seed-dx,seed+dx,.008,m['Rim'],6)
    a=pivots[-1]
    p.box(a+Vector((0,0,-.068)),(.29,.163,.126),m['Black'])
    for u in (-.089,.089):
        for z,r,key in ((.12,.048,'Rim'),(.136,.041,'Glass'),(.155,.027,'phosphor2')):
            p.rod(a+Vector((u,0,-z)),a+Vector((u,0,-z-.02)),r,m[key],20)
    p.box(a+Vector((0,0,-.14)),(.063,.08,.021),m['white'])
    p.pipe([at(-.02,.27,.248),at(-.153,.376,.103),at(-.288,.41,.014),at(-.638,.481,.014),
            at(-1.12,.423,.014),at(-1.48,.219,.014),at(-1.88,.217,.014),at(-2.23,.386,.014),
            at(-2.926,.386,.014)],.013,m['Rubber'])
    p.box(at(-3.067,.386,.009),(.306,.257,.018),m['Frame'])
    p.box(at(-3.067,.386,.019),(.232,.192,.007),m['Black'])
    p.rod(at(-2.989,.386,.033),at(-2.90,.386,.018),.024,m['Rubber'])
    for dx in (-.13,.13):
        for dy in (-.105,.105):
            p.rod(at(-3.067+dx,.386+dy,.017),at(-3.067+dx,.386+dy,.021),.007,m['Inox'],8)
    p.flush('Inspection stand',.003)
    lamp(col,'Task field',a+Vector((0,0,-.181)),at(.54,-1.01,0),13,.052,0,(.682,.893,1.),38)


def coachwork(s,col,m):
    p=Batch(col)
    for _,style,length,width,_,r,axle,_ in _FLEET:
        root=s.objects['Vehicles.'+style]
        # Sample the sculpted lenses directly. Shoulder lines and lens markers
        # must follow each style's actual curved nose rather than a generic box.
        bumper=s.objects[root.name+'.Bumpers']
        lenses=[f for f in bumper.data.polygons if
                bumper.data.materials[f.material_index]==m['Glass'] and f.center.y>0]
        for sign in (-1,1):
            if style=='Roadster':
                x=sign*.64*width*.5
                for rad,mat,y in ((.074,'Glass',.043),(.047,'Rim',.046),(.033,'white',.051)):
                    p.rod((x,length*.5+y-.013,.54),(x,length*.5+y,.54),rad,m[mat],20)
            else:
                pts=sorted({i for f in lenses if sign*f.center.x>0 for i in f.vertices})
                assert len(pts)==30
                verts=[bumper.data.vertices[k].co for k in pts]
                for i in (0,2):
                    edge=[v+Vector((0,0,.004)) for v in verts[i::3]]
                    p.pipe(edge,.0057,m['Inox' if i==0 else 'Trim'],6)
                edge=[v.lerp(u,.27)+Vector((0,0,.005)) for v,u in zip(verts[1::3],verts[2::3])]
                p.pipe(edge[4:],.007,m['day'],6)
                p.pipe(edge[1:3],.008,m['amber'],6)
                for i in (3,5):
                    centre=verts[i*3+1]
                    for r0,h,tag in ((.039,.008,'Rim'),(.031,.011,'Glass'),(.014,.013,'phosphor2')):
                        p.rod(centre,centre+Vector((0,0,h)),r0,m[tag],20)
            # Each alloy gets its own cap and five dark sockets.
            for axis in (axle,-axle):
                v=Vector((sign*(width*.5-.011),axis,r))
                dx=Vector((sign*.038,0,0))
                p.rod(v-dx,v,.053,m['Frame'],24)
                p.rod(v,v+dx*.14,.026,m['brass'],18)
                for i in range(5):
                    centre=v+Vector((0,.039*cos(2*pi*i/5),.039*sin(2*pi*i/5)))
                    p.rod(centre,centre+dx*.1,.006,m['Trim'],6)
        p.flush(style+' lamps and hubs').parent=root


def apply():
    scene=bpy.context.scene
    col=bpy.data.collections.new('46 / Workshop • equipment and finishes')
    scene.collection.children.link(col)
    m=finishes()
    resurface(scene,m)
    overhead(col,m)
    portal(col,m)
    bench(scene,col,m)
    cabinets(col,m)
    measuring_station(col,m)
    coachwork(scene,col,m)
    data=bpy.data.cameras.new('WORKSHOP_16')
    cam=bpy.data.objects.new('WORKSHOP_16',data)
    col.objects.link(cam)
    cam.location=(-7.52,13.37,-3.198)
    cam.rotation_euler=(Vector((.32,7.67,-3.224))-cam.location).to_track_quat('-Z','Y').to_euler()
    data.lens=20.35
    data.clip_start=.03
    bpy.context.view_layer.update()
