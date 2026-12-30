"""Malibu 18 • the low return over the gallery, entrance reveal and water.

Everything is in metres. Both floor meshes, the stair enclosure, its landings
and the original reference cameras are kept intact. The suspended soffit is
independent of the upper deck. Night power changes live only in the render job.
"""
from math import sin,cos,tau
import bpy
from mathutils import Vector,noise
from studio import group,mesh,box,mat,slab,strip,area,disk,rod,spline,link
from living16 import finish

def cameras():
    s=bpy.context.scene
    group('59c / Court • survey')
    for name,eye,aim,lens,ref in [
       ('HALL_18',(1.14,8.15,1.195),(-5.315,19.78,1.816),24.25,'ATRIUM_AXIAL'),
       ('TURN_18',(-1.58,13.234,1.245),(-1.173,18.43,1.217),26.47,'STAIRS'),
       ('SOUTH_18',(-7.145,10.414,1.19),(1.475,12.43,1.61),16.71,'LIVING_REVERSE')]:
        c=link(bpy.data.objects.new(name,bpy.data.cameras.new(name)))
        c.data.clip_start=.022
        c.data.clip_end=12000
        c.data.lens=lens
        c.location=eye
        c.rotation_euler=(Vector(aim)-c.location).to_track_quat('-Z','Y').to_euler()
        c['reference']=ref
    bpy.context.view_layer.update()

def light(name,pos,target,watts,w,h,c=(1.,.724,.438)):
    o=area('Loggia | '+name,pos,target,watts,w,h,c)
    o.visible_glossy=False
    o.visible_transmission=False
    return o

def override(o,m,i=0):
    slot=o.material_slots[i]
    slot.link='OBJECT'
    slot.material=m

def materials():
    return dict(
        plaster=finish('Court alabaster',(.414,.315,.246),(.503,.407,.295),(4,4,4),.395,.0007),
        stone=finish('Fluted Roman limestone',(.20,.151,.098),(.44,.372,.286),(20,15,.61),.454,.0013),
        dark=finish('Cleft umber',(.017,.012,.009),(.064,.05,.034),(13,16,.7),.359,.0006),
        quartz=finish('Canyon boulder',(.048,.022,.008),(.27,.149,.071),(3.5,4,8),.613,.005),
        lining=finish('Polished pear',(.065,.027,.01),(.315,.155,.052),(2,38,.29),.205,.00042),
        oak=finish('Rift bronze oak',(.024,.013,.009),(.098,.044,.018),(28,29,.54),.328,.00054),
        lamp=mat('Court | frosted lantern',(1.,.671,.368),.4,glow=4.1),
        gold=mat('Court | spun brass',(.45,.218,.077),.31,.76),
        edge=mat('Court | dark patina',(.048,.027,.014),.3,.71),
        basalt=finish('Wet charcoal',(.019,.022,.012),(.115,.124,.082),(9.,8.,2.),.277,.00064))

def ceiling(s,p):
    group('59 / Court • curved gallery and reveal')
    # Tangency into the west room. Leave an open halo around the water
    # screen and end this lining on the hall side of the upper flight.
    path=spline([(-11.5,13.31),(-9.5,13.284),(-7.97,12.803),(-6.11,12.753),(-5.301,13.103),(-4.376,15.143),
                 (-3.136,16.36),(-2.463,16.84),(-2.36,17.47),(-2.47,18.04),
                 (-3.24,18.483),(-4.93,18.562),(-6.14,18.659),(-8.9,19.425),(-11.5,20.3)],12,False)
    # Terminate the previous cove inside the return. The seaward
    # plaster fillet and both of its curved metal trims retain their profile.
    for name in ('Gallery fascia','Soffit | west return'):
        o=s.objects[name]
        for vert in o.data.vertices:
            if vert.co.y>13.57:
                vert.co.y=13.57+(vert.co.y-13.57)*.235
        o.data.update()
    for o in s.objects:
        if o.name=='Salon17.Gallery.White fascia' or o.name.startswith('Salon17 | Gallery rim'):
            vertices=o.data.vertices if o.type=='MESH' else o.data.splines[0].points
            for v in vertices:
                if v.co.y>12.995:v.co.y=12.995+(v.co.y-12.995)*.64
            if o.type=='MESH':o.data.update()
    slab('Loggia | suspended cornice',path,2.445,3.568,p['plaster'],.033)
    slab('Loggia | bookmatched lining',path,2.414,2.448,p['lining'],.012)
    rod('Loggia | brass drip',[(x,y,2.448)for x,y in path],.0085,p['gold'])
    rod('Loggia | upper arris',[(x,y,3.559)for x,y in path],.006,p['edge'])
    for i in range(12):
        x=-10.966+i*.695
        j=min(9.3,abs(x+2.7))
        a=16.49-.165*j
        b=18.26+.019*j*j
        if i==11:a=17.01
        box('Loggia | soffit joint',(x,(a+b)*.5,2.413),(.004,b-a,.002),p['edge'])
    for x,y in [(-10.12,17.35),(-8.97,17.68),(-6.336,17.97),(-5.05,17.745),(-3.33,17.74)]:
        disk('Loggia | bronze recess',x,y,2.404,.069,.012,p['edge'],.003)
        disk('Loggia | recessed lens',x,y,2.402,.021,.004,p['lamp'],.001)
    # A curved stone pier and its recessed toe, clear of the route to B1.
    disk('Loggia | pier shadow',-7.107,17.7,0,.658,.095,p['edge'],.008,96,.922)
    disk('Loggia | stone pier',-7.107,17.7,.091,.689,2.327,p['stone'],.012,128,.945)
    for i in range(12):
        a=i*tau/12
        x,y=-7.107+.689*cos(a),17.7+.945*sin(a)
        rod('Loggia | ashlar reveal',[(x,y,.1),(x,y,2.409)],.0021,p['dark'])
    # Recessed ceiling over the walk behind the short return.
    slab('Loggia | short return',[(-11.58,18.28),(-7.1,18.35),(-6.858,18.72),(-6.912,22.87),
         (-11.58,22.87)],2.912,3.106,p['lining'],.016)
    box('Loggia | ash return',(-11.643,18.261,1.208),(.312,1.196,2.41),p['oak'],.052)
    # The old freestanding partition terminated halfway along this room.
    for name in ['Salon picture','Salon relief','West partition']:
        bpy.data.objects.remove(s.objects[name],do_unlink=True)
    strip('Loggia | alcove return',spline([(-9.55,11.84),(-10.01,14.25),(-10.38,15.12),
          (-11.43,16.03),(-11.63,18.84),(-11.82,21.86)],8,False),.001,3.409,p['stone'],.226,.014)
    # Alternating, deep bronze fins in front of a continuous cove.
    for j,(x,y,count,step,height) in enumerate([(-11.604,18.86,7,.479,2.4),(-8.174,22.745,3,.263,2.88)]):
        w=step*count
        center=x+(count-1)*step/2
        box('Loggia | lantern back',(center,y+.058,height/2),(w,.114,height),p['dark'],.009)
        box('Loggia | lantern sill',(center,y-.22,.089),(w,.46,.178),p['edge'],.004)
        for i in range(count):
            u=x+i*step
            box('Loggia | luminous slit',(u,y-.012,.5*height),(.085,.022,height-.42),p['lamp'],.006)
            box('Loggia | deep fin',(u+.12,y-.14,height*.5),(.112,.28,height-.014),p['oak'],.004,-.16)
            box('Loggia | metal edge',(u+.144,y-.28,height*.5),(.035,.011,height-.018),p['gold'],.002,-.16)
        light('lantern '+str(j),(center,y-.28,1.154),(center+.23,y-2.7,1.02),34,w,.16)
    light('stone reveal',(-6.021,18.83,2.199),(-6.717,17.444,1.5),21,.316,1.311,(1,.871,.698))
    light('back wall',(-8.982,21.96,1.266),(-8.13,22.846,1.994),31,.6,1.783)
    light('tip',(-3.554,14.417,3.431),(-4.836,16.1,2.81),14,.934,.389)

def apply():
    s=bpy.context.scene
    p=materials()
    ceiling(s,p)
    finishes(s,p)
    entry(s,p)
    music_return(s,p)
    bpy.context.view_layer.update()

def night():
    s=bpy.context.scene
    for k in ('Bounce.002','Bounce.003','Bounce.005','Salon17 | Vessel','Evening | Prints','Evening | Landing','Hall | reflected wash'):
        s.objects[k].data.energy*=.36
    for name,w in [('Dusk | landing',9),('Dusk | upper flight',3),('Dusk | gallery rim',3),
            ('Stair | wash',4),('Stair | wash.001',4),('Stair | wash.002',9),
            ('Evening | Pebbles',17),('Cove | amber grazing',6),('Descending | step wash',94),
            ('Short | wash',14),('Turn | glow',12)]:
        lamp=s.objects[name]
        lamp.data.energy=w
        lamp.hide_render=False
    for name in ['Rill | reflected light','Cove | amber grazing','Evening | Rivulets']:
        s.objects[name].data.color=(.42,.927,.911)
    n=bpy.data.materials['Atrium | water film'].node_tree.nodes
    n['Map Range'].inputs[3].default_value=.962
    n['Map Range'].inputs[4].default_value=.846
    n['Principled BSDF'].inputs['Metallic'].default_value=.044
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value=.119
    n['Principled BSDF'].inputs['Roughness'].default_value=.235
    s.objects['Loggia | lantern 0'].data.energy=5.5
    s.objects['Loggia | well'].data.energy=15
    s.objects['Loggia | stair graze'].data.energy=32
    s.objects['Loggia | stone reveal'].data.energy=51
    s.objects['Loggia | stair light'].data.energy=9.6
    s.objects['Loggia | floor light'].data.energy=9.2
    s.objects['Loggia | step kicker'].data.energy=6.2
    s.objects['Rill | reflected light'].data.energy=4.1
    s.objects['Evening | Rivulets'].data.energy=3.
    s.objects['Evening | Landing'].data.energy=24
    s.objects['Loggia | back wall'].data.energy=15
    s.objects['Evening | Prints'].data.energy=5
    s.objects['Loggia | niche reflection'].data.energy=34
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.033
    n=bpy.data.materials['Screen | highlights'].node_tree.nodes
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.096
    b=bpy.data.materials['Court | frosted lantern'].node_tree.nodes['Principled BSDF']
    b.inputs['Emission Strength'].default_value=2.345
    s.objects['Loggia | piano corner'].data.energy=.4
    s.objects['Loggia | lantern 1'].data.energy=11
    s.objects['Loggia | passage'].data.energy=12.5
    s.objects['Loggia | step fan'].data.energy=9.
    s.objects['Loggia | east wall'].data.energy=14.
    s.objects['Loggia | tip'].data.energy=4.7

def finishes(s,p):
    # Use material slots for the existing stair enclosure. None of the
    # stair tread meshes, supports or landing trims are re-cut.
    override(s.objects['Atrium | curved retaining wall'],p['basalt'])
    override(s.objects['Water bed | low rim'],p['basalt'])
    for o in s.objects:
        if o.name.startswith(('Flight.HIGH.','Tread | honed inset')):
            override(o,p['dark'])
        if o.name.startswith('Stair | limestone panel') or o.name in ('Landing | returning limestone','Stair | curved receiver','Stair | west jamb'):
            override(o,p['stone'])
    # Continue the lobby's polished paving with a low reflective finish.
    q=finish('Polished bronze flagstone',(.048,.024,.011),(.123,.078,.041),(3.42,3.16,2.),.19,.00078)
    bs=q.node_tree.nodes['Principled BSDF']
    bs.inputs['Coat Weight'].default_value=.76
    bs.inputs['Coat Roughness'].default_value=.099
    # Keep this finish inside the court, including the 14.52 m joint
    # with the salon paving. Do not change exposed terraces or the entry.
    floor=s.objects['01 | Main continuous slab']
    stone=floor.material_slots[1].material.copy()
    stone.name='Court | threshold to timber'
    tree=stone.node_tree
    out=tree.nodes['Material Output']
    old=out.inputs['Surface'].links[0].from_socket
    n=tree.nodes
    def add(t,x,y):
        a=n.new('ShaderNode'+t);a.location=(x,y);return a
    def math(op,a,b,x,y):
        m=add('Math',x,y);m.operation=op
        for pin,v in zip(m.inputs,(a,b)):
            if isinstance(v,float):pin.default_value=v
            else:tree.links.new(v,pin)
        return m.outputs[0]
    sep=add('SeparateXYZ',-740,-624)
    tree.links.new(add('NewGeometry',-972,-624).outputs[0],sep.inputs[0])
    factors=[]
    for j,(axis,op,threshold) in enumerate([(0,'GREATER_THAN',-11.63),(0,'LESS_THAN',5.01),
                            (1,'GREATER_THAN',13.97),(1,'LESS_THAN',22.954)]):
        factors.append(math(op,sep.outputs[axis],threshold,-498,-330-169*j))
    cond=math('MULTIPLY',math('MULTIPLY',*factors[:2],-287,-370),math('MULTIPLY',*factors[2:],-287,-814),-80,-586)
    surf=add('BsdfPrincipled',199,-394)
    surf.inputs['Base Color'].default_value=(.083,.047,.024,1.)
    surf.inputs['Roughness'].default_value=.189
    surf.inputs['Coat Weight'].default_value=.72
    surf.inputs['Coat Roughness'].default_value=.126
    tex=add('TexNoise',-530,-1160)
    tree.links.new(sep.inputs[0].links[0].from_socket,tex.inputs[0])
    tex.inputs['Scale'].default_value=12.
    grain=add('Bump',-198,-1151)
    grain.inputs['Strength'].default_value=.21
    grain.inputs['Distance'].default_value=.003
    tree.links.new(tex.outputs[0],grain.inputs['Height'])
    tree.links.new(grain.outputs[0],surf.inputs['Normal'])
    mix=add('MixShader',607,-240)
    for a,pin in zip((cond,old,surf.outputs[0]),mix.inputs):tree.links.new(a,pin)
    out.location=(868,-220)
    tree.links.new(mix.outputs[0],out.inputs[0])
    override(floor,stone,1)
    for o in s.objects:
        if o.name.startswith('Salon17 | Entrance paving'):override(o,q)
    b=bpy.data.materials['Atrium | water film'].node_tree.nodes
    b['Color Ramp'].color_ramp.elements[0].color=(.011,.027,.018,1)
    b['Color Ramp'].color_ramp.elements[1].color=(.23,.44,.369,1)
    b['Vector Math'].inputs[1].default_value=(3.26,3.26,.17)
    n=bpy.data.materials['Screen | highlights'].node_tree.nodes
    n['Principled BSDF'].inputs['Emission Color'].default_value=(.526,.901,1.,1.)
    next(t for t in n if t.type=='MIX_SHADER').inputs[0].default_value=.58

def entry(s,p):
    # Entrance reveal: separate the side facing the stair and the recessed
    # bronze light channels beyond the pier. Keep the walk clear behind it.
    group('59b / Court • gallery detail')
    for i,x in enumerate([-11.593,-11.114,-10.635,-10.156,-9.677,-9.198,-8.719]):
        box('Loggia | return lantern',(x,18.481,1.19),(.036,.056,1.495),p['lamp'],.009)
    for i,x in enumerate([-8.174,-7.911,-7.648]):
        box('Loggia | inner lantern',(x,22.301,1.464),(.083,.036,2.48),p['lamp'],.012)
    light('pier rim',(-6.452,19.627,1.174),(-6.997,17.699,1.641),15,.174,1.712,(.963,.782,.559))
    light('niche reflection',(-7.71,22.224,1.717),(-7.37,19.72,2.725),56,.765,1.9)
    light('stair graze',(-.47,21.06,.679),(-.67,22.84,2.386),62,1.533,.116,(1.,.819,.496))
    light('step kicker',(3.487,16.532,.867),(3.4,17.744,.42),23,1.17,.112,(1,.887,.551))
    light('piano corner',(2.842,12.714,3.114),(3.405,13.637,1.74),8,.24,.515,(.889,.932,.802))
    light('stair light',(-3.529,20.22,1.218),(-3.055,22.189,1.487),8,.54,.317,(.949,.788,.539))
    light('floor light',(-4.185,20.748,.372),(-4.388,21.313,-.06),5,.592,.118,(1,.742,.407))
    light('well',(1.73,18.756,3.438),(.13,20.728,1.52),39,.257,1.254,(.297,.742,1.))
    # Polished stone at the foot of the pier. Irregular triangular sections.
    verts=[];faces=[]
    for j in range(17):
        t=j/16
        for k in range(40):
            a=k*tau/40
            x,y=cos(a),sin(a)
            f=noise.fractal((x*1.07,y*.93,t*1.69),.731,2.11,3,noise_basis='PERLIN_NEW')
            r=(max(.001,1-(t-.23)**2/.61)**.44)*(.848+.22*f)
            verts.append((-6.346+r*x*.97-.262*t,16.844+r*y*.61,max(.001,t*1.195+.184*f*t)))
            i=j*40+k
            h=j*40+(k+1)%40
            if j:faces.append((i-40,h-40,h,i))
    faces.extend([tuple(range(39,-1,-1)),tuple(range(len(verts)-40,len(verts)))])
    mesh('Loggia | basalt seat',verts,faces,p['quartz'],smooth=True)

def music_return(s,p):
    # Float a second dark reveal across the threshold above the piano.
    # Only the soffit continues over the 1.9 m wide walk to the short stair.
    a=spline([(4.09,16.69),(3.45,15.16),(2.94,13.89),(2.886,12.096),
        (3.143,10.221),(3.977,9.079),(5.24,8.73),(6.96,8.612)],14,False)
    profile=a+[(6.96,14.907),(5.58,15.18),(4.72,16.72)]
    slab('Loggia | music eyebrow',profile,3.553,3.785,p['lining'],.018)
    strip('Loggia | music surround',a,3.552,3.842,p['dark'],.065,.009)
    rod('Loggia | music edge',[(x,y,3.551)for x,y in a],.008,p['gold'])
    override(s.objects['Gallery return'],p['stone'])
    # Close the view straight into the exterior entry glazing with a
    # shallow freestanding return behind the passage, east of its walk.
    line=spline([(7.662,14.927),(7.485,15.621),(7.448,17.321),(7.736,18.853),(8.779,19.664)],12,False)
    strip('Loggia | linen screen',line,.008,3.991,p['stone'],.101,.012)
    strip('Loggia | shadow base',line,.003,.068,p['edge'],.108,.002)
    for j in (9,24,39):
        x,y=line[j]
        rod('Loggia | shadow seam',[(x-.052,y,.069),(x-.052,y,3.983)],.0033,p['gold'])
    light('passage',(6.28,15.692,3.465),(7.495,17.875,1.525),24,.474,1.479,(.996,.794,.58))
    light('step fan',(2.31,16.775,2.92),(2.963,17.75,.27),14,1.551,.356,(1.,.85,.532))
    light('east wall',(3.788,15.477,3.214),(4.32,17.21,1.606),10,.774,1.164,(.738,.715,.555))
    light('landing seam',(5.7,16.149,2.837),(4.668,16.92,1.495),21,.412,1.694,(.667,.715,.799))
