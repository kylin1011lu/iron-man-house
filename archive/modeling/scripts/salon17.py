"""F004, LIVING_ALCOVE, LIVING_REVERSE and LIVING_PIANO study.

The aperture in the F004 set falls west of the actual exterior cylinder in
this floor plan. Use a recessed round diffuser in an independent suspended
lining. Neither roof shell nor existing daylight shafts are cut or moved.
"""
import bpy
from math import sin, cos, pi, tau
from mathutils import Vector
from random import Random
from studio import group,link,mat,mesh,rod,box,strip,slab,disk,area,spline
from living16 import finish,coated
from lounge import _Kit

def cameras():
    s=bpy.context.scene
    group('47c / Salon • detail cameras')
    for name,location,aim,lens,ev in [
        ('ALCOVE_17',(-2.58,6.87,1.008),(-7.13,8.28,1.117),25.2,.25),
        ('PIANO_17',(-1.36,8.32,1.141),(4.26,7.013,1.331),24.75,.12)]:
        if name in s.objects:continue
        cam=link(bpy.data.objects.new(name,bpy.data.cameras.new(name)))
        cam.location=location
        cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        cam.data.clip_start=.022
        cam.data.clip_end=12000
        cam['preview_delta_ev']=ev
    bpy.context.view_layer.update()

def wash(label,at,to,w,a,b,color=(1,.827,.603)):
    o=area('Salon17 | '+label,at,to,w,a,b,color)
    o.visible_glossy=False
    o.visible_transmission=False
    return o

def ceiling(s,p,k):
    shell=s.objects['Roof | continuous sweep']
    # Go upwards from the room to trace the existing underside in world space.
    def skin(x,y):
        ok,q,n,_=shell.ray_cast((x,y,2.1),(0,0,1),distance=3.25)
        if not ok or n.z>-.60:return None
        return q.z
    # Tapered recess below the original shell. Curved sheet sectors fill
    # the space between its outer lip and the window and gallery edges.
    cx,cy=-3.059,7.517
    r=1.299
    def rim(t,d=r):
        return cx+d*cos(t),cy+d*sin(t)
    def depth(t,d=r):
        a,b=rim(t,d)
        hit=skin(a,b)
        assert hit is not None,(a,b,'out of roof')
        return hit
    count=176
    angles=[i*tau/count for i in range(count)]
    def rail(rings):
        return [[(*rim(t,r+w),depth(t)-h) for w,h in rings] for t in angles]
    k.skin('Reveal.Bronze',p['copper'],rail([(-.018,.216),(-.012,.018),(.013,.016),(.013,.224)]),
           closed=True,smooth=True,bevel=.003)
    k.skin('Reveal.Lip',p['seam'],rail([(-.029,.226),(-.029,.213),(.037,.213),(.037,.228)]),
           closed=True,smooth=True,bevel=.0024)
    k.skin('Reveal.Shadow',p['seam'],rail([(-.238,.067),(-.238,.016),(.002,.013),(.002,.047)]),
           closed=True,smooth=True)
    k.skin('Reveal.Collar',p['brass'],rail([(-.27,.074),(-.27,.062),(-.221,.055),(-.221,.067)]),
           closed=True,smooth=True)
    # The diffuser is a tessellated, non-flat disk, with a dark central mullion.
    verts=[(cx,cy,depth(0,0)-.039)]
    faces=[]
    for j in range(1,15):
        radius=(r-.234)*j/14
        for i,t in enumerate(angles):
            a=1+(j-1)*count+i
            b=1+(j-1)*count+(i+1)%count
            verts.append((*rim(t,radius),depth(t,radius)-.039))
            faces.append((0,b,a) if j==1 else (a-count,b-count,b,a))
    shade=mesh('Salon17 | Opal diffuser',verts,faces,p['opal'],smooth=True)
    shade['purpose']='Independent internal lighting, original exterior openings unchanged.'
    shade.modifiers.new('Matte glass','SOLIDIFY').thickness=.009
    for angle in [.346,.346+pi]:
        line=[]
        for j in range(25):
            d=(r-.248)*j/24
            line.append((*rim(angle,d),depth(angle,d)-.051))
        rod('Salon17 | Lens division',line,.016,p['seam'])
    for i in range(12):
        t=tau*i/12
        rod('Salon17 | Fold',[(*rim(t,r-.018),depth(t)-d) for d in (.04,.217)],.009,p['seam'])
    # Translucent wall-side cove return. Its trim continues into the
    # distinct termination of the old gallery fascia.
    sections=[]
    rim_grid=23
    for t in angles:
        lo,hi=r+.014,7.15
        for _ in range(11):
            m=(lo+hi)*.5
            x,y=rim(t,m)
            # Keep the perimeter of both daylight wells entirely free.
            if (y<2.187+.021*(x-1.)**2 or x< -6.84+.278*(y-7.8) or
                y>11.93 or x>-.076 or (x-1.1)**2+(y-8.6)**2<2.996**2 or skin(x,y) is None):
                hi=m
            else:lo=m
        outer=max(lo,r+.052)
        line=[]
        for i in range(rim_grid+1):
            u=i/rim_grid
            d=(r+.008)*(1-u)+outer*u
            x,y=rim(t,d)
            line.append((x,y,depth(t,d)-.224*(1-u)**2-.046*u-.108*u*(1-u)))
        sections.append(line)
    verts=[v for row in sections for v in row]
    faces=[]
    for i in range(count):
        for j in range(rim_grid):
            a=i*(rim_grid+1)+j
            b=((i+1)%count)*(rim_grid+1)+j
            faces.append((a,b,b+1,a+1))
    sheet=mesh('Salon17 | Canopy lining',verts,faces,p['lining'],smooth=True)
    mod=sheet.modifiers.new('Cove build-up','SOLIDIFY')
    mod.thickness=.026
    mod.offset=-1
    for i in (5,40,72,104,140):
        rod('Salon17 | Radial join',sections[i],.008,p['seam'])
    rod('Salon17 | Soffit ribbon',[x[-1] for x in sections],.017,p['copper'],True)
    # The original white interior fascia was obscured by the dark end grain.
    fascia=s.objects['Gallery fascia']
    original=list(fascia.data.vertices)[:len(fascia.data.vertices)//2]
    path=[v.co.xy.copy() for v in original]
    lines=[]
    for i,q in enumerate(path):
        a,b=path[max(0,i-1)],path[min(len(path)-1,i+1)]
        d=(b-a).normalized()
        e=Vector((d.y,-d.x))
        x,y=q
        if y>14.55:break
        lo=2.578+.030*(y-6)+.0051*(y-6)**2
        hi=min(lo+.576,skin(x,y) or 3.24)
        lines.append([(*(q+e*w),z) for w,z in [(-.325,lo),(.214,lo),(.214,hi),(-.325,hi)]])
    k.skin('Gallery.White fascia',p['plaster'],lines,smooth=True,bevel=.015)
    for i in [0,2]:
        rod('Salon17 | Gallery rim',[line[i] for line in lines],.008,p['brass'])
    soffit=s.objects['Soffit | west return']
    soffit.data.materials[0]=p['lining']
    # Seat the previous soffit edge inside the deeper curved cove.
    for v in soffit.data.vertices:
        x,y,z=v.co
        if -7.62<x and 5.99<y<14.60:
            v.co.x-=.209
    soffit.data.update()
    wash('Overhead',(-2.84,7.56,3.38),(-2.81,7.38,.39),58,1.9,1.9,(1,.886,.73))
    wash('Ceiling bounce',(-2.96,3.34,2.71),(-2.86,6.07,3.81),290,5.5,1.5,(1,.902,.8))
    wash('Cove light',(-5.35,7.92,2.29),(-6.65,8.03,2.79),67,3.7,.46,(1,.848,.664))

def art_wall(s,p,k):
    # Open the non-structural ash partition onto a return with an inset
    # cabinet. The original cove and canopy are carried by their own fascia.
    wall=s.objects['West gallery wall']
    path=[v.co.copy() for v in wall.data.vertices]
    base,top=path[:len(path)//2],path[len(path)//2:]
    for o in list(s.objects):
        if o.name.startswith('Salon | panel reveal'):
            pos=o.data.splines[0].points[0].co
            if pos.x<0 and 9.69<pos.y<12.53:bpy.data.objects.remove(o,do_unlink=True)
    for obj in (wall,s.objects['Salon | bronze skirting']):
        bpy.data.objects.remove(obj,do_unlink=True)
    left=[i for i,v in enumerate(base) if v.y<=9.69]
    right=[i for i,v in enumerate(base) if v.y>=12.53]
    for j,idx in enumerate((left,right)):
        xy=[base[i].xy for i in idx]
        heights={round(top[i].y,4):top[i].z for i in idx}
        strip('West gallery wall' if not j else 'Salon17 | West reveal',xy,0.,
              lambda x,y:heights[round(y,4)],p['panels'],.37,.022)
        strip('Salon17 | Bronze skirting',xy,.004,.048,p['seam'],.379,.003)
    # Oblique dark return with framed hammered metal relief.
    art=k.obj('Gallery alcove',None,(-9.461,9.552,0),(0,0,.26))
    k.box('Alcove.Back',p['dark'],(-.080,0,1.545),(.168,3.273,3.09),.008,parent=art)
    k.box('Alcove.Reveal',p['dark'],(.78,-.828,1.531),(1.662,.142,3.06),.013,parent=art)
    k.box('Alcove.Top',p['dark'],(.732,.241,2.863),(1.945,3.0,.221),.015,parent=art)
    k.box('Alcove.Recess',p['seam'],(.021,.081,1.574),(.051,1.16,1.377),.012,parent=art)
    k.box('Alcove.Rail',p['brass'],(.049,.081,1.574),(.029,1.094,1.325),.012,parent=art)
    k.box('Alcove.Ground',p['dark'],(.066,.081,1.574),(.016,1.026,1.241),.002,parent=art)
    for i in range(11):
        d=.142+i*.027
        pts=[]
        for j in range(96):
            t=tau*j/96
            r=d*(1+.088*cos(6*t+.195*i))
            pts.append((.084+.007*cos(4*t+i),.081+r*cos(t),1.574+1.22*r*sin(t)))
        k.curve('Alcove.Orbit',p['copper'] if i%2 else p['brass'],pts,.0051,True,parent=art)
    k.box('Alcove.Console',p['dark'],(.175,.096,.544),(.337,1.601,.903),.021,parent=art)
    k.box('Alcove.Return lip',p['brass'],(.186,.096,.876),(.356,1.627,.012),.002,parent=art)
    for y in (9.821,10.753,11.387):
        disk('Salon17 | Cabinet pin light',-8.53,y,2.737,.064,.032,p['dark'],.003)
        disk('Salon17 | Cabinet lens',-8.53,y,2.729,.043,.014,p['pin'],.002)
    wash('Alcove art',(-8.524,9.943,2.653),(-9.44,9.679,1.523),6,.16,.16)
    # Move the framed study and the instruments onto the remaining panel.
    for label in ('Living room artwork','Salon16.Tide chart'):
        o=s.objects[label]
        o.location.y-=.419
        o.location.z-=.216
        o.scale.y*=.827
        o.scale.z*=.819
    for j,name in enumerate(('Salon16.Instrument','Salon16.Instrument.001')):
        o=s.objects[name]
        o.location=(-7.415+.041*j,8.991+.448*j,.003)
        o.rotation_euler.z=.474+.221*j
        o.scale=(1.08,1.11,1.09)
    s.objects['Salon | canvas wash'].location.y-=.431
    # Move the partially buried boulders in full stony clusters.
    stones=s.objects['Glacial boulders']
    for i,v in enumerate(stones.data.vertices):
        x,y,z=v.co
        if i<54:v.co=(-7.31+.962*(x+7.95),6.555+.851*(y-9.38),z*1.63)
        elif 54<=i<108:v.co=(2.1+1.08*(x-2.18),9.459+.83*(y-9.64),z*1.08)
        elif 108<=i<162:v.co=(1.846+.89*(x-2.18),5.775+.831*(y-3.92),z*.96)
    stones.data.update()
    # Fluted plaster, narrow wells of concealed light and the deep
    # bronze vessel at the far end of the return in LIVING_MEDIA.
    turn=s.objects['West partition']
    points=list(turn.data.vertices)
    groove=points[:len(points)//2]
    for a,b in zip(groove,groove[1:]):
        if b.co.y<11.86 or b.co.y>15.07:continue
        x,y=(a.co.xy+b.co.xy)*.5
        tangent=(b.co-a.co).xy.normalized()
        normal=Vector((tangent.y,-tangent.x))
        q=Vector((x,y))+normal*.145
        strip('Salon17 | Passage light', [q-tangent*.048,q+tangent*.048],.269,2.754,p['pin'],.04,.008)
        for side in (-1,1):
            e=q+tangent*side*.074
            strip('Salon17 | Plaster fin',[e-normal*.075,e+normal*.064],.013,2.965,p['panels'],.061,.0075)
    o=s.objects['Salon relief']
    o.data.materials[0]=p['dark']
    base=k.obj('Urn',None,(-8.984,14.562,0.))
    k.lathe('Urn.Plinth',p['plaster'],(0,0,0),
            [(.364,.0),(.364,.28),(.337,.312),(.283,.312)],64,parent=base)
    k.lathe('Urn.Vessel',p['copper'],(0,0,.311),
            [(.186,0),(.236,.045),(.221,.147),(.177,.255),(.223,.635),
            (.259,1.067),(.302,1.309),(.352,1.379),(.379,1.401),(.379,1.437),
            (.328,1.437),(.289,1.393),(.231,1.131),(.137,.476),(.094,.241)],80,parent=base)
    for j in range(15):
        z=.484+j*.068
        r=.211+(z-.484)*.089
        k.curve('Urn.Cord',p['brass'],[(r*cos(tau*i/80),r*sin(tau*i/80),z+.006*sin(tau*i/10)) for i in range(80)],.0053,True,parent=base)
    wash('Vessel',(-8.36,14.28,2.715),(-8.91,14.53,1.),22,.185,.185)
    bpy.context.view_layer.update()

def furnishings(s,p,k):
    # Leather and printed hide read as darker masses against the seaward light.
    for o in bpy.data.collections['Lounge.Furnishings'].objects:
        if o.name.startswith(('Lounge.Sofa.Seat','Lounge.Sofa.Back')):
            o.data.materials[0]=p['suede']
        if o.name.startswith('Lounge.Sofa.Throw'):
            if 'saddle' in o.active_material.name:o.data.materials[0]=p['ivory']
        if o.name.startswith('Lounge.Rug.Hide'):o.data.materials[0]=p['hide']
    s.objects['Lounge.Coffee.Origin'].location.y+=.465
    s.objects['Lounge.Coffee.Topiary'].data.materials[0]=p['leaf']
    s.objects['Lounge.Coffee.Bowl'].data.materials[0]=p['ebony']
    panels=[]
    for o in s.objects:
        if o.name.startswith('Salon | amber paving'):
            if o.active_material not in panels:panels.append(o.active_material)
            bs=o.active_material.node_tree.nodes['Principled BSDF']
            bs.inputs['Roughness'].default_value=.218
            bs.inputs['Coat Weight'].default_value=.44
            bs.inputs['Coat Roughness'].default_value=.134
    # Carry the stone flooring to the lobby side of the brass inlay.
    rear=lambda x:12.78-.019*(x+1)**2
    for i in range(13):
        a=-8.32+i*18.94/13+.00135
        b=a+18.94/13-.0027
        for j in range(2):
            def edge(x,t):return rear(x)*(1-t)+14.52*t
            slab('Salon17 | Entrance paving',[(a,edge(a,j/2)+.0014),(b,edge(b,j/2)+.0014),
                 (b,edge(b,(j+1)/2)-.0014),(a,edge(a,(j+1)/2)-.0014)],-.001,.003,panels[(i+j)%len(panels)],.0006)
    # Replace oversaturated under-camera fill with light returning from the glazing.
    s.objects['Bounce'].data.energy=74
    wash('Window gradient',(-4.45,3.02,2.07),(-7.068,8.222,1.484),247,4.9,2.29,(1,.91,.782))

def music(s,p,k):
    # Flame emission now varies through its transparent edge and height.
    for name,hot,cold,strength in [('Salon | flame heart',(1,.598,.134),(1,.115,.002),2.54),
                                   ('Salon | amber tip',(1,.198,.012),(.538,.018,.001),1.72)]:
        tree=bpy.data.materials[name].node_tree
        bs=tree.nodes['Principled BSDF']
        mix=next(n for n in tree.nodes if n.type=='MIX_SHADER')
        def new(t,x,y):
            nd=tree.nodes.new('ShaderNode'+t)
            nd.location=x,y
            return nd
        tex=new('TexCoord',-1570,400)
        sep=new('SeparateXYZ',-1310,451)
        connect=tree.links.new
        connect(tex.outputs['Generated'],sep.inputs[0])
        col=new('ValToRGB',-1107,240)
        for e,t,c in zip(col.color_ramp.elements,(.1,.86),(hot,cold)):
            e.position=t;e.color=(*c,1)
        connect(sep.outputs['Z'],col.inputs[0])
        connect(col.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=strength
        bs.inputs['Base Color'].default_value=(.008,.003,.001,1)
        grain=new('TexNoise',-1320,-116)
        grain.inputs['Scale'].default_value=22.
        grain.inputs['Detail'].default_value=2.73
        connect(tex.outputs['Object'],grain.inputs[0])
        add=new('Math',-1020,-98);add.operation='MULTIPLY_ADD'
        add.inputs[1].default_value=.75
        connect(grain.outputs[0],add.inputs[0]);connect(sep.outputs['Z'],add.inputs[2])
        alpha=new('MapRange',-733,-49)
        for i,v in enumerate((.28,1.29,.05 if 'heart' in name else .52,.974),1):
            alpha.inputs[i].default_value=v
        connect(add.outputs[0],alpha.inputs[0]);connect(alpha.outputs[0],mix.inputs[0])
    # Raked charcoal and glowing fragments beneath the logs.
    h=s.objects['Salon16.Hearth']
    rng=Random(729)
    cinder=bpy.data.materials['Salon | ember']
    cinder.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.16
    pieces=[]
    for j in range(89):
        x=rng.uniform(-.666,-.48);y=rng.uniform(-.78,.78)
        pieces.append(((x,y,.742),(rng.uniform(.021,.053),rng.uniform(.014,.048),rng.uniform(.009,.045))))
    k.boxes('Hearth.Cinders',cinder,pieces,.004,parent=h)
    # A louvred return behind the piano helps read its silhouette.
    for j in range(7):
        box('Salon17 | Music wing', (9.732,6.391+.304*j,2.077),(.135,.251,3.87),p['panels'],.012,-.224)
    box('Salon17 | Wing lighting',(9.779,7.261,2.023),(.156,2.113,3.866),p['dark'],.019)
    for y in (6.214,8.377):
        box('Salon17 | Wing lamps',(9.677,y,2.067),(.09,.05,3.65),p['pin'],.018)
    # Refine the glazed shelves and the pool of light behind each bottle.
    for o in s.objects:
        if o.name.startswith('Salon16.Bar.Mirror'):
            n=o.active_material.node_tree.nodes['Principled BSDF']
            n.inputs['Emission Color'].default_value=(.175,.393,.236,1.)
            n.inputs['Emission Strength'].default_value=.208
    stage=s.objects['Piano.Origin']
    stage.scale=(1.103,1.103,1.103)
    stage.rotation_euler.z=-2.428
    wash('Cabinet edge',(3.91,10.11,2.613),(4.15,10.312,1.54),12,1.23,.062,(.681,.982,.867))

def apply():
    s=bpy.context.scene
    group('47b / Salon • cabinet and lining')
    k=_Kit('Salon17')
    p={'seam':mat('Salon17 | Dark bronze',(.041,.021,.012),.31,.62),
       'copper':coated(mat('Salon17 | Burnished return',(.289,.099,.035),.29,.55),.18),
       'brass':bpy.data.materials['Salon | champagne'],
       'opal':mat('Salon17 | Satin opal',(.855,.877,.828),.4,glow=1.33),
       'pin':mat('Salon17 | Opal dots',(1,.679,.306),.4,glow=2.7),
       'plaster':mat('Salon17 | White plaster',(.807,.749,.63),.417),
       'lining':coated(finish('Pearwood liner',(.39,.261,.147),(.627,.521,.341),(1.2,29,3.5),.36,.0001),.24,.206),
       'panels':finish('Ivory ash',(.48,.41,.305),(.76,.677,.55),(15,11,1.12),.43,.0004),
       'dark':finish('Smoked oak',(.016,.008,.002),(.047,.022,.015),(21,25,2),.313,.0002),
       'suede':finish('Tobacco nubuck',(.046,.036,.021),(.115,.077,.034),(6,7,2),.701,.00054),
       'hide':finish('Ash hide',(.075,.042,.02),(.285,.214,.128),(3.3,3,1.4),.781,.0014,distortion=1.94),
       'ivory':bpy.data.materials['Salon | Linen / ecru'],
       'ebony':bpy.data.materials['Salon | black lacquer'],
       'leaf':finish('Moss',(.018,.043,.006),(.086,.167,.028),(15,15,13),.71,.0024)}
    ceiling(s,p,k)
    art_wall(s,p,k)
    furnishings(s,p,k)
    music(s,p,k)
    bpy.context.view_layer.update()
