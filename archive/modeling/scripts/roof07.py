"""Build 07 from 06. Twin apertures share a single curved shell. The court roof laps beneath both wings."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import sin,cos,pi,exp
from studio import bpy,Vector,arc,group,rod,mesh,spline,strip,mat
from roof05 import _skin
from roof06 import LOW,HIGH,smooth,ivory,metal,glass
s=bpy.context.scene
root=Path(__file__).resolve().parents[1]

def joined_drum():
    # Coordinates along and across the axis of the two wells.
    origin=Vector(LOW[:2])
    axis=Vector(HIGH[:2])-origin
    length=axis.length
    axis.normalize()
    across=Vector((axis.y,-axis.x))
    r,R=LOW[2],HIGH[2]
    def xy(u,v):
        return tuple(origin+u*axis+v*across)
    def u_at(x,y):return (Vector((x,y))-origin).dot(axis)
    def top(x,y):
        def height(w):
            a,b,_,z,dx,dy=w
            return z+(x-a)*dx+(y-b)*dy
        t=smooth((u_at(x,y)-r)/(length-r-R))
        return height(LOW)*(1-t)+height(HIGH)*t
    # Circular ends with tangent cubic transitions at both sides of the waist.
    a=.61
    p=(r*sin(a),r*cos(a));q=(length-R*sin(a),R*cos(a))
    A=(p[0]+1.81,p[1]-1.81*sin(a)/cos(a))
    B=(q[0]-1.94,q[1]-1.94*sin(a)/cos(a))
    def bezier(t):
        u=1-t
        return tuple(u**3*i+3*u*u*t*j+3*u*t*t*k+t**3*l for i,j,k,l in zip(p,A,B,q))
    # Maintain full wall thickness all the way around both bored openings.
    side=[bezier(i/72) for i in range(73)]
    outline=[xy(u,v) for u,v in side[:-1]]
    for i in range(160):
        t=-a+(pi+2*a)*i/160
        outline.append(xy(length+R*sin(t),R*cos(t)))
    outline += [xy(u,-v) for u,v in reversed(side[1:])]
    for i in range(160):
        t=pi-a+(pi+2*a)*i/160
        outline.append(xy(r*sin(t),r*cos(t)))
    holes=[arc(x,y,radius-.29,n=144) for x,y,radius,*_ in (LOW,HIGH)]
    finish=mat('Twin wells | warm mineral render',(.543,.513,.472),.61)
    obj=_skin('Twin wells | continuous shell',outline,holes,top,.3,finish,.165)
    half=len(obj.data.vertices)//2
    # Drop a continuous skirt to the two original soffit levels.
    for vert in list(obj.data.vertices)[half:]:
        x,y,_=vert.co
        vert.co.z=4.09+2.43*smooth((u_at(x,y)-r+.02)/(length-R-r))
    obj.data.update()
    # Smooth only across the vertical joints, keeping the copings crisp.
    boundary=set()
    for f in obj.data.polygons:
        if len(f.vertices)==4:
            for i,j in f.edge_keys:
                if (i<half)==(j<half):boundary.add((i,j))
            f.use_smooth=True
    for e in obj.data.edges:e.use_edge_sharp=e.key in boundary
    obj['wells']='Lounge oculus / Atrium oculus'
    obj['axis_distance_m']=length
    for label,w in [('Lounge oculus',LOW),('Atrium oculus',HIGH)]:
        x,y,radius=w[:3]
        obj[label]=w[:4]
        rim=arc(x,y,radius-.29,n=144)
        rod(label+' | rim flange',[(x,y,top(x,y)-.012) for x,y in rim],.036,metal,True,3)
    return obj

def upper_roof():
    # End against the side of the landward drum, exposing its court-facing half.
    a,b,r=HIGH[:3]
    arc_end=arc(a,b,r-.077,202,127,60)
    sea=spline([(-38.97,18.5),(-33.4,14.82),(-24.1,14.31),(-14,13.99),(-7.25,12.8),
        (-3.6,12.29),(-1.34,12.02),(.46,12.48),(1.03,13.26),(1.19,14.35),(.99,15.62),arc_end[0]],16,False)
    court=spline([arc_end[-1],(.19,21.37),(-2.95,21.57),(-6.48,22.51),(-10.11,23.99),
        (-15.31,26.02),(-21.31,28.44),(-26.16,30.97),(-30.54,34.69),(-33.45,37.67),
        (-35.94,38.65),(-41.51,38.06),(-41.15,32.15),(-40.36,25.55),sea[0]],16,False)
    outline=sea[:-1]+arc_end[:-1]+court[:-1]
    def top(x,y):
        return 8.88+.22*exp(-((x+21)/16)**2-((y-19)/9)**2)-.32*exp(-((x+1)/7.7)**2-((y-11.6)/3.8)**2)
    _skin('West crescent | roof',outline,[],top,.523,ivory,.39)
    rod('Edge shadow | West crescent | roof',[(x,y,top(x,y)-.49) for x,y in outline],.016,metal,True)
    # Dark recessed jamb below the returning arc casts a distinct shadow on the lower leaf.
    strip('Court | high reveal',[(x,y-.13) for x,y in court[:16*7+1]],7.18,
          lambda x,y:top(x,y)-.48,glass,.075,.012)
    for j,o in enumerate(sorted((o for o in s.objects if o.name.startswith('West roof vents')),key=lambda o:o.name)):
        o.location=(-36.84+.31*j,35.52-1.49*j,8.948)
        o.rotation_euler.z=-.92

def moon_z(x,y):
    return 7.31+.16*smooth((-x+4.)/14.)-.27*smooth((y-28.)/8.)

def moon():
    # Two distinct arcs with the two horns tucked underneath the adjacent roofs.
    lip=spline([(10.64,32.95),(9.61,32.71),(8.53,32.36),(7.58,31.73),(5.49,29.7),(2.51,27.89),
        (-2.04,26.58),(-6.94,25.67),(-11.48,25.11),(-14.23,24.97),(-16.33,24.68),(-17.1,24.47)],18,False)
    turn=arc(*HIGH[:2],HIGH[2]-.064,157,15,110)
    back=spline([lip[-1],(-15.1,23.85),(-9.38,22.57),(-4.91,20.80),(-1.48,20.24),turn[0]],18,False)
    hook=spline([turn[-1],(8.07,22.06),(8.35,26.3),(8.47,29.31),(9.31,31.51),
        (10.24,32.45),lip[0]],18,False)
    outline=lip[:-1]+back[:-1]+turn[:-1]+hook[:-1]
    finish=mat('Court | honed limestone',(.47,.431,.368),.66)
    _skin('Approach | lower crescent',outline,[],moon_z,.313,finish,.235)
    rod('Approach | recessed joint',[(x,y,moon_z(x,y)-.275) for x,y in lip],.028,metal)
    rod('Approach | fine drip',[(x,y,moon_z(x,y)-.04) for x,y in lip],.036,ivory)

def curve(x,points):
    if x<points[0][0]:return points[0][1]
    for (a,b),(c,d) in zip(points,points[1:]):
        if x<c:return b+(d-b)*(x-a)/(c-a)
    return points[-1][1]

def court_wall():
    # The return glass steps under the new roofs. Preserve the stair opening,
    # door jambs, threshold and gallery floor around the stair.
    line=[(-38,34),(-34.1,36.69),(-32,34.48),(-29,31.62),(-25,28.62),
          (-22,27.48),(-18,26.1),(-14,24.45),(-11,23.79),(-7.5,23.65),
          (-4,23.81),(0,24.31),(3,25.21),(6.04,25.9),(8.9,25.5)]
    for ob in list(s.objects):
        if ob.name.startswith('Upper return.'):
            vs=ob.data.vertices if ob.type=='MESH' else [v for sp in ob.data.splines for v in sp.points]
            for v in vs:
                x,y,z=v.co[:3]
                if y<22.:continue
                v.co.y=min(y,curve(x,line))
                if z>6.7 and -15.6<x<8.5:
                    v.co.z=moon_z(x,v.co.y)-.28
        if ob.name.startswith(('Bedroom return.','Stair | limestone panel.','Atrium | recess backing')):
            m=ob.matrix_world;inv=m.inverted()
            for v in ob.data.vertices:
                p=m@v.co
                if p.y<22.45:continue
                if ob.name.startswith('Bedroom'):
                    p.y=min(p.y,curve(p.x,line)-.18)
                if -9.8<p.x<7.6 and p.z>7.03:p.z=7.03
                v.co=inv@p
    # Stop the solid gallery at its window line. A separately framed smoked
    # transom roof spans the perimeter above the foyer with the door unchanged.
    ob=s.objects['Upper gallery']
    for v in ob.data.vertices:
        x,y,z=v.co
        if y>24.65:v.co.y=min(y,curve(x,line)+.112)
    # Keep the exposed return edge in the same bronze as the mullions.
    ob.data.materials.append(metal)
    for face in ob.data.polygons:
        if face.center.y>23.5 and abs(face.normal.z)<.15:
            face.material_index=len(ob.data.materials)-1
    edge=[(-30.22,33.06),(-27.65,33.14),(-24.86,32.90),(-21.22,32.64),
        (-17.24,31.82),(-13.2,30.23),(-9.33,29.0),(-6,28.94),(-3.6,28.94),(-.67,29.08),
        (2.73,29.13),(5.77,28.97),(8.98,28.02),(10.76,26.99)]
    lip=spline(edge,15,False)
    back=[(x,curve(x,line)-.19) for x,y in lip]
    assert all(u<y for (x,u),(_,y) in zip(back,lip))
    bronze=mat('Court | smoke over foyer',(.023,.025,.026),.225,.21,.71)
    verts=[(x,y,z) for a,b in zip(lip,back) for (x,y),z in
        [(a,4.126),(a,4.207),(b,4.207),(b,4.126)]]
    rings=[(j+k,j+(k+1)%4,j+(k+1)%4+4,j+k+4)
           for j in range(0,len(verts)-4,4) for k in range(4)]
    rings.extend([(3,2,1,0),tuple(range(len(verts)-4,len(verts)))])
    transom=mesh('Court | foyer transom',verts,rings,bronze,.01,recalc=True)
    assert transom.dimensions.x<42 and transom.dimensions.y<12
    rod('Court | transom cap',[(x,y,4.165) for x,y in lip],.05,metal)
    for x,y in lip[31:-15:16]:
        ry=curve(x,line)
        if ry<y-.5:rod('Court | bronze transom bar',[(x,ry+.07,4.159),(x,y,4.159)],.026,metal)
    # The edge of the guest roof overhangs the east link. Turn the shoulder in
    # beneath this edge and stop just inside the outer face of the round well.
    cap=spline([(6.98,17.04),(7.79,16.63),(10.75,16.17),(12.64,15.68),
        (11.11,18.53),(8.73,21.56),(7.37,22.10),(6.87,20.13),(7.32,18.46)],12)
    _skin('East | shoulder lap',cap,[],lambda x,y:6.359-.14*(x-7),.26,ivory,.24)

def camera(name,loc,look,lens):
    obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
    s.objects['SITE_MATCH'].users_collection[0].objects.link(obj)
    obj.location=loc;obj.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    obj.data.lens=lens;obj.data.sensor_fit='HORIZONTAL';obj.data.clip_end=2200
    return obj

def build():
    assert bpy.app.background and Path(bpy.data.filepath).name=='Malibu_06.blend'
    for name in ['Lounge oculus | cylinder','Atrium oculus | cylinder','West crescent | roof',
        'Edge shadow | West crescent | roof','Approach | portico canopy','Approach | recessed joint']:
        bpy.data.objects.remove(s.objects[name],do_unlink=True)
    group('38 / Joined wells and lower crescent')
    joined_drum()
    upper_roof()
    moon()
    court_wall()
    camera('DETAIL',(30.2,44.9,32.6),(1.5,17.4,7.12),35.8)
    plan=camera('ROOF_PLAN',(-2.,19.3,84.),(-2.,19.3,7.),28.35)
    plan.rotation_euler=(0,0,pi)
    bpy.context.view_layer.update()
    s.frame_set(1)
    s.camera=s.objects['SITE_MATCH']
    s.name='Malibu • connected roof 07'
    s['Stage']='07 / Two glazed openings in a single shell, recessed moon over the entrance'
    s.render.filepath='//../previews/revision07/'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_07.blend'),compress=True,relative_remap=False)

if __name__=='__main__':build()
