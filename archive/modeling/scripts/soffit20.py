"""Two separate inward-facing reveals under the verified Malibu 19 shell."""
import bpy
from math import cos,sin,tau,pi
from mathutils import Vector
from studio import group,link,mesh,spline,rod,mat
from living16 import finish
from salon17 import wash
from court18 import override

def cameras():
    group('61A / Salon • under the gallery')
    name='LOUNGE_20'
    c=link(bpy.data.objects.new(name,bpy.data.cameras.new(name)))
    c.location=(-6.95,12.114,1.403)
    c.rotation_euler=(pi/2+.094,0,.135-pi/2)
    c.data.lens=15.27
    c.data.clip_start=.022
    c.data.clip_end=12000
    c['reference']='LIVING_REVERSE'
    bpy.context.view_layer.update()

def lining(name,sections,m,closed=False,r=.002):
    # Closed profile carried along a ring or a smooth curve.
    n,k=len(sections[0]),len(sections)
    faces=[]
    for i in range(k if closed else k-1):
        a,b=n*i,n*((i+1)%k)
        for j in range(n):
            nxt=(j+1)%n
            faces.append((a+j,a+nxt,b+nxt,b+j))
    if not closed:faces.extend([tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))])
    o=mesh('Sweep | '+name,[p for row in sections for p in row],faces,m,r,recalc=True)
    for e in o.data.edges:
        if e.vertices[0]//n!=e.vertices[1]//n:e.use_edge_sharp=True
    for p in o.data.polygons:p.use_smooth=True
    return o

def shaft(s,d):
    # Fit an internal trumpet to the bottom of the 5.26 m clear drum.
    # A real open throat still admits light down the original exterior well.
    c=1.10,8.60
    def circle(t,r,z,dx=0.,dy=0.):
        return (c[0]+dx+r*cos(t),c[1]+dy+r*sin(t),z)
    angles=[tau*i/176 for i in range(176)]
    lining('deep cove',[[circle(a,*v) for v in [
        (2.613,4.095),(2.551,4.102), (2.337,4.139,-.164,.049),
        (1.952,4.186,-.402,.109),(1.527,4.236,-.694,.18),
        (1.155,4.331,-.926,.224),(1.155,4.389,-.926,.224),
        (1.527,4.289,-.694,.18),(1.952,4.239,-.402,.109),
        (2.337,4.184,-.164,.049),(2.551,4.141),(2.613,4.119)]] for a in angles],d['cedar'],True,.006)
    lining('throat',[[circle(a,r,z,-.926,.224)for r,z in
        [(1.158,4.333),(1.121,4.328),(1.12,4.388),(1.16,4.705),(1.185,4.706),(1.152,4.387)]]
        for a in angles],d['bronze'],True,.004)
    rod('Sweep | inner glint',[circle(t,1.13,4.328,-.926,.224) for t in angles],.006,d['gold'],True)
    rod('Sweep | shadow key',[circle(t,2.591,4.093) for t in angles],.011,d['dark'],True)
    # No lighting or geometry inserted on the roof or the external glass.
    wash('Shaft reflection',(.315,8.91,4.712),(-.31,8.759,3.47),96,1.381,1.14,(.86,.96,1.))

def aperture(s,d):
    # Darker, deeper room-side edge to the separate inset in the timber
    # ceiling facing the sea. The upper glass and the shell stay in place.
    for o in s.objects:
        if o.name.startswith('Salon17.Reveal.'):override(o,d['bronze'] if 'Bronze' in o.name else d['dark'])
    # The projecting ring is replaced by a flush shadow joint.
    for ob in s.objects:
        if ob.name=='Salon17.Reveal.Lip' or ob.name.startswith(('Salon17 | Fold','Salon17 | Radial join')):
            ob.hide_render=ob.hide_viewport=True
        elif ob.name.startswith('Salon17 | Lens division'):
            points=ob.data.splines[0].points
            ref=[v.co.copy()for v in points]
            for j,v in enumerate(points):
                x=.73*j
                v.co=ref[int(x)].lerp(ref[int(x)+1],x-int(x))
    o=s.objects['Salon17 | Canopy lining']
    rows=[]
    for i in range(176):
        x,y,z=o.data.vertices[24*i].co
        t=tau*i/176
        u,v=cos(t),sin(t)
        depth=.007
        rows.append([(x+a*u,y+a*v,z-b)for a,b in
                     [(-.026,-.004),(-.026,depth),(-.003,depth),(-.003,.002)]])
    lining('salon reveal',rows,d['bronze'],True,.004)
    # Narrow mask below the existing glass for a richer brushed return.
    fillet=[]
    for i in range(176):
        t=tau*i/176
        z=o.data.vertices[24*i].co.z+.098
        fillet.append([(-3.059+r*cos(t),7.517+r*sin(t),z+v)for r,v in
                       [(.787,0),(1.023,0),(1.023,.056),(1.002,.056),(.785,.023)]])
    lining('inset step',fillet,d['dark'],True,.005)
    override(o,d['maple'])

def gallery(s,d):
    for ob in s.objects:
        if ob.name=='Salon17.Gallery.White fascia' or ob.name.startswith('Salon17 | Gallery rim'):
            ob.hide_render=ob.hide_viewport=True
    path=spline([(-7.702,5.733),(-7.059,5.481),(-6.709,5.773),(-6.342,6.467),
                 (-6.189,7.857),(-6.028,9.641),(-5.879,10.441),(-5.636,11.453),
                 (-5.511,12.057),(-5.746,12.298),(-6.312,12.349),(-7.123,12.331)],13,False)
    rows=[]
    for i,(x,y) in enumerate(path):
        q=Vector(path[i])
        t=(Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        n=Vector((t.y,-t.x))
        h=2.294-.063*(y-6.)+.0099*(y-6.)**2
        top=min(2.875+.014*(y-6.),2.924)
        rows.append([(*(q+u*n),z)for u,z in [(-.224,h),(.145,h),(.20,h+.05),(.20,top),(-.224,top)]])
    lining('gallery fascia',rows,d['plaster'],r=.012)
    rod('Sweep | undercut',[r[1] for r in rows],.006,d['gold'])
    rod('Sweep | seal',[r[3] for r in rows],.012,d['dark'])
    # Return behind the first fascia. The lower edge curls inward at its
    # junction with the higher plane and leaves a shadow between the bands.
    override(s.objects['Gallery fascia'],d['cedar'])
    # A higher return follows the wall and tucks into the deep reveal.
    heading=spline([(-2.920,11.132,3.612),(-3.612,10.325,3.396),(-4.193,9.979,3.209),
                    (-4.868,9.759,3.067),(-5.435,9.805,2.963),(-5.831,9.899,2.927)],14,False)
    tier=[]
    sheet=s.objects['Salon17 | Canopy lining']
    for i,(x,y,lo) in enumerate(heading):
        q=Vector((x,y))
        t=(Vector(heading[min(i+1,len(heading)-1)][:2])-Vector(heading[max(i-1,0)][:2])).normalized()
        n=Vector((t.y,-t.x))
        points=[q+n*u for u in [-.125,.122]]
        heights=[]
        for v in points:
            hit,pt,_,_=sheet.ray_cast((*v,2.548),(0,0,1),distance=2)
            heights.append(pt.z-.016 if hit else 3.844)
        tier.append([(*points[j],z)for j,z in [(0,lo),(1,lo),(1,heights[1]),(0,heights[0])]])
    lining('upper turn',tier,d['plaster'],r=.01)
    wash('West rim',(-4.922,8.931,2.205),(-6.492,9.117,2.73),18,2.728,.24,(1.,.894,.731))

def apply():
    s=bpy.context.scene
    group('61B / Salon • layered soffit')
    m=bpy.data.materials
    d=dict(cedar=finish('Chestnut soffit',(.038,.019,.008),(.19,.099,.042),(2,22,.68),.264,.00039),
           maple=finish('Maple ceiling',(.38,.252,.128),(.574,.404,.241),(.97,32,.26),.352,.00021),
           dark=m['Court | dark patina'],gold=m['Court | spun brass'],
           bronze=mat('Sweep | oil rubbed return',(.126,.049,.019),.277,.586),
           plaster=m['Salon17 | White plaster'])
    # A warm, dark underside to the gallery at the stair void. Assign a
    # material to the downward facing polygons only, leaving the deck intact.
    deck=s.objects['Upper gallery']
    deck.data.materials.append(d['cedar'])
    for face in deck.data.polygons:
        x,y,z=face.center
        if (face.normal.z<-.98 and y<23.38 and x>-14) or (x*x+(y-18.5)**2<2.46**2 and abs(face.normal.z)<.2):
            face.material_index=len(deck.data.materials)-1
    shaft(s,d)
    aperture(s,d)
    gallery(s,d)
    bpy.context.view_layer.update()

def night():
    s=bpy.context.scene
    s.objects['Salon17 | Shaft reflection'].data.energy=1.65
    s.objects['Salon17 | West rim'].data.energy=.57
