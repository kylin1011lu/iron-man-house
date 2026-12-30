"""Basement light, service bay and instrument bench for 17.
Use on an open copy of the 16 house. No scene saves or changes to original cameras.
"""
from math import sin,cos,pi,radians
from mathutils import Vector
import bpy
import bmesh
from garage16 import B, Batch, lamp, material, PREFIX


def cameras():
    s=bpy.context.scene
    for name,xyz,look,focal in [
            ('BENCH_17',(-9.755,9.763,-2.806),(9.9,9.29,-3.85),27.05),
            ('CARS_17',(-3.32,14.742,-4.077),(-.65,5.34,-3.173),22.22),
            ('RAMP_17',(2.967,8.49,-3.382),(14.,9.52,-3.21),31.45)]:
        if name in s.objects:continue
        data=bpy.data.cameras.new(name)
        c=bpy.data.objects.new(name,data)
        s.collection.objects.link(c)
        data.lens=focal
        data.clip_start=.02
        c.location=xyz
        c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()


def _finishes():
    keys=dict(frame='Black oxide',metal='Brushed nickel',chrome='Polished alloy',dark='Powder coat',
              black='Carbon',groove='Recess',screen='Field blue',blue='Field cyan',trace='Phosphor',
              active='Active trace',indicator='Status amber',brass='Anodised copper',box='Boxboard',
              paper='Plan stock',red='Oxblood enamel',steel='Flamed steel',warm='Recessed tungsten',
              pane='Warm cast limestone',light='Frosted fluorescent')
    m={k:bpy.data.materials[PREFIX+name] for k,name in keys.items()}
    m.update(
      paint=material('17 • brushed brass',(.708,.457,.192),.26,.79,.11),
      enamel=material('17 • bottle green',(.009,.079,.055),.28,.24,.55),
      rubber=material('17 • signal cord',(.026,.025,.023),.47,.12),
      cyan=material('17 • signal fill',(.021,.226,.371),.28,.09,light=1.7),
      board=material('17 • printed laminate',(.016,.066,.068),.37,.18),
      slate=material('17 • tunnel lining',(.114,.124,.109),.36,.22,grain=2.1),
      tar=material('17 • smooth asphalt',(.029,.027,.023),.358,.14,.11,grain=6.1),
      iron=material('17 • patinated iron',(.096,.068,.034),.505,.42,grain=4.3),
      marker=material('17 • enamel numerals',(.796,.73,.562),.405,.04),
      amber=material('17 • driveway lamp',(1.,.608,.245),.332,light=4.7))
    return m


def _aisle(scene,col,m):
    """Recess the existing lamps. A narrow vertical beam overlaps a low fan."""
    p=Batch(col)
    for name in ('Ramp wall','Ramp wall.001','Ramp','Tunnel ceiling','Curve ceiling'):
        o=scene.objects[name]
        if name.startswith('Ramp'):
            idx=len(o.data.materials)
            o.data.materials.append(m['tar' if name=='Ramp' else 'slate'])
            for f in o.data.polygons:
                if f.center.y<19.35:f.material_index=idx
        else:
            o.material_slots[0].material=m['slate']
    for o in scene.objects:
        if o.name.startswith('Atelier | Approach fan'):
            o.hide_render=o.hide_viewport=True
        if not o.name.startswith('Wall washer'):continue
        mesh=o.data
        mid=sum((o.matrix_world@v.co for v in mesh.vertices),Vector())/len(mesh.vertices)
        if mid.y>21.35:continue
        o.active_material=m['steel']
        o.location.z-=.106
        if mid.x<14:o.location.x+=1.
    scene.objects["Ramp.001"].data.energy=23.
    # Continuous radius from the straight wall into the bend. Use the same
    # nominal 12.74 m station line as the old fixtures.
    fixtures=[]
    for i in range(5):
        fixtures.append((Vector((13.+1.287*i,6.51,B)),Vector((0.,-1.,0.))))
    for i in range(1,15):
        o=scene.objects['Wall washer.%03d'%i]
        q=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
        axis=(q-Vector((18.4,19.25,q.z))).normalized() if q.y<19.25 else Vector((1,0,0))
        fixtures.append((Vector((q.x,q.y,B)),axis))
    up=Vector((0,0,1))
    for j,(origin,normal) in enumerate(fixtures):
        for height,r,k in ((.007,.112,'steel'),(.009,.087,'metal'),(.011,.072,'amber')):
            p.rod(origin+up*(height-.003),origin+up*height,r,m[k],24)
        start=origin+.043*up-normal*.059
        for name,power,radius,aim,beam,color in [
                ('Arc',1280,.029,1.84,21,(.695,1.,.922)),
                ('Apron',381,.034,.57,54,(1.,.746,.37))]:
            light=lamp(col,'17 '+name,start,origin+normal*.199+aim*up,power,radius,0,color,beam)
            light.data.spot_blend=.58
            light.visible_glossy=False
    p.flush('17 • recessed driveway lenses')
    # Form-board joints return up the serpentine walls and into the tunnel.
    for k in range(22):
        a=-pi/2+k*pi/42
        x,y=18.4+12.902*cos(a),19.25+12.902*sin(a)
        p.box((x,y,B+1.773),(.016,.012,3.53),m['frame'],(0,0,a))
    for sign in (-1,1):
        y=9.25+sign*2.902
        for j in range(5):
            p.box((12.17+j*1.442,y,B+1.78),(.012,.016,3.54),m['frame'])
        p.box((15.19,y,B+.054),(6.41,.018,.108),m['steel'])
    p.flush('17 • tunnel jointing')


def _illumination(s,col,m):
    for o in s.objects:
        if o.type!='LIGHT':continue
        for prefix,weight in [('Bay key',.34),('Bench spill',.29),('Portal pool',.58),
                              ('Clerestory bounce',.593),('Shelf wash',.42),('Chest light',.5),
                              ('Sill scallop',2.27),('Bench task',1.41),('Scope glow',.68)]:
            if o.name.startswith(PREFIX+prefix):
                o.data.energy*=weight
                if prefix=='Sill scallop':
                    o.data.spot_size=radians(61)
                    o.data.spot_blend=.658
                break
    for key,energy,tint in [
           ('Porcelain reflector',3.8,(1.,.837,.541)),('Frosted fluorescent',3.2,(.833,1.,.942)),
           ('Phosphor',1.29,(.061,.477,.658)),('Active trace',2.1,(.421,.796,1.))]:
        shader=bpy.data.materials[PREFIX+key].node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Strength'].default_value=energy
        shader.inputs['Emission Color'].default_value=(*tint,1.)
    for key,fac in [('Buffed graphite screed',.417),('Warm cast limestone',.733),('Buff formwork',.689)]:
        t=bpy.data.materials[PREFIX+key].node_tree
        ramp=next(n for n in t.nodes if n.type=='VALTORGB').color_ramp
        for stop in ramp.elements:
            r,g,b,_=stop.color
            stop.color=(r*fac,g*fac,b*fac*.869,1.)
    # The fully open coastal sky reads as an overexposed ribbon from the
    # darker interior. Preserve the seaward appearance and transmission.
    glass=s.objects['Raked lights.Panes']
    finish=glass.active_material.copy()
    finish.name=PREFIX+'17 • inward window bounce'
    glass.active_material=finish
    t=finish.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    old=out.inputs['Surface'].links[0].from_socket
    path=t.nodes.new('ShaderNodeLightPath')
    geo=t.nodes.new('ShaderNodeNewGeometry')
    mask=t.nodes.new('ShaderNodeMath')
    mask.operation='MULTIPLY'
    t.links.new(path.outputs['Is Camera Ray'],mask.inputs[0])
    t.links.new(geo.outputs['Backfacing'],mask.inputs[1])
    emission=t.nodes.new('ShaderNodeEmission')
    emission.inputs[0].default_value=(1.,.927,.737,1)
    emission.inputs[1].default_value=2.95
    add=t.nodes.new('ShaderNodeAddShader')
    t.links.new(old,add.inputs[0]);t.links.new(emission.outputs[0],add.inputs[1])
    mix=t.nodes.new('ShaderNodeMixShader')
    for k,node in enumerate([mask.outputs[0],old,add.outputs[0]]):t.links.new(node,mix.inputs[k])
    t.links.new(mix.outputs[0],out.inputs['Surface'])
    for node,x,y in [(geo,180,450),(path,180,800),(mask,400,650),(emission,390,-350),
                     (add,680,-155),(mix,940,48),(out,1140,48)]:node.location=(x,y)
    p=Batch(col)
    for j in range(10):
        x=-8.19+1.82*j
        y=1.072+.0169*x*x
        upper=(x,y+.125,-.936)
        lower=(x,y+.302,-1.915)
        p.rod(upper,lower,.006,m['steel'])
        for k in range(2):
            z=-1.858+k*.82
            p.rod((x-.061,y+.291-k*.133,z),(x-.061,y+.303-k*.133,z),.016,m['steel'],12)
    p.flush('17 • shuttering ties')
    for j in range(4):
        x=-4.65+j*3.10
        key=lamp(col,'17 Sky strip',(x,2.664,-2.38),(x-.4,6.15,-3.62),89,2.63,.79,(1.,.902,.76))
        key.visible_transmission=False
    for j in range(4):
        x=-6.93+j*4.414
        lamp(col,'17 Ground pool',(x,6.773,-1.238),(x-1.18,7.56,B),41,.068,0,(1.,.958,.774),51)
    lamp(col,'17 Lintel hotspot',(9.534,9.68,-1.11),(11.26,9.68,-1.52),46,.16,0,(1.,.858,.609),57)


def _restage(s):
    # Aisle centre moved away from the shelves. Keep the straight lane
    # and the door-to-bench walk outside the table, chair and lamp envelope.
    shift=Vector((1.412,.421,0))
    s.objects['Workshop.Root'].location+=shift
    for o in s.objects:
        if o.name.startswith((PREFIX+'Bench task',PREFIX+'Scope glow')):o.location+=shift
    for i,style in enumerate(['Fastback','Roadster','Wedge','GT']):
        s.objects['Vehicles.'+style].rotation_euler.z=radians([-31,-26,-26,-25][i])
    pivot=Vector((-1.25,12.05,B))
    field=s.objects[PREFIX+'Task field']
    station=s.objects[PREFIX+'Inspection stand']
    # Recenter inspection equipment at the service side of the mat.
    new=Vector((-1.39,11.82,B))
    station.scale*=.664
    station.location=new-.664*pivot
    # The cable now runs beside the raised registration mat. Flatten the
    # underside of its bends at the slab without lifting the stand's feet.
    floor=pivot.z+.00002/.664
    for v in station.data.vertices:
        if v.co.z<floor:v.co.z=floor
    station.data.update()
    field.location=new+.664*(field.location-pivot)
    # Move the wheeled seat aside to reveal the steel underframe and crates.
    for title in ('Workshop.ChairBase','Workshop.Seat'):
        seat=s.objects[title]
        seat.rotation_euler.z=radians(24)
        seat.location=Vector((.719,-1.359,0))-seat.rotation_euler.to_matrix()@Vector((.14,-.984,0))
    bpy.context.view_layer.update()


def apply():
    scene=bpy.context.scene
    m=_finishes()
    col=bpy.data.collections.new('46b / Workshop • service aisle and instruments 17')
    scene.collection.children.link(col)
    _restage(scene)
    _aisle(scene,col,m)
    _illumination(scene,col,m)
    _bay(scene,col,m)
    _workbench(scene,col,m)
    _instruments(col,m)
    bpy.context.view_layer.update()


def _bay(s,col,m):
    """Open service lane with hanging canopy, tool wall and removable hoists."""
    p=Batch(col)
    old=s.objects[PREFIX+'Lamp cassettes'].data
    # Remove the eleven complete cassettes under the new hood, keeping
    # the two continuous rails and the five over the open lane.
    bm=bmesh.new()
    bm.from_mesh(old)
    covered=[v for v in bm.verts if v.co.y>11.85 and -9.76<v.co.x<4.2]
    bmesh.ops.delete(bm,geom=covered,context='VERTS')
    bm.to_mesh(old)
    bm.free()
    old.update()
    # Planar chamfer following the inner steel rail. Keep glazing and stair
    # returns clear. Wireway, cover plates and visible drop brackets.
    for i in range(7):
        x=-7.409+i*1.868
        p.strip([[(x+dx,13.777,-.919),(x+dx,13.777,-1.471),
                  (x+dx,12.187,-2.044),(x+dx,12.082,-1.961),
                  (x+dx,12.95,-.919)] for dx in (-.928,.928)],
                m['iron'],wrap=True,cap=True,smooth=False)
        p.box((x,12.078,-2.039),(1.853,.125,.053),m['frame'])
        p.box((x,12.079,-2.073),(1.846,.049,.014),m['metal'])
        for u in (-.86,.86):
            p.rod((x+u,12.003,-2.045),(x+u,12.021,-2.045),.012,m['chrome'],8)
    # Temper existing fluorescent bank hidden inside the new valance.
    for o in s.objects:
        if o.name.startswith(PREFIX+'Bench spill') and o.location.x<4.7:
            o.location.y=13.198
            o.location.z=-1.693
            o.data.energy=33.
            o.data.size_y=.584
    for i in range(14):
        x=-7.88+i*.935
        p.box((x,12.981,-1.825),(.452,1.399,.099),m['steel'])
        for j in range(4):
            p.rod((x-.154+.102*j,12.328,-1.9),(x-.154+.102*j,13.591,-1.9),.019,m['light'])
    canopy=p.flush('17 • chamfered service cove',.002)
    canopy.location.y-=.373
    canopy.location.z+=.185
    # Rolling cabinets, shallow sheet stock, labels, and a perforated
    # rack fill the left return glimpsed beyond both blue monitors.
    for i in range(5):
        x=-7.416+i*1.604
        p.box((x,13.426,B+1.817),(1.586,.082,1.637),m['steel'])
        p.box((x,12.993,B+.578),(1.571,.771,1.02),m['dark'])
        p.box((x,12.966,B+1.107),(1.584,.875,.064),m['metal'])
        for k in range(6):
            z=B+.201+.148*k
            p.box((x,12.592,z),(1.52,.035,.141),m['red' if i==2 else 'frame'])
            p.box((x,12.562,z+.049),(1.501,.037,.021),m['metal'])
            p.box((x+.523,12.569,z-.013),(.129,.011,.049),m['paper'])
        p.box((x,13.205,B+2.297),(1.591,.551,.047),m['frame'])
        p.box((x,12.952,B+2.258),(1.351,.048,.023),m['light'])
        # Interleaved sample drawers and open bins of varying sizes.
        for j in range(7):
            a=x-.661+.219*j
            z=B+1.788
            height=.098+.045*(j%4)
            tone=('steel','red','enamel','dark','box')[(i*7+j)%5]
            p.box((a,13.201,z+height/2),(.206,.31,height),m[tone])
            p.box((a,13.041,z+height-.033),(.133,.012,.031),m['marker'])
            p.box((a,13.024,z+height-.034),(.07,.017,.006),m['black'])
            if j%2:
                p.rod((a,12.836,B+1.143),(a,12.836,B+1.346+.018*j),.061,m['metal'],20)
                p.rod((a,12.836,B+1.346+.018*j),(a,12.836,B+1.419+.018*j),.026,m['red'])
        p.box((x,13.191,B+1.762),(1.593,.438,.045),m['frame'])
        if i%2:
            for j in range(2):
                a=x-.602+.824*j
                p.box((a,13.02,B+1.416),(.335,.428,.55),m['frame'])
                p.box((a,12.797,B+1.452),(.311,.028,.408),m['black'])
                p.box((a,12.778,B+1.476),(.284,.013,.161),m['screen'])
                for k in range(4):
                    p.box((a-.028,12.77,B+1.431+.034*k),(.144+.037*sin(k*2),.009,.013),m['trace'])
                    p.rod((a+.038*k,12.775,B+1.317),(a+.038*k,12.743,B+1.317),.013,m['metal'])
        if i<4:
            lamp(col,'17 drawer task',(x,12.759,B+2.206),(x,13.435,B+1.34),16.,1.366,.059,(.664,.909,1.))
        for side in (-1,1):
            p.box((x+.782*side,13.37,B+1.799),(.03,.055,1.407),m['metal'])
    cabinets=p.flush('17 • alley wall instrument chests',.002)
    cabinets.location.y+=2.42
    for o in col.objects:
        if o.name.startswith(PREFIX+'17 drawer task'):o.location.y+=2.42
    # Short steel support and signature enamel plate to the left of the portal.
    p.box((11.272,12.963,B+1.871),(.047,1.032,1.167),m['steel'])
    p.box((11.243,12.963,B+1.871),(.03,.985,1.115),m['marker'])
    p.box((11.223,12.963,B+2.294),(.019,.908,.17),m['red'])
    for j in range(8):
        p.box((11.21,12.963-.32+.091*j,B+2.294),(.008,.029,.089),m['marker'],(.273,0,0))
    for r,key,x in ((.344,'frame',11.219),(.295,'red',11.21),(.237,'marker',11.2)):
        p.rod((x,12.963,B+1.839),(x-.008,12.963,B+1.839),r,m[key],36)
    for j in range(5):
        a=j*2*pi/5
        p.rod((11.189,12.963,B+1.839),(11.189,12.963+.187*sin(a),B+1.839+.187*cos(a)),.028,m['iron'])
    p.box((11.217,12.963,B+1.414),(.012,.799,.041),m['red'])
    p.flush('17 • enamel bay marker',.001)


def _workbench(s,col,m):
    """Parts, test circuits and traces on the bench's local coordinate axes."""
    p=Batch(col)
    # Illuminated test jig on the steel top. Insets carry the contact pins.
    p.box((.236,-.111,.959),(.524,.357,.045),m['frame'])
    p.box((.236,-.111,.985),(.493,.324,.012),m['screen'])
    for x in (.007,.464):
        p.box((x,-.111,.998),(.01,.321,.009),m['trace'])
    for i in range(2):
        x=.116+.204*i
        for j in range(3):
            r=.081-.01*j
            p.rod((x,-.112,.989+.01*j),(x,-.112,.999+.01*j),r,m[('metal','dark','paint')[j]],24)
        for j in range(8):
            a=j*pi/4
            v=Vector((x+.038*cos(a),-.112+.038*sin(a),1.019))
            p.rod(v,v+Vector((0,0,.036)),.0045,m['chrome'],8)
        p.rod((x,-.112,1.019),(x,-.112,1.094),.015,m['brass'],12)
        p.rod((x,-.112,1.094),(x,-.112,1.104),.02,m['cyan'],16)
    for j in range(2):
        p.pipe([(.468,-.214+.07*j,1.),(.495,-.22+.07*j,1.057),(.519,-.151+.035*j,1.064),
                (.495,-.033+.089*j,1.066),(.426,.135+.033*j,.951),(.218,.183+.076*j,.95),
                (-.088,.19+.051*j,.946),(-.296,.227+.032*j,.96)],
               .005,m['rubber' if j else 'red'],8)
    # Desk tools, open reference book and angle-poise magnifier.
    for j in range(10):
        a=j*.039
        p.box((1.506,-.926,.92+.004*j),(.476,.228,.004),m['paper'],(0,0,a*.55-.133))
    for j in range(6):
        p.box((1.464,-.979+j*.019,.959),(.208+.069*sin(j),.004,.001),m['frame'])
    p.rod((1.617,-1.,.967),(1.677,-.838,.967),.006,m['brass'])
    for x,y in ((1.772,-.672),(1.816,-.328),(-1.858,-.146)):
        p.rod((x,y,.905),(x,y,1.023),.036,m['metal'],18)
        p.rod((x,y,1.023),(x,y,1.038),.034,m['black'],18)
        p.rod((x,y,1.038),(x,y,1.054),.014,m['red'])
    p.box((-1.74,-.249,1.148),(.262,.326,.019),m['board'])
    for i in range(5):
        for j in range(3):
            p.box((-1.827+.044*i,-.356+.083*j,1.168),(.032,.056,.023),m['dark'])
            for side in (-1,1):
                p.box((-1.827+.044*i+side*.017,-.356+.083*j,1.164),(.004,.045,.009),m['chrome'])
    for x,y,base in ((-.725,.182,1.0445),(.852,.279,.925)):
        for j in range(5):
            p.rod((x,y,base+.032*j),(x,y,base+.004+.032*j),.069,m['metal'],24)
        p.rod((x,y,base+.001),(x,y,base+.127),.045,m['brass'],24)
    p.flush('17 • analogue test jig',.0011).parent=s.objects['Workshop.Root']
    # An articulated loupe and lens above the illuminated test contacts.
    p.rod((-.221,.319,.928),(-.221,.319,.972),.081,m['steel'],20)
    pivot=[(-.221,.319,.962),(-.269,.32,1.32),(.029,.219,1.478),(.154,.117,1.37)]
    for a,b in zip(pivot,pivot[1:]):
        p.rod(a,b,.017,m['metal'])
        h=Vector((0,.033,0))
        p.rod(Vector(b)-h,Vector(b)+h,.036,m['frame'],18)
    for r,z,key in ((.082,1.322,'frame'),(.065,1.304,'metal'),(.057,1.299,'light')):
        p.rod((.154,.117,z),(.154,.117,z+.052),r,m[key],28)
    p.flush('17 • movable task head').parent=s.objects['Workshop.Root']
    lamp(col,'17 Optics',(-4.661,9.517,-3.405),(-4.883,9.462,-3.682),3.12,.081,.081,(.641,.876,1.))
    # Vary each monitor without making the physical surfaces dependent on a
    # bitmap, a camera or a baked capture of the film.
    for j,screen in enumerate(sorted((o for o in s.objects if o.name.startswith('Workshop.Screen') and '.Display.' in o.name),key=lambda o:o.name)):
        for i in range(4):
            p.box((-.207+.138*i,-.039,.164),(.131,.001,.012),m['cyan' if i==j else 'blue'])
        for i in range(13):
            p.box((-.194+.032*i,-.039,-.002),(.002,.001,.281),m['blue'])
        for i in range(9):
            p.box((0,-.039,-.13+.031*i),(.389,.001,.002),m['blue'])
        # Sectioned rotating component drawn in partial perspective.
        for index in range(13):
            pts=[]
            for k in range(37):
                t=k*pi/18+j*.25
                a=-.077+.013*index
                r=.091+.014*cos(index*.77+j*1.38)
                x=a+r*cos(t)*.504
                z=.057*sin(t)+a*(.4 if j%2 else -.391)
                pts.append((x,-.042,z+.015))
            p.pipe(pts,.00108,m['active' if index%6==0 else 'trace'],5)
        for side in (-1,1):
            for i in range(10):
                p.box((side*.225,-.043,.12-.024*i),(.021+.015*sin(i+j),.001,.004),m['trace'])
        p.flush('17 • spindle trace %d'%j).parent=screen


def _instruments(col,m):
    """A shrouded metrology rack and lockable set of instruments left of the desk."""
    p=Batch(col)
    x,y=-4.525,12.837
    for side in (-1,1):
        for j in (-1,1):
            a,b=x+.347*side,y+.556*j
            p.box((a,b,B+.587),(.042,.042,.983),m['steel'])
            p.rod((a-.021,b,B+.064),(a+.021,b,B+.064),.065,m['black'],18)
            p.box((a,b,B+.159),(.067,.078,.088),m['metal'])
    for h in (.186,.683,1.027):
        p.box((x,y,B+h),(.792,1.242,.042),m['steel'])
        p.box((x-.393,y,B+h),(.014,1.233,.02),m['metal'])
    for j in range(4):
        q=B+.258+j*.106
        p.box((x-.053,y,q),(.579,1.052,.098),m['dark'])
        p.box((x-.347,y,q),(.012,1.019,.073),m['frame'])
        p.box((x-.364,y-.159,q+.006),(.02,.324,.016),m['metal'])
        for i in range(8):
            p.box((x-.36,y+.219+i*.035,q),(.016,.012,.026),m['black'])
    for j in range(2):
        v=y+.267*(1-2*j)
        p.box((x-.03,v,B+.846),(.611,.483,.296),m['frame'])
        p.box((x-.344,v,B+.846),(.019,.467,.269),m['enamel'])
        for k in range(3):
            p.rod((x-.368,v+.1*k-.116,B+.891),(x-.346,v+.1*k-.116,B+.891),.027,m['metal'],16)
            p.box((x-.357,v+.1*k-.116,B+.789),(.01,.05,.019),m['indicator' if j==0 else 'trace'])
    for j in range(4):
        p.box((x-.074,y+.251,B+1.079+.065*j),(.436,.517,.061),m['dark' if j%2 else 'steel'])
        p.box((x-.301,y+.248,B+1.087+.065*j),(.023,.458,.014),m['metal'])
    p.rod((x,y-.313,B+1.052),(x,y-.313,B+1.124),.172,m['frame'],24)
    p.rod((x,y-.313,B+1.09),(x,y-.313,B+1.359),.101,m['metal'],22)
    for k in range(7):
        h=B+1.107+.032*k
        p.rod((x,y-.313,h),(x,y-.313,h+.015),.157,m['brass' if k%2 else 'steel'],18)
    for j in range(4):
        p.pipe([(x-.301,y-.113+.07*j,B+.798),(x-.473,y-.118+.072*j,B+.698),
                (x-.467,y+.016*j,B+.45),(x-.413,y+.178+.046*j,B+.325)],
               .008,m['rubber' if j%2 else 'red'],7)
    p.flush('17 • rolling metrology rack',.003)
