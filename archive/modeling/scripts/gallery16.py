"""The inferred arrival side of the stair enclosure. No change to the stair mesh."""
import bpy
from math import pi, sin, cos, exp
from random import Random
from studio import group,mat,box,rod,mesh,area,disk
from living16 import finish


def apply():
    group('48 / Entry • bronze and rift stone')
    rng=Random(923)
    stone=finish('Rift-cut travertine',(.22,.149,.092),(.57,.444,.314),(.55,.8,26.),.47,.0011,distortion=.49)
    slat=finish('Rift oak',(.045,.014,.006),(.21,.081,.024),(32,9,.48),.4,.0008,distortion=.6)
    dark=mat('Court | oxidised brass',(.079,.042,.022),.35,.67)
    gold=mat('Court | warm brass',(.54,.32,.107),.31,.76)
    black=mat('Court | grey bronze',(.045,.04,.034),.29,.62)
    opal=mat('Court | recessed strip',(1,.612,.272),.52,glow=4.8)
    ceramic=finish('Raku',(.009,.016,.018),(.085,.104,.11),(6,6,27),.31,.0008)
    clay=finish('Canyon oxide',(.189,.045,.012),(.455,.151,.047),(2,2,14),.4,.001)
    foam=finish('Chalk white',(.38,.277,.175),(.722,.582,.374),(5,3,7),.58,.002)
    leaf=mat('Court | eucalyptus',(.032,.075,.033),.61)
    for k in range(6):
        x=-6.33+k*1.09
        box('Gallery | travertine pier',(x,23.20,1.89),(1.083,.099,3.52),stone,.004)
    for j in range(92):
        x=-6.94-.064*j if j<16 else -.27+.079*(j-16)
        box('Gallery | oak flute',(x,23.19,1.94),(.043,.098,3.79),slat,.005)
    for z in [.102,3.695]:
        box('Gallery | light slot',(-3.605,23.198,z),(6.45,.073,.018),opal,.003)
        box('Gallery | valance',(-3.605,23.27,z+.014),(6.55,.033,.07),dark,.002)
    # Shallow cast relief, each band has a different patina and parallax.
    cx=-3.41
    box('Gallery | frame',(cx,23.283,2.03),(3.67,.093,1.558),gold,.013)
    box('Gallery | gesso',(cx,23.332,2.03),(3.635,.02,1.521),foam,.005)
    for j,m in enumerate([dark,clay,black,ceramic,gold,foam]):
        pts=[]
        for i in range(81):
            t=i/80
            height=.72-j*.104+.105*sin(6*t+j*.67)+.08*cos(t*10.7-2.4+j*.4)+.062*sin(t*23.15+j*.55)
            height+=.204*exp(-((t-.23)/.17)**2)
            pts.append((cx-1.808+3.616*t,23.356+.016*j,1.29+max(.058,height)))
        pts.extend((x,y,1.29) for x,y,_ in pts.copy())
        o=mesh('Gallery | tidal relief',pts,[(i,i+1,i+82,i+81) for i in range(80)],m)
        mod=o.modifiers.new('Raised edge','SOLIDIFY')
        mod.thickness=.011
    token=disk('Gallery | setting sun',0.,0.,-.008,.188,.016,gold,.003,80)
    token.location=(cx+.82,23.35,2.438)
    token.rotation_euler.x=pi/2
    box('Gallery | floating ledge',(-3.68,23.54,.773),(4.594,.57,.127),slat,.018)
    box('Gallery | brass trim',(-3.68,23.824,.785),(4.57,.008,.007),gold,.001)
    for x in [-5.19,-2.086]:
        box('Gallery | console blade',(x,23.53,.35),(.076,.498,.711),dark,.014)
    def vase(x,y,h,r,m):
        rings=[(.0,.64),(.036,.78),(.22,1),(.49,.894),(.75,.55),(.92,.41),(1,.42),(1,.36),(.7,.36)]
        verts=[(x+r*w*cos(i*pi/24),y+r*w*sin(i*pi/24),.84+h*z) for z,w in rings for i in range(48)]
        faces=[(a+i,a+(i+1)%48,a+48+(i+1)%48,a+i+48) for a in range(0,len(verts)-48,48) for i in range(48)]
        faces.extend([tuple(range(47,-1,-1)),tuple(range(len(verts)-48,len(verts)))])
        mesh('Gallery | thrown vessel',verts,faces,m,smooth=True)
    vase(-5.56,23.57,.45,.188,ceramic)
    vase(-5.235,23.665,.269,.129,clay)
    vase(-1.805,23.62,.31,.133,foam)
    for j in range(9):
        dx,dz=rng.uniform(-.67,.53),rng.uniform(.58,1.32)
        p=[(-5.56+dx*(t/8)**1.37,23.57+.039*sin(t*.65+j),1.235+dz*t/8) for t in range(9)]
        rod('Gallery | twig',p,.0052,dark)
        for i,(x,y,z) in enumerate(p[3:]):
            sign=(-1)**(j+i)
            mesh('Gallery | sprig',[(x,y,z),(x+.055*sign,y+.019,z+.024),(x+.13*sign,y+.044,z+.08),
                      (x+.033*sign,y-.012,z+.09)],[(0,1,2,3)],leaf)
    for i in range(4):
        box('Gallery | folio',(-2.767,23.57,.856+i*.043),(.51,.33,.041),[foam,clay,stone,ceramic][i],.007,rng.uniform(-.18,.18))
    for j,x in enumerate((-5.76,-3.58,-1.34)):
        disk('Gallery | trim',x,24.16,4.133,.087,.031,black,.003)
        disk('Gallery | lens',x,24.16,4.129,.063,.011,opal,.003)
        light=area('Court | art wash',(x,24.25,3.664),(x,23.33,1.876),60 if j!=1 else 89,1.087,.49,(1,.77,.56))
        light.visible_glossy=False
    light=area('Court | low wash',(-3.43,23.405,.598),(-3.43,23.23,0),19,4.07,.11,(1,.512,.236))
    light.visible_glossy=False
    for i in range(7):
        for j in range(4):
            box('Gallery | entry stone',(-7.34+i*1.235,23.921+j*1.37,.0002),(1.231,1.366,.004),stone,.0008)
