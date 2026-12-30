"""Reconstruct the two oblique cylinders, roof ribbon and the fork at the planter."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from math import sin,cos,exp,pi,tau
from studio import bpy,mesh,arc,group,rod,box,spline,strip,mat,Vector
from roof05 import _skin
import views06
s=bpy.context.scene
M=bpy.data.materials
ivory=M['Ivory | roof']
warm=M['Canopy | lime render']
metal=M['Oculus | patinated aluminium']
pane=M['Oculus | diffusing glass']
glass=M['Court | shaded glazing']
# centre, outside radius, height at axis, and slopes of the rim plane
LOW=(1.10,8.60,2.92,8.25,.155,-.053)
HIGH=(3.92,18.35,3.56,9.87,.203,-.045)
def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)

def well(name,params,z0):
    x,y,r,h,dx,dy=params
    def plane(x1,y1):return h+(x1-x)*dx+(y1-y)*dy
    # The wall, sill and glass are cut by the same plane. The changes in
    # thickness are modelled in section with a single hollow revolving shell.
    profiles=[(r,z0),(r,None),(r+.034,None),(r+.034,None),(r-.29,None),(r-.29,None),(r-.29,z0)]
    gaps=[0.,-.124,-.124,.0,0.,-.122,0.]
    n=144;verts=[];faces=[];rings=len(profiles)
    for i in range(n):
        a=tau*i/n
        for j,(rad,z) in enumerate(profiles):
            u,v=x+rad*cos(a),y+rad*sin(a)
            verts.append((u,v,z if z!=None else plane(u,v)+gaps[j]))
        for j in range(rings):
            k=(j+1)%rings;t=(i+1)%n
            faces.append((i*rings+j,t*rings+j,t*rings+k,i*rings+k))
    body=mesh(name+' | cylinder',verts,faces,ivory,.023)
    body.data.materials.append(M['Warm white | concrete'])
    for f in body.data.polygons:
        k=f.index%rings
        f.use_smooth=k in (0,2,4,5)
        if k==5:f.material_index=1
    body['centre']=(x,y,h);body['radius']=r
    def at(rad,a,z):
        u,v=x+rad*cos(a),y+rad*sin(a)
        return (u,v,plane(u,v)+z)
    for rad,z,w in [(r-.294,-.051,.056),(r*.38,-.061,.052)]:
        rod(name+'.Ring',[at(rad,i*tau/n,z) for i in range(n)],w,metal,True,3)
    for i in range(6):
        a=i*pi/3+.256
        rod(name+'.Spoke',[at(rad,a,-.063) for rad in (r*.38,r-.286)],.049,metal,res=3)
    vs=[at(0,0,-.09)]+[at(r-.275,i*tau/n,-.09) for i in range(n)]
    mesh(name+'.Glass',vs,[(0,i+1,(i+1)%n+1) for i in range(n)],pane)
    rod(name+' | inner reveal',[at(r-.292,i*tau/n,z0-plane(*at(r-.292,i*tau/n,0)[:2])+.07) for i in range(n)],.033,metal,True)

def crescent():
    # Bring the west leaf into the rear half of the cylinder. The entire
    # seaward arc stays exposed instead of bisecting it with a horizontal seam.
    a,b,r=HIGH[:3]
    sweep=arc(a,b,r-.078,202,56,73)
    outer=(spline([(-38.97,18.5),(-33.4,14.82),(-24.1,14.31),(-14,13.99),(-7.25,12.8),
          (-3.33,12.48),(-1.,13.26),sweep[0]],12,False)[:-1]+sweep+
          spline([sweep[-1],(6.43,22.64),(4.52,24.15),(2.06,24.88),(-2.35,24.28),(-7.8,25.3),(-16,28.26),
          (-22.7,31.87),(-28.2,36.68),(-30,40.39),(-37.97,39.93),(-41.51,38.06),
          (-41.15,32.15),(-40.36,25.55),(-38.97,18.5)],12,False)[1:-1])
    def top(x,y):
        return 8.88+.22*exp(-((x+21)/16)**2-((y-19)/9)**2)-.32*exp(-((x+1)/7.7)**2-((y-11.6)/3.8)**2)
    west=_skin('West crescent | roof',outer,[],top,.523,ivory,.58)
    rod('Edge shadow | West crescent | roof',[(x,y,top(x,y)-.49) for x,y in outer],.016,metal,True)
    # Recut the portico where the rear well shifted. Keep a recessed, separate leaf over the entry.
    p=spline([(-34.7,32.7),(-16.8,21.6),(-8.1,19.9),(-2.32,21.51),(2.5,23.31),(6.67,22.61),
              (8.32,18.83),(8.7,16.23),(11.87,20.53),(10.99,26.93),(6.68,30.59),(.9,29.77),
              (-6.8,29.44),(-14.26,30.33),(-22.26,33.73),(-30,39.43),(-34.24,39.73)],10)
    under=_skin('Approach | portico canopy',p,[],lambda x,y:8.585,.32,M['Warm white | concrete'],.83)
    mod=under.modifiers.new('Roof rebate','BOOLEAN')
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=west
    bpy.context.view_layer.objects.active=under
    bpy.ops.object.modifier_apply(modifier=mod.name)
    rod('Approach | recessed joint',[(x,y,8.31) for x,y in p],.017,metal,True)

def level(x,y):
    # One skin from the gap between the two wells, around the immediately
    # seaward well, to the low projecting nose. No sloping plate laid over it.
    sag=1.41*smooth((3.09-x)/15.55)*smooth((6.61-y)/5.8)-.286*smooth((-8-x)/5)*smooth((2-y)/3)
    sag+=1.02*smooth((-x+2)/15.1)*smooth((y-1.58)/3.82)*(1-.51*smooth((y-6)/6))
    swell=.13*exp(-((x-5.26)/6.6)**2)-.14*exp(-((x-13.77)/4.19)**2)
    sweep=smooth((y-2.57+.055*(x-7))/9.36)
    shoulder=2.163*sweep*(1-smooth((x-4.4)/15.75))*smooth((x-5.4+.695*(y-6.))/2.65+.86*smooth((y-10)/4.1))
    # Raise the nose gently and extend the trough before the edge turns upward.
    turn=.145*exp(-((x+10.40)/2.97)**2)*smooth((.87-y)/3.41)
    turn-=.407*exp(-((x+2.10)/4.12)**2)*smooth((2.1-y)/3.8)
    return 4.54-sag+swell*smooth((6.-y)/5.5)+shoulder+turn

def front():
    # A round nose with a slightly falling upper arris. Rear edge rises into the neck.
    p=spline([(-13.655,1.865),(-13.66,-1.90),(-12.84,-3.98),(-10.63,-4.98),(-6.75,-3.28),
       (-2.2,-1.42),(4.7,-.43),(10.55,-1.01),(14.02,-.92),(17.9,1.30),(20.75,4.6),
       (20,9.4),(16,14.5),(10.01,16.71),(7.42,17.51),(6.48,15.95),(5.07,15.095),(3.92,14.89),(2.78,15.10),(1.55,14.19),
       (-5,13.10),(-11.09,13.78),(-17.8,13.4),(-15.53,10.40),(-13.20,7.80),(-11.24,5.02),(-12.08,3.38)],32)
    skin=_skin('Lounge | swept canopy',p,[arc(LOW[0],LOW[1],LOW[2]-.085,n=144)],level,.435,warm,.235)
    # Keep the entire area light below the lowered soffit at its seaward corner.
    s.objects['Bounce'].location.z=3.14
    # The previous flat interior soffit poked out through the new eave.
    # Keep the timber lining and trim its perimeter to the underside.
    for name in ('Soffit | west return','Gallery fascia','West gallery wall'):
        ob=s.objects[name]
        for v in ob.data.vertices:
            x,y,z=v.co
            if name=='Soffit | west return':
                v.co.z=min(z,level(x,y)-.41-(3.29-z))
            elif z>3.21:v.co.z=min(z,level(x,y)-.34)
            elif name=='Gallery fascia':v.co.z=min(z,level(x,y)-.56)
    # Trim the panorama wall and its mullions to the new soffit.
    for o in list(s.objects):
        if not o.name.startswith('Panorama.'):continue
        verts=o.data.vertices if o.type=='MESH' else [v for sp in o.data.splines for v in sp.points]
        for v in verts:
            x,y,z=v.co[:3]
            if z>2.41 and y<13.8:v.co.z=level(x,y)-.40
    for x,y,r in [(-8.345,1.71,.62),(12.83,2.19,-.28),(13.44,4.50,-.51),(14.26,6.60,-.56)]:
        vent=box('Lounge clerestory',(x,y,level(x,y)+.048),(.86 if x<0 else .65,1.39,.103),metal,.022,r)
        ux=(level(x+.55,y)-level(x-.55,y))/1.1
        uy=(level(x,y+.55)-level(x,y-.55))/1.1
        vent.rotation_euler.x=uy*cos(r)-ux*sin(r)
        vent.rotation_euler.y=-(ux*cos(r)+uy*sin(r))
    # Return the displaced flat lid to the underside of the west gallery.
    from studio import slab
    slab('Link soffit',spline([(-22.55,14.44),(-18.17,12.9),(-14.22,12.95),(-8.1,13.65),(-7.5,16.4),(-17,18),(-23.6,17.8)],9),3.96,4.22,M['Warm white | concrete'],.041)
    # Continue the smoked return behind the taper to the underside of the
    # floating balcony. The ceiling stops inside this glazing line.
    wall=spline([(-19.06,13.35),(-17.48,11.07),(-15.82,9.48),(-14.33,7.28),
        (-12.61,5.32),(-11.56,4.48),(-10.33,4.25),(-9.32,4.96),(-8.24,6.86)],10,False)
    strip('Garden | return glazing',wall,.0,
          lambda x,y:4.91+.49*smooth((x+17)/8),glass,.045)
    for x,y in wall[::22]:
        rod('Garden | joint',[(x,y,level(x,y)-1.01),(x,y,4.91+.49*smooth((x+17)/8))],.018,metal)
    # The middle leaf is above the long shadow slot. It curves around the lower drum.
    edge=[(-21.42,14.39),(-15.79,8.93),(-11.91,4.16),(-9.41,3.98),(-7.54,5.74),(-3.14,5.66),
          (-.6,5.47),(1.65,5.16),(3.26,5.86),(4.17,7.17),(4.4,8.50),(4.12,9.94),
          (2.65,11.67),(.84,12.46),(-3.91,13.54),(-14.9,15.10)]
    def mid(x,y):return 5.24+.92*smooth((x+16)/21)+.072*smooth((x-1.18)/3.64)
    _skin('Lounge | intermediate visor',spline(edge,14),[arc(LOW[0],LOW[1],LOW[2]-.102,n=144)],mid,.301,ivory,.245)
    face=spline([(-19.41,13.71),(-15.36,9.64),(-11.69,4.56),(-9.49,4.48),(-7.44,6.16),(-3.03,6.07),(-.4,5.79),
          (1.23,5.64),(3.09,6.25),(3.98,7.80),(4.06,9.09),(3.62,10.23),(.84,12.16)],12,False)
    strip('Lounge | recessed clerestory',face,lambda x,y:level(x,y)-.08,lambda x,y:mid(x,y)-.27,glass,.038)
    for x,y in face[::14]:
        rod('Clerestory | jamb',[(x,y,level(x,y)-.03),(x,y,mid(x,y)-.275)],.017,metal)
    for x,y in [(-9.1,7.52),(-3.1,5.8)]:
        box('Lounge | inset vent',(x,y,mid(x,y)-.46),(.57,.29,.185),ivory,.03,-.26)

def falling_edge():
    # This is a narrow fascia over a tapered wall, never a walkable deck.
    path=spline([(-20.81,12.23,0.),(-20.11,11.69,.709),(-18.72,10.10,1.29),
        (-17.31,8.45,1.824),(-15.78,5.93,2.425),(-14.81,4.26,2.81),
        (-14.18,3.06,3.072),(-13.86,2.51,3.207),(-13.53,2.13,level(-13.53,2.13)-.016),
        (-13.13,1.9,level(-13.13,1.9)-.008)],14,False)
    curves=[];walls=[];sides=[]
    for i,(x,y,z) in enumerate(path):
        t=(Vector(path[min(i+1,len(path)-1)][:2])-Vector(path[max(0,i-1)][:2])).normalized()
        n=Vector((-t.y,t.x))
        w=.24+.18*smooth((i/len(path)-.684)/.27)
        a,b=x+w*n.x,y+w*n.y
        curves.extend([(x,y,z-.43),(x,y,z),(a,b,z),(a,b,z-.43)])
        walls.extend([(x+.058*n.x,y+.058*n.y,-.052),(x+.058*n.x,y+.058*n.y,z-.412),
                      (a,b,z-.412),(a,b,-.052)])
        if i:
            j=4*i
            sides.extend((j+k-4,j+(k+1)%4-4,j+(k+1)%4,j+k) for k in range(4))
    j=len(curves)-4
    sides.extend([(0,1,2,3),(j,j+1,j+2,j+3)])
    mesh('Garden | falling arris',curves,sides,ivory,.027,recalc=True)
    # Begin the wall only where the cap has risen above the terrace.
    trim=next(i for i,p in enumerate(path) if p[2]>.456)
    wallfaces=[(i+k-4,i+(k+1)%4-4,i+(k+1)%4,i+k) for i in range(4,len(walls)-4*trim,4) for k in range(4)]
    j-=4*trim
    wallfaces.extend([(0,1,2,3),(j,j+1,j+2,j+3)])
    slate=mat('Garden | shaded limestone',(.061,.061,.063),.87)
    mesh('Garden | triangular screen',walls[4*trim:],wallfaces,slate,.009,recalc=True)
    join=spline([(-13.22,1.99,2.822),(-12.49,2.265,2.76),(-11.6,2.57,2.767),
       (-10.42,3.14,2.94),(-9.07,3.61,3.33)],8,False)
    strip('Garden | soffit reveal',[(x,y) for x,y,z in join],-.02,lambda x,y:level(x,y)-.397,slate,.12,.01)

def build():
    assert bpy.app.background and bpy.path.basename(bpy.data.filepath)=='Malibu_05.blend'
    for o in list(bpy.data.collections['35 / Twin daylight wells and laminar roofs'].objects):
        bpy.data.objects.remove(o,do_unlink=True)
    for name in ['West | curved return','Water crown','Link soffit']:
        if s.objects.get(name):bpy.data.objects.remove(s.objects[name],do_unlink=True)
    group('36 / Two pitched roof drums')
    well('Lounge oculus',LOW,4.09)
    well('Atrium oculus',HIGH,6.52)
    # Turn the upper glazing in behind the rear drum. Keep the step onto the
    # gallery unobstructed and leave the stairwell's floor opening unchanged.
    for o in list(s.objects):
        if not o.name.startswith('Upper return.'):continue
        vs=o.data.vertices if o.type=='MESH' else [v for sp in o.data.splines for v in sp.points]
        for v in vs:
            x,y,z=v.co[:3]
            if y>=21.4:continue
            target=15.2+.96*smooth((x-6.91)/1.82)
            v.co.y=y+max(0,target-y)*smooth((x+2.5)/4.56)
            if z>6.5:
                v.co.z-=1.78*smooth((x+.36)/1.68)*(1.-smooth((x-5.9)/1.9))
    # Trim the concealed edge of the guest roof to the rear light well.
    from studio import cut,disk
    cut(s.objects['East roof | perimeter'],disk('Shaft cutter',HIGH[0],HIGH[1],7.92,HIGH[2]-.12,.98,None,n=144))
    group('37 / Continuous roof and recessed fascia')
    crescent()
    front()
    falling_edge()
    views06.cameras(s)
    bpy.context.view_layer.update()
    s.frame_set(1)
    s.camera=s.objects['EXT_NEAR']
    s.render.filepath='//../previews/revision06/'
    s.name='Malibu • roof study 06'
    s['Stage']='06 / Twin glazed drums, continuous canopy, intermediate leaf and non-walkable terrace edge'
    root=Path(__file__).resolve().parents[1]
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_06.blend'),compress=True,relative_remap=False)

if __name__=='__main__':build()
