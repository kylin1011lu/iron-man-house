"""Two crossing roof lines. Keep the lounge and atrium oculi clear."""
from studio import *
import planting,random

def build():
    s=bpy.context.scene
    white=bpy.data.materials['Ivory | roof']
    ivory=bpy.data.materials['Warm white | concrete']
    metal=bpy.data.materials['Brushed aluminium']
    glass=bpy.data.materials['East | grey blue curved glass']
    group('34 / Seaward eaves and expansion joints')
    # The white leading edge of the *upper* visor disappears behind a solid fin.
    # The curved lip in front of the living room is its own, lower surface.
    for ob in list(s.objects):
        if ob.name.startswith(('Raised canopy |','Lifted eave |','Clerestory | jamb','Eave | bottom reveal','Crest | rising return','Edge shadow | Lounge | swept canopy')):
            bpy.data.objects.remove(ob,do_unlink=True)
    hood=s.objects['Lounge | swept canopy']
    for v in hood.data.vertices:
        x,y,z=v.co
        w=min(1,max(0,(6-y)/6))*min(1,max(0,(-x-4.6)/8.7))
        v.co.x+=.69*w
        v.co.z-=.606*w
    hood.data.update()
    # Rooflights sit on the revised skin, including the dipped western tip.
    for ob in s.objects:
        if ob.name.startswith('Lounge clerestory') and ob.location.x < -6:
            ob.location.z-=.39
            ob.location.x+=1.44
            ob.location.y+=.76
    # A second sweep joins the rising fin to the projecting lounge wing.
    shoulder=spline([(4.62,10.08,6.11),(6.86,9.32,5.94),(9.22,8.21,5.63),(12.54,6.51,5.32),
                     (16.68,4.75,4.92),(20.3,4.32,4.61),(21.02,5.16,4.56)],12,False)

    def loft(label,rows,m,b=.02):
        # Stations in pairs across the top and bottom of the curved band.
        vs=[];fs=[]
        for i,(a,c,d,f) in enumerate(rows):
            vs.extend((a,c,d,f))
            if i:
                j=i*4
                for k in range(4):
                    n=(k+1)%4
                    fs.append((j+k-4,j+n-4,j+n,j+k))
        j=len(vs)-4
        fs.extend(((0,1,2,3),(j,j+1,j+2,j+3)))
        return mesh(label,vs,fs,m,b,recalc=True)
    rows=[]
    for i,(x,y,z) in enumerate(shoulder):
        t=i/(len(shoulder)-1)
        q,r=x+(1-t)*1.64,y+(1-t)*7.94+.22
        rows.append(((x,y,4.22),(x,y,z),(q,r,z+.29*(1-t)),(q,r,4.23)))
    loft('Lounge | sloped shoulder',rows,white,.051)
    # Plan narrows to its eastern tip. Its shadow line is kept continuous in oblique views.
    fringe=spline([(-16.32,9.82,5.55),(-12.07,8.57,5.48),(-7.4,8.32,5.412),(-2.86,8.64,5.571),(1.74,9.19,5.944),(4.99,10.91,6.301),(5.45,12.72,6.385)],14,False)
    rows=[];eave=[];clere=[]
    for i,(x,y,z) in enumerate(fringe):
        t=i/(len(fringe)-1)
        q,r=x-1.0-t*.8,13.61+.24*t
        if -4.8<x<-.8:
            # Rear edge beyond the existing lounge skylight, on the upper deck.
            y+=.82*(1-((x+2.8)/2)**2)
        rows.append(((x,y,z-.351),(x,y,z),(q,r,z+.132),(q,r,z-.24)))
        eave.append((x,y-.01,z-.314))
        if z>4.96:clere.append((x,y+.42,z-.34))
    loft('Lounge | intermediate visor',rows,white,.032)
    rod('Lounge | visor reveal',eave,.021,metal)
    wall=mesh('Lounge | recessed clerestory',[(x,y,h) for x,y,z in clere for h in (4.51,z)],
              [(i,i+2,i+3,i+1) for i in range(0,2*len(clere)-2,2)],glass)
    for x,y,z in clere[::11]:rod('Clerestory | jamb',[(x,y,4.478),(x,y,z)],.023,metal)
    # Deep crest above the stairwell, two curving returns separated by a fine reglet.
    path=spline([(-1.33,11.46,8.59),(.42,11.67,8.956),(3.55,12.98,9.57),(6.42,15.38,10.21),(7.74,17.52,10.63),(7.73,20.6,10.51),(6.3,23.2,9.84),(4.4,25.29,8.79)],12,False)
    rows=[];cap=[]
    for i,(x,y,z) in enumerate(path):
        a=Vector(path[max(0,i-1)][:2]);b=Vector(path[min(len(path)-1,i+1)][:2])
        d=(b-a).normalized()
        depth=.465+.61*sin(pi*i/(len(path)-1))
        q,r=x-d.y*depth,y+d.x*depth
        h=5.42+.64*min(1,i/47) if i < 51 else 6.06+2.41*min(1,(i-51)/24)
        rows.append(((x,y,h),(x,y,z),(q,r,z+.049),(q,r,h)))
        cap.append(((x-.05,y-.05,z-.056),(x-.05,y-.05,z+.047),(q,r,z+.094),(q,r,z-.026)))
    loft('Crest | solid return',rows,white,.046)
    loft('Crest | cant coping',cap,ivory,.021)
    # The central wall continues into a rounded cheek above the main roof.
    join=spline([(-1.33,11.46),(.31,10.96),(2.7,11.52),(4.66,12.76),(6.39,15.35)],13,False)
    strip("Crest | inner cheek",join,5.39,lambda x,y:8.71+.175*(x+1.3),ivory,.24,.055)
    # West wing ribbon and panoramic glazing. Lower contrast on frames facing the sea.
    smoked=glass.copy();smoked.name='Court | shaded glazing'
    bs=smoked.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.018,.026,.025,1)
    bs.inputs['Metallic'].default_value=.16
    f=next(n for n in smoked.node_tree.nodes if n.type=='MATH')
    f.inputs[1].default_value=.535;f.inputs[2].default_value=.06
    frame=mat('Lounge | dark channel',(.126,.131,.116),.47,.36)
    for o in s.objects:
        if o.name.startswith(('Upper ribbon.Panes','Upper return.Panes','Panorama.Panes')):o.data.materials[0]=smoked
        if o.name.startswith(('Panorama.Mullion','Upper ribbon.Mullion','Upper return.Mullion','Balcony.Cap')):
            o.data.materials[0]=frame
            o.data.bevel_depth*=.716
    # Offset the two beachfront crowns in both axes, following the low palm on F032.
    crowns=s.objects['Dume • palm crowns']
    rng=random.Random(1327)
    off=0
    for i in range(2):
        suf='' if not i else '.001'
        stem=s.objects['Palm | bole'+suf]
        sp=stem.data.splines[0];old=sp.points[-1].co.xyz.copy()
        move=Vector((.07,-.48,-6.28) if not i else (.173,-.36,.13))
        for j,p in enumerate(sp.points):p.co.xyz+=move*(j/(len(sp.points)-1))
        stem.data.bevel_depth=.125
        tip=old+move
        batch=planting._Batch();planting._palm(batch,tip,rng)
        for j,v in enumerate(batch.v):
            d=v-tip;d.x*=.67;d.y*=.67;d.z*=1.05
            crowns.data.vertices[off+j].co=tip+d
        for v in s.objects['Palm | leaves'+suf].data.vertices:v.co=tip+(v.co-old)*.68
        off+=len(batch.v)
    # The landward courtyard palm should clear the roof silhouette in the frontal view.
    rear=s.objects['Palm | bole.005']
    for j,p in enumerate(rear.data.splines[0].points):
        p.co.z-=4.3*j/(len(rear.data.splines[0].points)-1)
    for name in ('Dume • palm crowns','Palm | leaves.005'):
        for v in s.objects[name].data.vertices:
            if v.co.y>39:v.co.z-=4.3
        s.objects[name].data.update()
    crowns.data.update()
