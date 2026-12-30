"""Lower stair enclosure for Malibu 05. Use closed(True) for the still, closed(False) to walk."""
from math import pi, cos, sin
from random import Random
import bpy
from studio import group, link, box, rod, mesh, mat, area

B, Y = -4.68, 20.4
HINGE = 'Workshop | door pivot'


def closed(state=True):
    pivot = bpy.data.objects[HINGE]
    pivot.rotation_euler.z = 0 if state else pi/2
    bpy.context.view_layer.update()


def retire():
    for o in list(bpy.data.collections['40 / Garage shell'].objects):
        if o.name.startswith(('Stair return','Entry partition','Print |','Garage glass door',
                              'Workshop screen','Door glass header','Frame division')):
            bpy.data.objects.remove(o,do_unlink=True)
        elif o.name.startswith(('Service drawers','Drawer line')):
            x,y,z = o.location
            o.location = (7.96-(y-13.12), 14.28+(x-3.1), z)
            o.rotation_euler.z = pi/2


def art():
    # The print is visible through both the fixed glazing and the glazed leaf.
    x,y,z = 5.39,22.88,B+1.67
    rim = mat('Workshop | picture surround',(.4,.368,.285),.35,.36)
    paper = mat('Workshop | rag paper',(.76,.692,.532),.84)
    blue = mat('Workshop | ink blue',(.008,.013,.025),.71)
    red = mat('Workshop | oxide red',(.2,.027,.015),.74)
    box('Stair print | satin frame',(x,y,z),(1.52,.056,1.05),rim,.004)
    box('Stair print | mount',(x,y-.032,z),(1.46,.01,.986),paper,.002)
    inks = {blue:([],[]), red:([],[])}
    def stamp(m,pts):
        vs,fs = inks[m]
        fs.append(tuple(range(len(vs),len(vs)+len(pts))))
        vs.extend((u,y-.038,v) for u,v in pts)
    # Clipped diagonal and horizontal bands, with negative space for white stars.
    def clipped(poly,a,b,t):
        out = []
        for (u,v),(w,h) in zip(poly,poly[1:]+poly[:1]):
            q,p = a*u+b*v-t, a*w+b*h-t
            if q<=0: out.append((u,v))
            if (q<=0) != (p<=0):
                f = q/(q-p)
                out.append((u+f*(w-u),v+f*(h-v)))
        return out
    rng=Random(61)
    for i in range(8):
        for j in range(6):
            u,v=x+(i-3.5)*.152,z+(.5*5-j)*.125
            tile=[(-.069,-.056),(.069,-.056),(.069,.056),(-.069,.056)]
            if i<4 and j<4:
                holes = 1 if i==1 and j==0 else 2
                stamp(blue,[(u+a,v+b) for a,b in tile])
                vs,fs = inks.setdefault(paper,([],[]))
                for k in range(holes):
                    for l in range(holes):
                        fs.append(tuple(range(len(vs),len(vs)+10)))
                        for n in range(10):
                            ang,r=pi/2+n*pi/5,(.041 if n%2==0 else .017)/holes**1.45
                            vs.append((u+(k-(holes-1)/2)*.064+r*cos(ang),y-.0385,
                                       v+(l-(holes-1)/2)*.053+r*sin(ang)))
            else:
                a,b=rng.choice([(-.52,.85),(.61,.79),(0,1),(.81,.58)])
                width=rng.choice([.031,.041,.052,.09])
                for k in range(-4,5):
                    p=clipped(tile,a,b,k*width+.31*width)
                    p=clipped(p,-a,-b,-k*width+.31*width)
                    if len(p)>2: stamp(red,[(u+c,v+d) for c,d in p])
    for m,(vs,fs) in inks.items():
        mesh('Stair print | '+m.name.split(' | ')[-1],vs,fs,m)


def stones():
    # A shallow trough behind the screen. Leave the jamb and the stair foot clear.
    quartz=mat('Workshop | warm quartz',(.812,.78,.687),.6,glow=.22)
    box('Workshop | gravel bed',(3.11,Y+.251,B+.012),(3.53,.406,.024),quartz,.006)
    rng=Random(61)
    vs,fs=[],[]
    for j in range(11):
        for i in range(78):
            x=1.368+i*.045+rng.uniform(-.011,.011)
            y=Y+.072+j*.036+rng.uniform(-.008,.008)
            h=rng.uniform(.013,.038)
            a,b=rng.uniform(.018,.035),rng.uniform(.013,.029)
            yaw=rng.random()*pi
            base=len(vs)
            for k in range(3):
                for l in range(7):
                    t=l*2*pi/7+.17*k
                    r=rng.uniform(.85,1.14)*(.74,1,.59)[k]
                    u,v=r*a*cos(t),r*b*sin(t)
                    vs.append((x+u*cos(yaw)-v*sin(yaw),y+u*sin(yaw)+v*cos(yaw),
                               B+.021+h*(-.4,.55,1)[k]+rng.uniform(-.004,.004)))
                    if k:
                        p=base+(k-1)*7
                        q=(l+1)%7
                        fs.append((p+l,p+q,p+q+7,p+l+7))
            fs.extend([tuple(base+l for l in range(6,-1,-1)),tuple(base+l for l in range(14,21))])
    mesh('Workshop | washed quartz',vs,fs,quartz,smooth=True)
    light=mat('Workshop | recessed warm strip',(1,.787,.49),glow=4.0)
    box('Workshop | cove glow',(3.11,Y+.461,B+.042),(3.53,.015,.032),light,.004)
    area('Workshop | quartz graze',(3.11,Y+.46,B+.085),(3.11,Y+.14,B),12,3.46,.03,(1,.84,.64))


def relief(m,black):
    # The long polished wall ornament visible to the left of the first mullion.
    x,y,z=.783,Y-.149,B+1.59
    for sign in (-1,1):
        vs,fs=[],[]
        sections=[(.047,.036),(.098,.027),(.19,.034),(.35,.062),
                  (.58,.07),(.77,.051),(.851,.032),(.864,.006)]
        for i,(h,w) in enumerate(sections):
            a=.68-h*.93
            for k in range(20):
                t=pi*k/10
                u,v=w*cos(t),(.022-.013*h)*sin(t)
                vs.append((x+sign*(h*.034+u*cos(a)-v*sin(a)),y+u*sin(a)+v*cos(a),z+sign*h))
                if i:
                    p=(i-1)*20
                    q=(k+1)%20
                    fs.append((p+k,p+q,p+q+20,p+k+20))
        fs.extend([tuple(reversed(range(20))),tuple(range(len(vs)-20,len(vs)))])
        mesh('Workshop | twisted relief',vs,fs,m,smooth=True,recalc=True)
    for r,a,b,material in [(.08,-.09,.041,m),(.052,.04,.044,black)]:
        rod('Workshop | roundel',[(x,y-t,z) for t in (a,b)],r,material,res=6)
    for k in range(6):
        a=pi*k/3
        rod('Workshop | stud',[(x+.065*cos(a),y-t,z+.065*sin(a)) for t in (.041,.047)],.006,black)


def build():
    retire()
    group('42 / Workshop • stair glazing')
    metal=mat('Workshop | pearl anodised',(.60,.596,.554),.32,.52)
    chrome=mat('Workshop | polished steel',(.72,.758,.742),.157,.94)
    glass=mat('Workshop | low iron',(.09,.137,.134),.11,.47,.966)
    oak=mat('Workshop | smoked veneer',(.129,.063,.03),.44)
    black=mat('Workshop | dark seal',(.009,.011,.013),.46)
    # Flush full-height side returns and the workshop-facing wall panels.
    for a,b in [(-8.276,1.29),(6.238,7.326)]:
        box('Workshop | side partition',((a+b)*.5,Y+.02,B+1.91),(b-a,.114,3.82),black)
        n=round((b-a)/1.08)
        w=(b-a)/n
        for i in range(n):
            box('Workshop | lining',(a+(i+.5)*w,Y-.049,B+1.935),(w-.005,.024,3.77),oak,.003)
        box('Workshop | shadow skirting',((a+b)*.5,Y-.04,B+.025),(b-a,.01,.05),black)
    H=2.395
    posts=[1.317,2.5,3.697,4.89,6.03,6.213]
    for x in posts:
        box('Workshop | screen post',(x,Y,B+1.91),(.06,.085,3.82),metal,.004)
    for i,(a,b) in enumerate(zip(posts,posts[1:])):
        lo=H+.048 if i==3 else .01
        box('Workshop | transom' if i==3 else 'Workshop | screen glass',
            ((a+b)*.5,Y,B+(3.82+lo)*.5),(b-a-.055,.012,3.82-lo),glass,.0018)
        box('Workshop | door lintel' if i==3 else 'Workshop | glazing shoe',
            ((a+b)*.5,Y,B+lo),(b-a-.059,.078,.048 if i==3 else .021),metal,.003)
    # Hinge on the outer face means the door swings clear of the jamb.
    pivot=link(bpy.data.objects.new(HINGE,None))
    pivot.location=(5.99,Y-.042,B)
    pivot.empty_display_size=.12
    pivot['opening_m']=1.08
    pivot['open_degrees']=90.
    def leaf(label,x,z,w,h,d=.055,m=metal):
        ob=box('Workshop door | '+label,(x-5.99,.042,z),(w,d,h),m,.002)
        ob.parent=pivot
    for x in [4.967,5.953]:leaf('stile',x,(.012+H)/2,.077,H-.012)
    leaf('kick',5.46,.083,.912,.142)
    leaf('top',5.46,H-.031,.912,.062)
    for j in range(1,5):leaf('rail',5.46,.154+(H-.216)*j/5,.912,.043)
    for j in range(5):
        t=(H-.216)/5
        leaf('pane',5.46,.154+t*(j+.5),.909,t-.028,.01,glass)
    for z in [.23,1.19,2.18]:
        rod('Workshop | hinge',[(5.99,Y-.042,B+z+d) for d in (-.056,.056)],.011,chrome)
    # Opposed pulls return into the stile. A curved elbow on each end catches light.
    for sign in [-1,1]:
        path=[]
        for z in [.842,1.24]:
            ob=rod('Workshop door | boss',[(-1.038,.042+sign*t,z) for t in (.026,.052)],.026,chrome)
            ob.parent=pivot
        for z,k in [(.842,1),(1.24,-1)]:
            points=[(-1.038,.042+sign*.03,z),(-1.038,.042+sign*.095,z)]
            points += [(-.972+.046*sin(a*pi/20),.042+sign*.113,z+k*.046*(1-cos(a*pi/20))) for a in range(11)]
            path.extend(points if k==1 else reversed(points))
        rod('Workshop door | pull',path,.016,chrome,res=4).parent=pivot
    stones()
    art()
    relief(chrome,black)
    # Retain the original packed frame and camera; copy both IDs before adjusting lens.
    src=bpy.data.objects['GARAGE_DOOR']
    cam=src.copy()
    cam.data=src.data.copy()
    cam.name=cam.data.name='DOOR_MATCH'
    src.users_collection[0].objects.link(cam)
    cam.location=(3.565,11.6,B+1.253)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.lens=53.1
    cam['reference']='GARAGE_DOOR'
    closed(False)
    return cam
