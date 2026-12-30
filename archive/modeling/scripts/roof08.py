"""08. Independent oblique wells. Join the two roof sheets across the intervening saddle."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from math import exp,hypot
import bmesh
from studio import bpy,group,arc,spline,rod
from roof05 import _skin
from roof06 import LOW,HIGH,well,smooth,metal,level,ivory
s=bpy.context.scene
# Angle the glazed lids towards the sea. The centres and plan radii stay fixed.
LOW=(*LOW[:5],.028)
HIGH=(*HIGH[:5],.025)

def crossing(x,y):
    # Crossfall from west to east, with a shallow crest approaching the upper rim.
    west=8.88+.22*exp(-((x+21)/16)**2-((y-19)/9)**2)-.32*exp(-((x+1)/7.7)**2-((y-11.6)/3.8)**2)
    z=6.64+(west-6.64)*smooth((6.2-x)/12.4)
    z+=.34*smooth((y-10.8)/6.)*exp(-((x-2)/5)**2)
    z+=(west-z)*smooth((y-14.5)/6.8)
    # Leave a lip below the oblique plane, even along the low side of the rim.
    a,b,r,h,dx,dy=LOW
    limit=h+dx*(x-a)+dy*(y-b)-.42
    z+=.66*exp(-((x-1.62)/5.6)**2-((y-11.34)/3.65)**2)
    z-=.5*((z-limit)+((z-limit)**2+.18**2)**.5)*(1-smooth((hypot(x-a,y-b)-r+.08)/3.))
    return z+(level(x,y)-z)*smooth((x-5.95)/5.75)

def canopy(x,y):
    z=level(x,y)
    return z+(crossing(x,y)-z)*smooth((y-8.85)/2.22)*smooth((x-.1)/1.85)

def join_skins(front,back,line):
    # Two charts allow the low, projecting canopy to pass under the upper
    # glazing. Remove both end caps, welding the top AND the soffit.
    bm=bmesh.new()
    bm.from_mesh(front.data)
    bm.from_mesh(back.data)
    keys={(round(x,4),round(y,4)) for x,y in line}
    at={v for v in bm.verts if (round(v.co.x,4),round(v.co.y,4)) in keys}
    caps=[f for f in bm.faces if len(f.verts)==4 and all(v in at for v in f.verts)]
    assert len(caps)==2*(len(line)-1),(len(caps),len(line))
    bmesh.ops.delete(bm,geom=caps,context='FACES_ONLY')
    bmesh.ops.remove_doubles(bm,verts=list(at),dist=.00015)
    for e in list(bm.edges):
        if not e.link_faces:bm.edges.remove(e)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(front.data)
    bm.free()
    front.data.update()
    bpy.data.objects.remove(back,do_unlink=True)
    front['seam_sections']=len(line)
    return front

def sweep():
    # Keep the seaward end, the twin curves and the terrace contact from 06.
    p=spline([(-13.655,1.865),(-13.66,-1.90),(-12.84,-3.98),(-10.63,-4.98),(-6.75,-3.28),
       (-2.2,-1.42),(4.7,-.43),(10.55,-1.01),(14.02,-.92),(17.9,1.30),(20.75,4.6),
       (20,9.4),(16,14.5),(10.01,16.71),(7.42,17.51),(6.48,15.95),(5.07,15.095),(3.92,14.89),(2.78,15.10),(1.55,14.19),
       (-5,13.10),(-11.09,13.78),(-17.8,13.4),(-15.53,10.40),(-13.20,7.80),(-11.24,5.02),(-12.08,3.38)],32)
    # The joint starts within the lounge curb. The two exposed perimeter
    # traces terminate in the same wall at different levels on its west face.
    lower=arc(*LOW[:2],LOW[2]-.085,137,65,54)
    fore=arc(*LOW[:2],LOW[2]-.085,65,131-360,144)
    line=spline([lower[-1],(4.4,11.9),(5.12,13.2),(5.9,14.38),p[15*32]],18,False)
    inside=spline([fore[-1],(-1.5,11.78),(-2.8,12.73),p[20*32]],18,False)
    # Carry the roof past the last two panes and return under the east eave.
    corner=spline([p[12*32],p[13*32],(9.16,17.77),(8.38,18.92),(7.47,18.85),
                   (7.25,17.51),(6.97,16.82),line[-1]],16,False)
    outline=p[:13*32]+corner[16:-1]+line[::-1]+fore[1:]+inside[1:-1]+p[20*32:]
    front=_skin('Roof | continuous sweep',outline,[],canopy,.435,ivory,.235)
    # Follow each circular curb separately. No vertical face spans the gap.
    sea=spline([(-38.97,18.5),(-33.4,14.82),(-24.1,14.31),(-14,13.99),(-7.25,12.8),
        (-3.6,11.00),(-1.95,10.44),lower[0]],16,False)
    arc_end=arc(*HIGH[:2],HIGH[2]-.077,315,127,120)
    court=spline([arc_end[-1],(.19,21.37),(-2.95,21.57),(-6.48,22.51),(-10.11,23.99),
        (-15.31,26.02),(-21.31,28.44),(-26.16,30.97),(-30.54,34.69),(-33.45,37.67),
        (-35.94,38.65),(-41.51,38.06),(-41.15,32.15),(-40.36,25.55),sea[0]],16,False)
    outline=sea[:-1]+lower[:-1]+line+arc_end[:-1]+court[:-1]
    back=_skin('Crossing | west chart',outline,[],crossing,.435,ivory,.245)
    join_skins(front,back,line)
    rod('Roof | shaded edge',[(x,y,crossing(x,y)-.40) for x,y in court[:-1]+sea],.016,metal)
    # Terminate the two lines of glazing at the underside of their own roof.
    for ob in list(s.objects):
        if not ob.name.startswith(('Upper return.','Panorama.')):continue
        vs=ob.data.vertices if ob.type=='MESH' else [v for sp in ob.data.splines for v in sp.points]
        for v in vs:
            x,y,z=v.co[:3]
            if ob.name.startswith('Upper') and z>6.4 and (y<16.5 or (5.6<x<8.55 and y<18.51)):
                v.co.z=min(z,crossing(x,y)-.407)
            elif ob.name.startswith('Panorama') and z>2.41 and y<13.8:
                v.co.z=canopy(x,y)-.40

def build():
    assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_07'
    finish=bpy.data.materials['Twin wells | warm mineral render']
    for o in list(s.objects):
        if o.name in ('Twin wells | continuous shell','West crescent | roof','Edge shadow | West crescent | roof',
                      'Lounge | swept canopy') or o.name.startswith(('Lounge oculus','Atrium oculus')):
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.collections['38 / Joined wells and lower crescent'].name='38 / Portico and lower crescent'
    group('39 / Separate wells and continuous roof')
    for label,w,bottom in [('Lounge oculus',LOW,4.09),('Atrium oculus',HIGH,6.52)]:
        well(label,w,bottom)
        s.objects[label+' | cylinder'].data.materials[0]=finish
        # Set the glass and its muntins down inside the coping.
        for ob in s.objects:
            if ob.name.startswith((label+'.Glass',label+'.Ring',label+'.Spoke')):
                ob.location.z-=(.485 if w==LOW else .548)
    sweep()
    bpy.context.view_layer.update()
    s.frame_set(1)
    s.camera=s.objects['SITE_MATCH']
    s.name='Malibu • transverse roof 08'
    s['Stage']='08 / Two independent light wells, a transverse roof surface, and a lower crescent'
    s.render.filepath='//../previews/revision08/'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_08.blend'),compress=True,relative_remap=False)
if __name__=='__main__':build()
