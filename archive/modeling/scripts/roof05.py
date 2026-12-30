"""Roof study 05. The aerial view and the sea elevation share one pair of light wells."""
from studio import (bpy,Vector,pi,sin,cos,radians,arc,mesh,rod,group,spline,mat,strip,box)
from mathutils.geometry import delaunay_2d_cdt
from math import exp


ATRIUM=(0.,18.5,2.49)
LOUNGE=(-3.39,4.19,2.08)


def _skin(name,outer,holes,level,depth,finish,pitch):
    """Constrained triangulation keeps warped slabs continuous around real openings."""
    loops=[outer]+holes
    points=[];edges=[];boundaries=[]
    for path in loops:
        base=len(points)
        points.extend(Vector(p) for p in path)
        ids=list(range(base,len(points)))
        edges.extend(zip(ids,ids[1:]+ids[:1]))
        boundaries.append(ids)
    for j in range(int(46/pitch)):
        for i in range(int(80/pitch)):
            points.append(Vector((-40+(i+.5*(j%2))*pitch,-3+j*pitch)))
    vertices,_,triangles,_,_,source=delaunay_2d_cdt(points,edges,boundaries,0,.00005)
    cells=[tri for tri,ids in zip(triangles,source) if len(ids)==1 and ids[0]==0]
    indices=sorted(set(k for tri in cells for k in tri))
    index={k:i for i,k in enumerate(indices)}
    faces=[tuple(index[k] for k in tri) for tri in cells]
    count=len(faces)
    rim={}
    for a,b,c in faces:
        for u,v in [(a,b),(b,c),(c,a)]:
            if (v,u) in rim:del rim[v,u]
            else:rim[u,v]=True
    n=len(indices)
    v=[(*vertices[k],level(*vertices[k])-offset) for offset in [0,depth] for k in indices]
    faces+=[(c+n,b+n,a+n) for a,b,c in faces]
    faces.extend((a,a+n,b+n,b) for a,b in rim)
    o=mesh(name,v,faces,finish)
    for i,face in enumerate(o.data.polygons):
        face.use_smooth=i<2*count
    return o


def _sky(label,x,y,r,base,z,liner,frame,pane):
    """Deep annular curb with clear interior and radial glazing bars."""
    path=arc(x,y,r,n=112)
    strip(label+' | lined reveal',path,base,z-.055,liner,.043,closed=True)
    strip(label+' | metal apron',arc(x,y,r+.095,n=112),base+.38,z,bpy.data.materials['Ivory | roof'],.12,.014,True)
    for rad,h,w in [(r+.1,z,.057),(r-.075,z-.024,.044),(r*.413,z+.043,.063)]:
        rod(label+'.Ring',[(a,b,h) for a,b in arc(x,y,rad,n=112)],w,frame,True)
    for k in range(7):
        angle=k*2*pi/7+.29
        rod(label+'.Spoke',[(x+cos(angle)*rr,y+sin(angle)*rr,h)
            for rr,h in [(r*.413,z+.043),(r,z-.02)]],.055,frame)
    mesh(label+'.Glass',[(x,y,z+.022)]+[(u,v,z-.079) for u,v in path],
         [(0,i+1,(i+1)%len(path)+1) for i in range(len(path))],pane,smooth=True)


def _band(name,path,inner,depth,finish):
    rows=[];faces=[]
    for i,(outer,back) in enumerate(zip(path,inner)):
        x,y,z=outer
        a,b,c=back
        rows.extend(((x,y,z-depth),(x,y,z),(a,b,c),(a,b,c-depth)))
        if i:
            j=4*i
            for k in range(4):
                n=(k+1)%4
                faces.append((j+k-4,j+n-4,j+n,j+k))
    j=len(rows)-4
    faces.extend(((0,1,2,3),(j,j+1,j+2,j+3)))
    return mesh(name,rows,faces,finish,.029,recalc=True)


def _seaward(white,glass,frame):
    # The low lobe curls away from the west balcony before dipping towards the Pacific.
    perimeter=spline([(-13.56,1.09),(-13.18,.45),(-11.72,-.43),(-9.03,-1.42),(-5.01,-1.81),
        (-1,-1.45),(5.6,-.63),(10.8,-1.0),(13.4,-.88),(17.6,1.2),(21.16,4.8),
        (20,9.4),(16,14.5),(9,17.95),(2,17.2),(-8,14.8),(-15,11),(-14.65,8.9),
        (-12.68,6.31),(-12.13,4.14),(-12.96,2.42)],12)
    def smooth(t):
        a=min(1,max(0,t))
        return a*a*(3-2*a)
    def level(x,y):
        roll=smooth((4.36-y)/4.46)
        return 4.58+roll*(-1.51*smooth((-x+2.75)/15.6)+.209*exp(-((x-6)/5.7)**2)-.1*exp(-((x-14)/3.8)**2))
    _skin('Lounge | swept canopy',perimeter,[arc(*LOUNGE,n=112),arc(0,18.5,4.13,n=128)],
          level,.478,white,.55)
    # Trim the tops of the raked panes to the dipping soffit.
    for o in bpy.context.scene.objects:
        if o.name.startswith('Panorama.'):
            dims=o.data.vertices if o.type=='MESH' else [v for sp in o.data.splines for v in sp.points]
            for v in dims:
                x,y,z=v.co[:3]
                if z>4 and y<5:
                    v.co.z=min(z,level(x,y)-.412)
    # The clerestory turns a corner behind the leading edge. Its second branch fans
    # out over the music room; the overhang casts its own shadow along the glass.
    lower=[(-16.3,10.89,5.11),(-13.3,9.2,5.19),(-9.1,8.32,5.38),(-4,8.16,5.59),
           (.13,8.54,5.84),(3.46,9.4,6.01),(4.81,10.35,6.095),(5.12,11.17,6.24)]
    upper=[(4.86,10.24,7.04),(6.86,8.83,6.6),(9.08,6.96,6.04),(11.24,5.36,5.43),
           (15.69,4.33,4.92),(18.5,4.41,4.73),(20.43,4.75,4.57)]
    for j,guide in enumerate([lower,upper]):
        path=spline(guide,12,False)
        if not j:
            rear=[(x-1.37,13.8+t/90,z+.087) for t,(x,y,z) in enumerate(path)]
        else:
            rear=spline([(6.2,16.72,6.77),(9,16,6.59),(12,14.9,6.13),(15,13,5.84),
                         (18.35,10.4,5.12),(20,7.33,4.76),(20.85,5.62,4.57)],12,False)
        _band(('Lounge | intermediate visor','Lounge | sloped shoulder')[j],path,rear,.37,white)
        line=[(x+.055+.66*j,y+.55+.23*j,z-.35) for x,y,z in path if z>4.915]
        if j:
            # Fold the shoulder back along the glass instead of leaving an open joint.
            line.insert(0,(4.96,10.67,6.63))
            skirt=spline([(4.91,10.68,6.79),(6.72,9.14,6.33),(8.4,7.51,5.69),
                         (9.18,6.61,5.23),(8.84,6.31,4.98),(7.25,6.41,4.75),(6.78,6.75,4.52)],12,False)
            _band('Lounge | shoulder return',skirt,spline([(5.3,10.92,6.74),(7.58,9.11,6.72),(9.53,7.59,6.3),(11.42,6.68,5.83),(12.43,6.09,5.52),(13.16,5.05,5.24),(14.05,4.51,4.56)],12,False),.335,white)
        mesh('Lounge | recessed clerestory',[(x,y,h) for x,y,z in line for h in (4.49,z)],
              [(i,i+2,i+3,i+1) for i in range(0,2*len(line)-2,2)],glass)
        for x,y,z in line[::10]:
            rod('Clerestory | jamb',[(x,y,4.48),(x,y,z)],.021,frame)
    for x,y,r in [(-8.58,.24,-.77),(12,2.52,-.31),(13.7,3.11,-.39),(15,3.92,-.5)]:
        vent=box('Lounge clerestory',(x,y,level(x,y)+.054),(.72,1.44,.118),frame,.041,r)
        vent.rotation_euler.x=(level(x,y+.7)-level(x,y-.7))/1.4


def _crescent(white,frame):
    # Rear edge hugs the glazing above the recessed court. The east wing ends at
    # a lower datum and never intersects the upturned lip above the atrium.
    outer=spline([(-38.97,18.5),(-33.4,14.82),(-24.1,14.31),(-14,13.99),(-6.25,12.49),
          (-2.37,11.35),(.55,11.62),(4.84,13.1),(7.12,16.83),(6.48,21.81),
          (4.52,23.93),(2.06,24.88),(-2.35,24.28),(-7.8,25.3),(-16,28.26),
          (-22.7,31.87),(-28.2,36.68),(-30,40.39),(-37.97,39.93),(-41.51,38.06),
          (-41.15,32.15),(-40.36,25.55)],12)
    def top(x,y):
        return 8.9+.22*exp(-((x+21)/16)**2-((y-19)/9)**2)
    west=_skin('West crescent | roof',outer,[arc(*ATRIUM,n=112)],top,.575,white,.77)
    rod('Edge shadow | West crescent | roof',[(x,y,top(x,y)-.52) for x,y in outer],.018,frame,True)
    # A separate lower lip over the drive supports the recessed, concave approach.
    portico=spline([(-34.7,32.7),(-16.8,21.6),(-8.1,19.9),(-2.32,22.11),(1.94,21.78),(3.49,17.34),
                    (7.95,16.23),(11.87,20.53),(10.99,26.93),(6.68,30.59),(.9,29.77),
                    (-6.8,29.44),(-14.26,30.33),(-22.26,33.73),(-30,39.43),(-34.24,39.73)],12)
    under=_skin('Approach | portico canopy',portico,[],lambda x,y:8.585,.32,
          bpy.data.materials['Warm white | concrete'],1.17)
    lap=under.modifiers.new('Crescent rebate','BOOLEAN')
    lap.operation='DIFFERENCE'
    lap.solver='EXACT'
    lap.object=west
    bpy.context.view_layer.objects.active=under
    bpy.ops.object.modifier_apply(modifier=lap.name)
    rod('Approach | recessed joint',[(x,y,8.316) for x,y in portico],.024,frame,True)
    # Two staggered upstands with separately visible caps, descending towards land.
    for i,guide in enumerate([
        [(.14,11.97,9.33),(1.82,12.31,9.88),(4.93,13.43,10.35),
         (7.53,15.67,10.67),(8.01,18.67,10.62),(6.88,21.72,10.11),(4.26,23.63,9.48),(1.56,24.74,8.86)],
        [(-1.47,10.85,8.07),(.12,10.03,8.2),(2.45,9.91,8.43),
         (4.59,10.33,8.93),(5.53,11.46,9.11),(5.91,13.97,9.63),(5.61,16.3,9.51),(4.43,18.76,8.87)]
    ]):
        path=spline(guide,16,False)
        rows=[];topline=[];inside=[]
        for k,(x,y,z) in enumerate(path):
            tangent=(Vector(path[min(k+1,len(path)-1)][:2])-Vector(path[max(0,k-1)][:2])).normalized()
            w=.59+.36*sin(pi*k/(len(path)-1))
            a,b=x-tangent.y*w,y+tangent.x*w
            low=(5.59+.075*(x+1.47) if i else 6.78) if y<14.45 else 8.6
            rows.extend(((x,y,low),(x,y,z),(a,b,z+.02),(a,b,low)))
            topline.append((x+tangent.y*.092,y-tangent.x*.092,z+.053))
            inside.append((a,b,z+.077))
        faces=[(j+k-4,j+(k+1)%4-4,j+(k+1)%4,j+k)
               for j in range(4,len(rows),4) for k in range(4)]
        n=len(rows)
        faces.extend(((0,1,2,3),(n-4,n-3,n-2,n-1)))
        mesh('Crest | curved return',rows,faces,white,.035,recalc=True)
        _band('Crest | coping',topline,inside,.15,white)


def _match(scene):
    src=scene.objects['EXT_SITE']
    camera=src.copy()
    camera.data=src.data.copy()
    camera.name=camera.data.name='SITE_MATCH'
    src.users_collection[0].objects.link(camera)
    angle=radians(13.25)
    elevation=radians(42.1)
    distance=191.
    direction=Vector((sin(angle)*cos(elevation),cos(angle)*cos(elevation),sin(elevation)))
    camera.location=Vector((0,18.5,9.51))+direction*distance
    camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=distance*10.71*camera.data.sensor_width/1350
    camera.data.shift_x=(675-503)/1350
    camera.data.shift_y=(360-282.5)/1350


def build():
    scene=bpy.context.scene
    for ob in list(scene.objects):
        if ob.name.startswith(('Lounge | swept canopy','Lounge | intermediate visor','Lounge | sloped shoulder',
            'Lounge | recessed clerestory','Lounge | visor reveal','Crest | ','West crescent | roof',
            'Edge shadow | West crescent','Upper brow |','Clerestory | jamb','Lounge clerestory',
            'Lounge oculus.','Atrium oculus.','Oculus oak liner')):
            bpy.data.objects.remove(ob,do_unlink=True)
    group('35 / Twin daylight wells and laminar roofs')
    m=bpy.data.materials
    white=m['Ivory | roof']
    frame=mat('Oculus | patinated aluminium',(.057,.052,.041),.36,.59)
    pane=mat('Oculus | diffusing glass',(.57,.68,.72),.26,.21,.41,.17)
    sand=mat('Canopy | lime render',(.685,.65,.574),.54)
    _seaward(sand,m['Court | shaded glazing'],frame)
    _crescent(white,frame)
    # The former solid lid at 8.17 m blocked the atrium. Keep the screen header
    # around the edge of the glass and give the skylight an open shaft.
    if scene.objects.get('Water crown'):
        bpy.data.objects.remove(scene.objects['Water crown'],do_unlink=True)
        strip('Water crown',arc(*ATRIUM[:2],2.361,n=112),8.17,8.33,
              m['Brushed aluminium'],.29,.015,True)
    _sky('Atrium oculus',*ATRIUM,8.315,9.19,m['Brushed aluminium'],frame,pane)
    _sky('Lounge oculus',*LOUNGE,4.078,4.79,m['Brushed aluminium'],frame,pane)
    for j,ob in enumerate(sorted((o for o in scene.objects if o.name.startswith('West roof vents')),key=lambda o:o.name)):
        ob.location=(-36.03+.48*j,33.78-1.6*j,9.009)
        ob.scale=(1.08,1.38,1.18)
        ob.rotation_euler.z=-1.29
    _match(scene)
    bpy.context.view_layer.update()
