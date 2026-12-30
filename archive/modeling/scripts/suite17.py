"""West suite daylight, calibrated to BEDROOM_CLEAR and EXT_BALCONY.
All positions in metres. The three study cameras can also be used before apply().
"""
from math import cos, sin, pi, exp
from mathutils import Vector
import bpy
import studio as st
from suite16 import finish, pillow, surface, block, roundel, rail, F, PREFIX

def cameras():
    st.group('81 / Suite • matching views')
    def view(n,eye,aim,f,reference,offset):
        cam=bpy.data.cameras.new(n)
        cam.sensor_width=36
        cam.sensor_fit='HORIZONTAL'
        cam.lens=f
        cam.clip_start=.03
        cam.clip_end=12000
        obj=st.link(bpy.data.objects.new(n,cam))
        obj.location=eye
        obj.rotation_euler=(Vector(aim)-obj.location).to_track_quat('-Z','Y').to_euler()
        obj['reference']=reference
        obj['preview_delta_ev']=offset
        return obj
    view('SUITE_17',(-25.28,27.77,6.179),(-25.738,17.77,5.855),34.7,'BEDROOM_CLEAR',-.411)
    view('BALCONY_17',(-28.77,-68.13,9.525),(-22.955,14.28,4.64),149.,'EXT_BALCONY',.0)
    view('FENESTRA_17',(-17.627,-72.,8.87),(-23.298,14.28,5.426),489.,'BEDROOM_GLASS',.0)
    bpy.context.view_layer.update()

def move(items,delta):
    for o in items:o.location+=Vector(delta)


def members(*prefixes):
    return [o for o in bpy.context.scene.objects if o.name.startswith(PREFIX)
            and o.name[len(PREFIX):].split('.')[0] in prefixes]


def remove(*names):
    for o in members(*names):bpy.data.objects.remove(o,do_unlink=True)


def bed():
    # Preserve the original footprint and shorten the deep row of upright
    # cushions, opening the sightline from the foot of the bed to the glazing.
    from mathutils import Matrix
    def remap(o,pivot,v):
        frame=Matrix.Translation(pivot)
        o.matrix_world=frame@Matrix.Diagonal((*v,1))@frame.inverted()@o.matrix_world
    for o in members('Veneered screen','Quarter cut panel','Back panel','Cornice','Padded head rail'):
        remap(o,(-22.52,24.12,F),(1,1,.625))
    for n in ['Platform','Spring mattress','Feather bed']:
        remap(bpy.context.scene.objects[PREFIX+n],(-24.32,24.12,F+.194),(.919,.913,.906))
    remove('Rear bolster','Accent cushion','Down pillow','Rolled piping')
    cotton=bpy.data.materials[PREFIX+'Cotton percale']
    linen=bpy.data.materials[PREFIX+'Washed flax']
    for k in [-1,1]:
        pillow('Rumpled bolster',-23.261,24.12+k*.674,.851,.929,1.379,.262,.237,k*.072,linen,cotton,1.01*k)
    pillow('Turned pillow',-23.534,24.849,.918,.69,.948,.246,.194,-.12,cotton,linen,2.73)
    # One folded pillow is left at the foot of the bed.
    pillow('Loose linen',-25.653,23.438,1.012,.708,.735,.209,.124,.29,linen,cotton,4.253)
    for name in ['Duvet','Folded foot blanket']:
        o=bpy.context.scene.objects[PREFIX+name]
        for v in o.data.vertices:
            x,y,z=v.co
            w=max(0,min(1,(z-F-.63)/.083))
            # Gathered cotton radiating from an asymmetric depression.
            p=x+24.33
            q=y-24.14
            folds=.009*sin(41*p-26*q+2*cos(14*p+9*q))+.008*sin(35*q-17*p+3*cos(6*p+2*q))
            folds+=.012*cos(48*p+10*q+5*cos(5*q-2*p))
            folds+=.016*cos(26*p+19*q+6*sin(6*p-5*q))
            folds-=.042*exp(-2*p*p-3*q*q)
            height=F+(.713 if name=='Duvet' else .820)
            v.co.z+=w*(folds*.46-.385*(z-height))
            v.co.z+=w*(.039*exp(-((q-.37*p+.073*sin(4*p)-.52)/.185)**2)
                +.025*exp(-((q+.47*p+.094*cos(7*q)+.52)/.091)**2)
                +.027*exp(-((q-.61*p+.086*cos(8*p)+.98)/.051)**2))
            if name.startswith('Folded'):
                # The thick wool folds over at an angle and recedes toward the chair.
                v.co.x+=w*.073*sin(6*q+8*p)
                v.co.y+=.136*exp(-((q+1.4)/.69)**2)
                v.co.z+=w*(.015+.017*sin(11*q+7*p+cos(2*q-8*p)))
        o.data.update()
    # The left bedside is in shadow. A bronze ice pail and draped fabric
    # replace the repeated second lamp, using the same stone nightstand.
    for n in ['Lamp foot','Lamp stem','Silk drum','Shade trim','Shade trim.001','Night light',
              'Folio','Leaves','Book cloth']:
        bpy.data.objects.remove(bpy.context.scene.objects[PREFIX+n],do_unlink=True)
    copper=finish('Ice pail',(.298,.163,.061),.16,.89)
    glass=finish('Bottle',(.013,.021,.011),.091,.33)
    silver=finish('Band',(.562,.506,.411),.154,.86)
    velvet=finish('Chamois',(.058,.014,.005),.65,grain=(11.,11.,4.),bump=.001,sheen=.11)
    def bottle(u,v):
        angle=u*2*pi
        r=.051-.036*max(0,min(1,(v-.47)*5.3))
        return -23.276+.108*v+r*cos(angle),22.277+r*sin(angle),.728+v*.414
    surface('Bottle glass',36,23,bottle,glass,.005)
    x,y=-23.284,22.28
    def pail(u,v):
        a=2*pi*u
        r=.093+.047*v
        return x+r*cos(a),y+r*sin(a),.67+.254*v
    surface('Copper pail',64,7,pail,copper,.004)
    for k in [0,.143,.984]:
        rail('Silver lip',[pail(j/64,k) for j in range(64)],.0045,silver,True)
    for k in [-1,1]:
        rail('Pail handle',[(x+k*.138+.014*k*cos(pi*j/16),y+.048*sin(pi*j/16),.893-.042*cos(pi*j/16)) for j in range(33)],.005,silver)
    def hang(u,v):
        t=min(1,max(0,(v-.29)/.388))
        q=.021*sin(28*u+1.4*v)+.008*sin(55*u)
        x=-22.52+(.205+q)*(2*t-1)
        z=1.17+.011*cos(u*13+v)+.005*sin(37*u+3*v)-max(0,.29-v)*1.48-max(0,v-.678)*1.66
        return x,22.129+.441*u+.016*cos(34*u),z
    surface('Fallen wrap',64,40,hang,velvet,.011)


def furniture():
    from mathutils import Matrix
    def around(items,pivot,turn):
        f=Matrix.Translation(pivot)
        for item in items:
            item.matrix_world=f@Matrix.Rotation(turn,4,'Z')@f.inverted()@item.matrix_world
    move(members('Chair runner','Back rail','Bent arm rail','Leather grip','Seat support','Sling',
            'Seat pad','Back cushion','Top stitch'),(-.398,-.327,0))
    move(members('Footstool leg','Ottoman frame','Leather ottoman','Ottoman welt'),(-.444,-.22,0))
    move(members('Stone table foot','Fluted table','Flute','Stone table rim','Stone table',
            'Vase','Poppy stem','Poppy','Seed head'),(-.624,-.092,0))
    move(members('Lamp base','Standard','Neck','Silk shade','Gimp','Shade diffuser','Standard spill'),(-.351,-.59,0))
    group=members('Survey tripod','Tripod upper','Brace','Rubber foot','Tripod spider','Azimuth',
            'Altazimuth fork','Pivot','Pivot accent','Optical housing')
    around(group,(-29.14,18.27,F+1.49),1.71)
    move(group,(.019,.072,0))
    move(members('Smoked return','Mirror','Ledge','Trestle','Trestle stay','Atlas',
                 'Desk light foot','Desk light arm','Desk light hood','Desk light lens','Desk wash'),(.416,0,0))
    m=bpy.data.materials[PREFIX+'Smoked mirror']
    n=m.node_tree.nodes['Principled BSDF']
    n.inputs['Roughness'].default_value=.043
    n.inputs['Metallic'].default_value=.974
    n.inputs['Base Color'].default_value=(.214,.24,.241,1)
    m=bpy.data.materials[PREFIX+'Saddle leather']
    for q in m.node_tree.nodes['Color Ramp'].color_ramp.elements:
        q.color=(*[a*.242 for a in q.color[:3]],1)
    for n in ['Umber wool','Woven border']:
        m=bpy.data.materials[PREFIX+n]
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Sheen Weight'].default_value=.043
        if m.node_tree.nodes.get('Color Ramp'):
            for q in m.node_tree.nodes['Color Ramp'].color_ramp.elements:
                q.color=(*[a*.224 for a in q.color[:3]],1)
        else:bs.inputs['Base Color'].default_value=(.061,.027,.012,1.)


def daylight():
    s=bpy.context.scene
    s.objects['Suite'].data.energy=12.
    s.objects[PREFIX+'Morning bounce'].data.energy=0.
    s.objects[PREFIX+'Standard spill'].data.energy=2.5
    remove('Gathered voile','Voile hem','Voile track')
    pane=s.objects['Upper ribbon.Panes']
    coat=pane.active_material.copy()
    coat.name=PREFIX+'Daylight selective'
    panel=coat.node_tree
    bs=panel.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.087
    bs.inputs['Metallic'].default_value=.138
    panel.nodes['Math'].inputs[1].default_value=.631
    panel.nodes['Math'].inputs[2].default_value=.102
    pane.data.materials[0]=coat
    # Light at the circular relief balances the strong view out to sea.
    wall=st.area(PREFIX+'Woven wash',(-26.48,26.96,7.835),(-25.7,28.42,6.30),108,1.76,1.46,(1,.88,.761))
    wall.visible_glossy=False
    # Open daylight at the glazing, grazing the edge of the white duvet.
    source=st.area(PREFIX+'Low west window',(-30.11,17.49,7.95),(-24.25,24.709,5.40),122,1.28,.57,(1,.827,.589))
    source.visible_glossy=False
    source.visible_transmission=False


def apply():
    st.group('46a / Morning • upper suite')
    bed()
    furniture()
    daylight()
    glazing()
    accents()
    bpy.context.view_layer.update()


def glazing():
    # Thin clear laminated joints and the darkened western end of the ribbon.
    s=bpy.context.scene
    sheet=s.objects['Upper ribbon.Panes']
    line=[v.co for v in sheet.data.vertices[:21]]
    trim=finish('Light bronze',(.53,.471,.351),.29,.628)
    black=finish('Narrow edge',(.026,.019,.015),.422,.356)
    for k in [13,14,15,17,18,19]:
        v=line[k]
        rail('Joint',[(v.x,v.y,.023),(v.x,v.y,3.565)],.0068,trim)
    panel=st.mat(PREFIX+'Tint',(.014,.028,.04),.086,.326,transparent=.154)
    st.strip(PREFIX+'Solar return',[(-21.994,16.594),(-20.246,16.625)],F,F+3.60,panel)
    for x,y in [(-21.994,16.594),(-20.246,16.625)]:
        rail('Solar stop',[(x,y,0),(x,y,3.6)],.015,black)
    # Balcony posts touch the cap at the existing curve stations.
    cap=s.objects['Bedroom balcony.Cap']
    path=[cap.matrix_world@p.co.xyz for p in cap.data.splines[0].points]
    for idx,u in enumerate(path):
        if not -32.1<u.x<-18.1 or idx%3!=0:continue
        x,y,z=u
        block('Cap stay',(x,y,(z-5.315)*.5+5.315-F),(.033,.036,z-5.315),trim,.005)
        roundel('Cap fastener',x,y,5.322-F,.027,.016,trim)
    # Local translucent scene controls, inset in the glass above the horizon.
    # Original geometric indicators only. No texture or reference-frame decals.
    cyan=finish('Reading',(.088,.512,.604),.294,.13,glow=2.18)
    faint=st.mat(PREFIX+'Touch field',(.006,.061,.088),.226,.287,transparent=.814)
    def at(x,z,depth=.009):
        for a,b in zip(line,line[1:]):
            if a.x<=x<=b.x:
                return (x,a.y+(x-a.x)/(b.x-a.x)*(b.y-a.y)+depth,z)
        raise ValueError(x)
    for x,w in [(-23.471,1.29),(-25.746,.872),(-24.723,.616)]:
        h=1.156 if w>.7 else .877
        H=.255 if w>1 else .366
        pts=[at(u,h+v) for u,v in [(x,0),(x-w,0),(x-w,H),(x,H)]]
        form=[(p[0],p[1],p[2]+F) for p in pts]
        st.mesh(PREFIX+'Instrument panel',form,[(0,1,2,3)],faint)
        rail('Etched panel',pts,.002,cyan,True)
        for i in range(5):
            y=h+H*(.161+i*.151)
            u=x-w*(.148 if w>.7 else .062)
            end=u-w*(.533+.23*sin(1.13*i+x))
            rail('Gauge',[at(u,y),at(end,y)],.0031,cyan)
    for j in range(4):
        for i in range(5):
            rail('Instrument dot',[at(-23.911-i*.201+.037*cos(t*pi/12),.823+j*.064+.018*sin(t*pi/12))for t in range(24)],.0028,cyan,True)


def accents():
    # Window-side streak of sunlight, constrained by the door reveal.
    sun=st.area(PREFIX+'Morning shaft',(-26.735,16.936,7.739),(-26.827,21.37,4.749),
                284.,.237,.192,(1.,.913,.761))
    sun.data.spread=1.18
    sun.visible_glossy=False
    sun.visible_transmission=False
    cove=st.area(PREFIX+'Bedside daylight',(-23.751,16.82,7.914),(-23.812,23.58,5.352),
                 72.,.689,.269,(1.,.857,.738))
    cove.data.spread=.50
    cove.visible_glossy=False
    cove.visible_transmission=False
    # High-sheen cap over the continuous suite rail.
    bronze=finish('Pale trim',(.658,.533,.368),.197,.79)
    cap=bpy.context.scene.objects['Bedroom balcony.Cap']
    path=[cap.matrix_world@p.co.xyz for p in cap.data.splines[0].points]
    rail('Polished crown',[(p.x,p.y,p.z-F+.018) for p in path if -34.5<p.x<-18.1],.022,bronze)
    # Additional glass shoulder across the end of the bay.
    paint=finish('Panel face',(.174,.139,.096),.57,grain=(26.,26.,1.09),bump=.00038)
    block('Jamb',(-20.25,16.669,1.795),(.116,.132,3.593),paint,.005)
    block('Tint recess',(-21.14,16.677,3.597),(1.86,.288,.157),paint,.005)
    curtain=finish('Darkening slat',(.056,.029,.023),.68,grain=(27.,36.,.92))
    block('Left wall trim',(-20.31,16.67,1.799),(.045,.17,3.596),curtain,.004)
