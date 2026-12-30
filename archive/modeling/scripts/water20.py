"""Re-light the existing glass cascade and curved stair without changing their geometry."""
import bpy
from studio import group,mat,area
from living16 import finish
from court18 import override

def lamp(name,at,to,watts,w,h,rgb):
    ob=area('Rill20 | '+name,at,to,watts,w,h,rgb)
    ob.visible_glossy=False
    ob.visible_transmission=False
    return ob

def materials(s):
    basalt=finish('Night basalt',(.005,.004,.003),(.027,.019,.012),(3.1,3.4,12.),.425,.00046)
    back=finish('Hewn sand',(.279,.221,.146),(.346,.283,.202),(1.33,1.13,2.2),.519,.00032)
    basin=finish('Green onyx edge',(.045,.041,.018),(.149,.139,.072),(6.1,7.5,8.),.232,.00084)
    shadow=mat('Rill20 | basalt shadow',(.007,.005,.004),.493,.057)
    handrail=mat('Rill20 | bronzed steel',(.092,.078,.041),.19,.68)
    seam=mat('Rill20 | glass joint',(.014,.019,.014),.304,.28,.798)
    for o in s.objects:
        if o.name.startswith('Flight.HIGH.'):
            override(o,basalt)
            if len(o.material_slots)>1:override(o,shadow,1)
        elif o.name.startswith('Tread | honed inset') and o.bound_box[0][2]>.4:
            override(o,shadow)
        elif o.name.startswith(('B1 | wall rail','B1 | bracket','B1 | mounting plate')):
            override(o,handrail)
        elif o.name.startswith('Screen | seam'):
            override(o,seam)
        elif o.name.startswith(('Landing | returning limestone','Stair | curved receiver','Stair | west jamb')):
            override(o,back)
        elif o.name.startswith(('Atrium | curved retaining wall','Water bed | low rim')):
            override(o,basin)
    for i,c in enumerate([(.562,.436,.265),(.845,.776,.603),(.933,.861,.723),(.476,.336,.227),(.265,.157,.064)]):
        b=bpy.data.materials['River stone '+str(i)].node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=(*c,1.)
        b.inputs['Roughness'].default_value=.33
        b.inputs['Coat Weight'].default_value=.241
        b.inputs['Coat Roughness'].default_value=.2

def trim():
    from math import cos,sin,radians
    from studio import rod,arc
    stop=mat('Rill20 | bronze joint',(.018,.013,.009),.33,.58)
    for k in range(1,179,14):
        a=radians(k)
        x,y=2.147*cos(a),18.5+2.147*sin(a)
        rod('Rill20 | stone joint',[(x,y,.097),(x,y,.619)],.0034,stop)
    bronze=mat('Rill20 | wet bead',(.434,.298,.138),.192,.747)
    rod('Rill20 | collector',[(x,y,.626)for x,y in arc(0,18.5,2.147,1,179,124)],.006,bronze)


def crushed():
    # A bright, much finer cap between the existing river stones.
    from studio import mesh
    from math import tau,sin,cos
    from random import Random
    rng=Random(18621);u=rng.uniform
    verts=[];faces=[];indices=[]
    for j in range(-68,69):
        for i in range(-60,61):
            x=.0358*(i+(j%2)*.5)+u(-.009,.009)
            y=.031*j+u(-.009,.009)
            if x*x+y*y>2.115**2 or max(abs(x),abs(y))<.433:continue
            scale=u(.014,.027)
            z=.076+u(-.014,.007)
            offset=u(0,tau)
            w=scale*u(.63,.97)
            k=len(verts);col=rng.choice((0,0,1,1,1,1,2,2,2,3,4))
            for h,t in enumerate((-.83,.34,.72)):
                for l in range(6):
                    a=offset+(l+.18*h)*tau/6
                    r=u(.856,1.127)*(1.,.911,.581)[h]
                    height=z+scale*t*u(.814,1.263)
                    # The lowest loop seats into the existing gravel backing.
                    verts.append((x+scale*r*cos(a),y+18.5+w*r*sin(a),height if h else .048))
                    if h:
                        f=k+(h-1)*6+l;b=k+(h-1)*6+(l+1)%6
                        faces.append((f,b,b+6,f+6));indices.append(col)
            faces.append(tuple(range(k+12,k+18)));indices.append(col)
            faces.append(tuple(range(k+5,k-1,-1)));indices.append(col)
    ob=mesh('Rill20 | polished chippings',verts,faces,smooth=True)
    for i in range(5):ob.data.materials.append(bpy.data.materials['River stone '+str(i)])
    ob.data.polygons.foreach_set('material_index',indices)


def currents(m):
    t=m.node_tree;n=t.nodes;link=t.links.new
    def node(name,x,y):
        nd=n.new('ShaderNode'+name);nd.location=(x,y)
        return nd
    # The curtain is a thin sheet. Most rays pass cleanly through it.
    # A fine rippled fraction scatters through oblique facets.
    b=n['Bump'];b.inputs['Distance'].default_value=.0046;b.inputs['Strength'].default_value=.238
    fine=n['Noise Texture.001']
    fine.inputs['Scale'].default_value=23.
    fine.inputs['Distortion'].default_value=.22
    ref=node('BsdfRefraction',380,-322)
    ref.inputs['Roughness'].default_value=.061
    ref.inputs['IOR'].default_value=1.176
    ref.inputs['Color'].default_value=(.791,.912,.95,1.)
    link(b.outputs[0],ref.inputs['Normal'])
    mix=node('MixShader',652,32)
    var=node('MapRange',66,-555)
    for i,f in enumerate([.474,.608,.013,.153],1):var.inputs[i].default_value=f
    link(n['Noise Texture'].outputs[0],var.inputs[0])
    link(var.outputs[0],mix.inputs[0]);link(n['Mix Shader'].outputs[0],mix.inputs[1]);link(ref.outputs[0],mix.inputs[2])
    out=n['Material Output'];out.location=(911,81)
    link(mix.outputs[0],out.inputs[0])
    # Deep blue-green along the eastern edge, reduced tint over the cantilevers.
    sep=node('SeparateXYZ',-975,-673)
    link(n['Geometry'].outputs[0],sep.inputs[0])
    edge=node('MapRange',-691,-781)
    for i,f in enumerate([-.359,1.824,0,1],1):edge.inputs[i].default_value=f
    link(sep.outputs['X'],edge.inputs[0])
    color=node('MixRGB',-415,-489)
    color.inputs[1].default_value=(.824,.928,.932,1.)
    color.inputs[2].default_value=(.484,.673,.756,1.)
    link(edge.outputs[0],color.inputs[0])
    link(color.outputs[0],n['Transparent BSDF'].inputs[0])


def glass():
    m=bpy.data.materials['Atrium | water film']
    t=m.node_tree
    n=t.nodes
    n['Vector Math'].inputs[1].default_value=(1.426,1.366,.392)
    tex=n['Noise Texture']
    tex.inputs['Distortion'].default_value=.624
    tex.inputs['Roughness'].default_value=.591
    tex.inputs['Scale'].default_value=4.02
    ramp=n['Color Ramp'].color_ramp
    ramp.elements[0].color=(.012,.033,.019,1.)
    ramp.elements[1].color=(.134,.25,.163,1.)
    b=n['Principled BSDF'].inputs
    b['Roughness'].default_value=.124
    b['Emission Strength'].default_value=.082
    b['Metallic'].default_value=.17
    for i,k in enumerate([.465,.746,.975,.53],1):
        n['Map Range'].inputs[i].default_value=k
    currents(m)
    sh=bpy.data.materials['Screen | highlights'].node_tree.nodes
    # Broken glints follow the existing rivulets inside the curved collector.
    t=bpy.data.materials['Screen | highlights'].node_tree
    pos=sh.new('ShaderNodeNewGeometry')
    pos.location=(-1190,510)
    scale=sh.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(2.751,2.564,.516)
    scale.location=(-969,511)
    tex=sh.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=2.57
    tex.inputs['Distortion'].default_value=.394
    tex.inputs['Detail'].default_value=3.3
    tex.location=(-738,512)
    strength=sh.new('ShaderNodeMapRange')
    strength.location=(-534,516)
    for j,num in enumerate([.499,.652,.994,.276],1):
        strength.inputs[j].default_value=num
    for a,c in [(pos.outputs[0],scale.inputs[0]),(scale.outputs[0],tex.inputs[0]),
                (tex.outputs[0],strength.inputs[0]),(strength.outputs[0],sh['Mix Shader'].inputs[0])]:
        t.links.new(a,c)
    sh['Principled BSDF'].inputs['Roughness'].default_value=.178
    sh['Principled BSDF'].inputs['Emission Color'].default_value=(.784,.916,.755,1.)
    bpy.data.materials['Rill | pale brass'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.174

def apply():
    s=bpy.context.scene
    group('63 / Atrium • glass and uplights')
    materials(s)
    glass()
    trim()
    crushed()
    lamp('wash',(-.38,21.087,.738),(-.45,22.904,1.087),23,1.813,.19,(1.,.858,.497))
    lamp('apron',(1.061,21.413,.845),(2.71,21.75,2.034),26,.63,.205,(.911,.967,.729))
    lamp('bed',(-.13,18.65,3.455),(.027,18.433,0),47,1.378,1.222,(1.,.861,.59))
    lamp('chute',(2.611,20.213,1.324),(3.63,20.821,2.079),17,.278,1.567,(.786,.897,.822))
    lamp('hinge',(1.016,21.391,1.338),(1.944,22.336,1.943),16,.231,1.38,(1.,.907,.652))
    lamp('stone glint',(-1.119,18.736,1.19),(-.026,18.628,.138),6,.508,.337,(1,.793,.511))
    lamp('sill',(1.352,19.285,.319),(.697,20.496,.38),6,1.233,.081,(.84,.934,.686))
    lamp('glimmer',(1.677,18.642,3.749),(1.742,19.865,.72),14,.226,.214,(.415,.887,.871))
    lamp('inner reveal',(-.832,20.924,1.219),(-1.287,22.444,.419),24,.976,.146,(1,.773,.37))
    lamp('art',(-5.725,22.433,3.02),(-5.178,22.77,1.442),7,1.61,.227,(1,.773,.344))
    lamp('wall',(-2.846,21.000,.791),(-2.57,22.684,1.548),5,.817,.123,(1,.732,.356))
    bpy.context.view_layer.update()

def night():
    s=bpy.context.scene
    for key,v in {
        'Loggia | uplight':2.,'Loggia | theatre wash':2.6,'Loggia | halo':1.1,'Loggia | water well':3.2,
        'Cove | amber grazing':2.6,'Evening | Rivulets':1.2,'Evening | Pebbles':4.4,'Turn | glow':3.,
        'Stair | wash.001':2.3,'Stair | wash.002':7.,'Short | wash':5.,'Loggia | lower glow':6.1,
        'Loggia | stair light':3.1,'Loggia | stair graze':5.,'Loggia | floor light':4.8,
        'Dusk | upper flight':.9,'Dusk | landing':3.5,'Rill | reflected light':1.5,
        'Evening | Landing':14.,'Descending | step wash':39.,'Hall | reflected wash':4.,
        'Rill20 | wash':24.,'Rill20 | apron':16.,'Rill20 | bed':24.,'Rill20 | wall':4.,
        'Rill20 | chute':4.,'Rill20 | hinge':32.,'Rill20 | stone glint':4.4,
        'Rill20 | sill':4.,'Rill20 | glimmer':7.8,'Rill20 | inner reveal':18.,'Rill20 | art':4.1,
        'Loggia | well':9.,'Evening | Prints':10.,'Loggia | step kicker':5.
        }.items():
        s.objects[key].data.energy=v
    n=bpy.data.materials['Atrium | water film'].node_tree.nodes
    n['Map Range'].inputs[3].default_value=.992
    n['Map Range'].inputs[4].default_value=.448
    b=n['Principled BSDF'].inputs
    b['Emission Strength'].default_value=.044
    b['Roughness'].default_value=.13
    n=bpy.data.materials['Screen | highlights'].node_tree.nodes
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.255
