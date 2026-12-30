"""The music room as seen from the salon. Positions in metres.
The four stage risers are separate from both flights of the atrium stair.
"""
from math import pi
import bpy
from mathutils import Vector
from studio import group,box,slab,strip,spline,rod,mat,link,cut,bevel
from living16 import finish,coated
from court18 import light

def camera():
    group('60a / Salon • reverse')
    key='SALON_19'
    c=link(bpy.data.objects.new(key,bpy.data.cameras.new(key)))
    c.location=(-6.218,10.81,1.641)
    c.rotation_euler=(pi/2+.107,0,.247-pi/2)
    c.data.lens=14.652
    c.data.clip_start=.022
    c.data.clip_end=12000
    c['reference']='LIVING_REVERSE'
    bpy.context.view_layer.update()

def materials():
    d=bpy.data.materials
    return dict(wet=coated(finish('Smoked oak stage',(.021,.011,.007),(.058,.039,.023),(1.2,26,1),.224,.00025),.72,.136),
        dark=d['Court | dark patina'],gold=d['Court | spun brass'],
        pier=finish('Misted limestone',(.314,.248,.177),(.59,.501,.381),(21,19,.39),.436,.0014),
        travertine=finish('Terrace travertine',(.211,.15,.083),(.408,.295,.163),(2.3,2.5,15),.439,.0013),
        timber=d['Salon | Rift bronze oak'],ivory=d['Salon | Court alabaster'],
        bone=mat('Music | pale onyx',(.766,.687,.506),.33,glow=.24))

def terrace(s,p):
    group('60b / Salon • swept steps')
    # Conceal old nosings and steps together, including the original stage finish.
    for o in s.objects:
        if o.name.startswith(('Music platform ','Music | lacquered stage','Music | nosing','Music | inset reveal')):
            o.hide_render=o.hide_viewport=True
    # A broad arc in plan, curling towards the fireplace. The far edge is
    # continuous under the bar. The two shoulders close against the jambs.
    def outline(t):
        return spline([(3.59,5.299),(2.514-.19*t,5.383),(1.814-.642*t,6.048),
            (1.434-.893*t,6.85),(1.248-.889*t,8.172),(1.331-1.031*t,9.574),
            (1.684-.943*t,10.805),(2.272-.836*t,11.83),(2.898-.698*t,12.509),
            (3.666-.287*t,12.786+.012*t),(4.586,12.801+.025*t),(6.336,12.227),
            (7.766,11.19),(9.319,9.658),(9.436,5.965),(9.038,4.186),(7.346,4.537),
            (5.016,5.12)],12)
    # Notch each riser to the fireplace rather than building through the plinth.
    hearth=s.objects['Salon16.Hearth']
    hearth.location.y+=.243
    hearth.rotation_euler.z=-.435
    def rim(name,path,low,high,m,radius):
        ob=slab(name,path,low,high,m)
        centre=hearth.matrix_world@Vector((-.142,0,.388))
        cut(ob,box('Stone pocket',centre,(1.665,2.35,1.16),None,rot=hearth.rotation_euler.z))
        bevel(ob,radius)
    bpy.context.view_layer.update()
    for i in range(4):
        h=.158*(i+1)
        t=(3-i)/3
        path=outline(t)
        rim('Rostra | step %d'%(i+1),path,h-.158 if i else .0031,h,p['travertine'],.011)
        # Dark pencil relief and fine flush brass line each follow the same riser.
        strip('Rostra | inset',path[24:109],h-.041,h-.034,p['dark'],.002)
        rod('Rostra | binding',[(*q,h-.013) for q in path[24:109]],.0028,p['gold'])
    rim('Rostra | oak deck',outline(-.011),.632,.638,p['wet'],.002)
    grand=s.objects['Piano.Origin']
    grand.location=(4.744,8.362,.638)
    grand.rotation_euler.z=-2.498
    # Reset two stones to the ends of the broad stair.
    ob=s.objects['Glacial boulders']
    for lo,x,y,kx,ky,kz in [(54,1.786,12.645,1.12,.753,.731),(108,.866,5.786,.899,.807,.918)]:
        vs=ob.data.vertices[lo:lo+54]
        mx,my=[sum(a)/len(a) for a in zip(*(v.co.xy for v in vs))]
        for v in vs:
            a,b,z=v.co
            v.co=(x+(a-mx)*kx,y+(b-my)*ky,z*kz)
    ob.data.update()
    pier=s.objects['Alcove pier.001']
    pier.location.y-=.64
    for v in pier.data.vertices:
        v.co.z=max(v.co.z,.638)
    pier.data.update()
    s.objects['Lounge.Rug.Hide'].location.x-=.335
    # End the brass inlay just before it reaches the stage apron.
    lip=s.objects['Salon | brass threshold']
    points=lip.data.splines[0].points
    path=[tuple(v.co.xyz)for v in points if v.co.x<1.6]
    rod('Rostra | brass threshold',path+[(1.60,12.653,.0013)],.004,lip.active_material)
    lip.hide_render=lip.hide_viewport=True
    for o in s.objects:
        if o.name.startswith('Salon | firelight'):o.location.y+=.243
    light('step spread',(-.373,10.628,2.726),(1.05,9.27,.3),43,1.58,.473,(1,.853,.584))
    light('step end',(.939,13.09,1.61),(1.78,12.34,.203),14,.67,.43)

def wall(s,p):
    group('60c / Salon • stone return')
    # Retire the original return, its shadow joints and base, preserving the
    # painted wall at the other end of the room.
    for o in s.objects:
        if o.name=='Gallery return' or (o.name.startswith('Salon | panel reveal') and o.data.splines[0].points[0].co.x>0) or (
            o.name.startswith('Salon | bronze skirting') and o.data.vertices[0].co.x>0):
            o.hide_render=o.hide_viewport=True
    a=spline([(3.763,15.116),(3.418,14.677),(3.208,13.95),(3.289,13.365),
              (3.733,13.073),(4.557,13.061),(5.74,12.946),(7.975,11.91),
              (10.299,10.416),(10.678,8.104),(10.498,5.794)],11,False)
    strip('Return | east sweep',a,.005,lambda x,y:3.55 if x<7.59 else 3.892,p['pier'],.187,.015)
    strip('Return | skirting',a,.004,.043,p['dark'],.197,.004)
    for i in range(4,52,6):
        v=Vector(a[i])
        tangent=(Vector(a[i+1])-Vector(a[i-1])).normalized()
        q=v+Vector((tangent.y,-tangent.x))*.093
        rod('Return | joint',[(*q,.044),(*q,3.55)],.0024,p['timber'])
    # Give the closed risers a darker honed finish. Keep the geometry
    # of the flight and the turn, adding one material slot per step.
    for j in range(1,5):
        ob=s.objects.get('Flight.SHORT.%02d'%j)
        if not ob:continue
        ob.data.materials.append(p['travertine'])
        for face in ob.data.polygons:
            if abs(face.normal.z)<.2:face.material_index=len(ob.data.materials)-1
    # Bar cupboard ends at the new deck. Keep all the shelf contents fixed
    # in the same local coordinate system while scribing the cupboard below it.
    b=s.objects['Salon16.Bar']
    b.location=(5.503,11.206,0)
    b.rotation_euler.z=-1.101
    for o in b.children:
        if o.type!='MESH':continue
        for v in o.data.vertices:
            z=v.co.z+o.location.z
            nz=.638+(z-.005)*(.955/1.439) if z<1.444 else 1.593+(z-1.444)*.818
            if z>3.438:nz=3.224092+(z-3.438)*.676
            v.co.z=nz-o.location.z
        o.data.update()
    for k in ('Music | cabinet wash','Salon17 | Cabinet edge'):
        a=s.objects[k]
        a.location.x+=1.244
        a.location.y+=.69
        a.location.z-=.206
    # A wash at the top reveals the curvature of the return, avoiding
    # a uniform front light on the entire vestibule.
    light('return graze',(2.24,14.122,3.22),(3.313,14.22,.15),12,.632,1.072,(1,.887,.731))
    light('return edge',(2.493,12.917,3.151),(3.44,13.165,.24),7,.371,.52,(.84,.923,.969))
    light('short reveal',(2.19,15.624,2.671),(3.164,17.22,.219),36,1.02,.386,(1,.87,.622))

def apply():
    s=bpy.context.scene
    p=materials()
    terrace(s,p)
    wall(s,p)
    piano_bay(s,p)
    bpy.context.view_layer.update()

def night():
    s=bpy.context.scene
    s.objects['Music | cabinet wash'].data.energy=13
    s.objects['Dusk | piano rim'].location.y+=1.08

    s.objects['Loggia | return graze'].data.energy=0.
    s.objects['Loggia | return edge'].data.energy=.16
    s.objects['Loggia | step spread'].data.energy=23
    s.objects['Loggia | step fan'].data.energy=4.
    s.objects['Loggia | east wall'].data.energy=6.
    s.objects['Loggia | west seal'].data.energy=6.
    s.objects['Loggia | piano corner'].data.energy=0.
    s.objects['Loggia | passage'].data.energy=18.
    s.objects['Loggia | landing seam'].data.energy=4.
    s.objects['Short | wash'].data.energy=5.
    s.objects['Loggia | step kicker'].data.energy=2.
    s.objects['Loggia | step end'].data.energy=4.1
    s.objects['Dusk | landing'].data.energy=5.
    s.objects['Loggia | wall cutter'].data.energy=4.
    s.objects['Salon17 | Overhead'].data.energy=3.
    s.objects['Music | ceiling wash'].data.energy=4.
    s.objects['Dusk | piano rim'].data.energy=6.
    s.objects['Music | piano edge'].data.energy=4.1
    s.objects['Loggia | tip'].data.energy=1.7
    s.objects['Dusk | rim light'].data.energy=4.8
    s.objects['Dusk | salon table'].data.energy=9.
    s.objects['Loggia | short strip'].data.energy=3.5
    s.objects['Loggia | fan light'].data.energy=23.
    s.objects['Loggia | soffit glow'].data.energy=13.
    s.objects['Loggia | end cove'].data.energy=7.
    s.objects['Loggia | music wall'].data.energy=7.
    s.objects['Loggia | uplight'].data.energy=78.
    s.objects['Loggia | over stair'].data.energy=1.
    s.objects['Loggia | shelf reveal'].data.energy=9.
    s.objects['Loggia | rim graze'].data.energy=3.
    s.objects['Loggia | water well'].data.energy=24.
    s.objects['Loggia | short reveal'].data.energy=3.
    s.objects['Loggia | theatre wash'].data.energy=3.
    s.objects['Loggia | halo'].data.energy=7.
    s.objects['Loggia | lower glow'].data.energy=12.
    s.objects['Loggia | wing light'].data.energy=3.3
    b=bpy.data.materials['Screen | highlights'].node_tree.nodes['Principled BSDF']
    b.inputs['Emission Strength'].default_value=.092
    for obj in s.objects:
        if obj.name.startswith('Music ceiling slot'):
            obj.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.65
    s.objects['Loggia | pale lintel'].data.energy=3.
    s.objects['Evening | Pebbles'].data.energy=5.6
    b=bpy.data.materials['Atrium | water film'].node_tree.nodes
    b['Map Range'].inputs[4].default_value=.705
    b['Principled BSDF'].inputs['Emission Strength'].default_value=.061
    bpy.data.materials['Music | pale onyx'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.218

def piano_bay(s,p):
    group('60d / Salon • piano and screen')
    # Provide a low light source behind the piano case. Leave space to
    # walk behind the glass and keep the daylight plane clear.
    box('Keys | bench base',(9.046,6.358,1.031),(.379,3.815,.784),p['dark'],.046)
    for j in range(7):
        y=4.779+j*.535
        box('Keys | alabaster',(8.842,y,1.01),(.033,.51,.716),p['bone'],.008)
    box('Keys | rail',(9.019,6.358,1.431),(.431,3.815,.022),p['dark'],.008)
    box('Keys | piano back',(9.182,6.435,2.24),(.061,4.151,3.179),p['timber'],.008)
    for j in range(5):
        box('Keys | keylight',(9.14,5.21+j*.669,2.635),(.034,.024,2.338),p['dark'],.004)
    # Expose the four luminaires below the sweep, on the underside of
    # a shallow secondary tray. Keep the existing slot spacing.
    a=spline([(4.34,8.93),(4.254,8.117),(4.374,7.026),(6.51,6.803),
              (9.137,6.94),(9.28,8.334),(8.996,9.025),(7.343,9.064),(5.715,9.092)],9)
    slab('Keys | soundboard',a,3.512,3.539,p['timber'],.014)
    strip('Keys | hem',a,3.518,3.54,p['dark'],.014,.003,True)
    for o in s.objects:
        if o.name.startswith(('Music ceiling slot','Music | ceiling inset')):
            o.location.y-=.082
            o.location.z-=.382
            o.location.x+=.413
            o.scale.y*=.731
    for i in (0,1):
        o=s.objects['Salon17 | Wing lamps'+('.001' if i else '')]
        o.location.y+=.941
    # Warm top light on the short approach, and a broken line of light at
    # the join between the drinks cabinet and the darkened piano recess.
    c=mat('Music | cabinet reveal',(.957,.657,.317),.38,glow=2.7)
    box('Keys | bronze blade',(6.912,9.893,2.071),(.183,.458,2.862),p['pier'],.018,-.55)
    box('Keys | blade detail',(6.802,9.898,2.078),(.028,.046,2.761),c,.008,-.55)
    box('Keys | fin',(6.95,9.591,2.073),(.148,.119,2.868),p['dark'],.005,-.55)
    light('short strip',(3.464,16.113,2.569),(3.202,17.916,.02),17,.52,.172,(1,.792,.527))
    light('fan light',(1.417,13.753,2.13),(2.426,11.411,.61),20,.477,.319,(.982,.802,.62))
    light('wing light',(6.451,9.637,3.215),(6.948,9.883,1.849),14,.163,.512,(.977,.859,.643))
    light('soffit glow',(4.423,8.492,3.157),(3.449,9.274,3.586),22,1.945,1.17,(.785,.864,.825))
    light('end cove',(7.438,8.147,2.018),(8.519,8.365,.672),9,.192,.714,(.653,.807,.741))
    light('theatre wash',(-.331,10.656,1.38),(1.023,8.97,.001),16,.671,1.23,(.88,.742,.522))
    light('music wall',(1.723,14.091,2.079),(3.16,13.918,1.359),22,1.274,1.421,(.992,.884,.741))
    light('shelf reveal',(5.511,10.013,2.927),(6.57,10.641,1.664),26,.147,1.05,(.768,.989,.774))
    light('rim graze',(3.737,17.029,2.824),(3.748,18.242,.56),16,.277,.862,(1.,.856,.623))
    light('water well',(.71,21.106,.914),(2.744,21.273,1.822),37,1.062,.924,(.72,.943,.813))
    light('over stair',(3.849,14.375,2.542),(3.866,17.79,1.947),29,.23,1.04,(.987,.859,.679))
    light('halo',(.625,18.141,1.007),(1.47,20.178,1.821),27,.389,.312,(.722,.916,.844))
    light('lower glow',(-.755,17.442,1.89),(-.391,18.431,.007),26,.55,.26,(1,.831,.642))
    light('wall cutter',(2.852,14.834,3.386),(3.37,14.26,1.371),16,.11,.204,(1,.852,.585))
    light('pale lintel',(8.58,6.619,1.605),(8.912,6.7,.82),5,.145,1.84,(.775,.94,.915))
    light('west seal',(3.62,12.176,2.961),(5,12,.888),4,.141,.836,(.763,.994,.991))
    light('uplight',(.127,20.044,.744),(.78,22.545,1.64),14,.87,.61,(.632,.932,.757))
