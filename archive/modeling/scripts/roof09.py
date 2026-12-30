"""Refit the long eaves, front lip and east shoulder, using the 08 topology."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from math import exp,cos,sin,atan
from studio import bpy,Vector,group,box,mat
from roof06 import smooth,level,metal
from roof08 import crossing as old_high, canopy as old_low
s=bpy.context.scene

def rail(x,points):
    # Hermite interpolation with averaged tangents in metres.
    if x<=points[0][0]:return points[0][1]
    if x>=points[-1][0]:return points[-1][1]
    def slope(i):
        return ((points[i+1][1]-points[i-1][1])/(points[i+1][0]-points[i-1][0])
                if 0<i<len(points)-1 else 0)
    for i,((a,b),(c,d)) in enumerate(zip(points,points[1:])):
        if x<=c:
            t=(x-a)/(c-a)
            return b+(d-b)*smooth(t)+(c-a)*t*(1-t)*(slope(i)*(1-t)-slope(i+1)*t)

def blend(a,b,u):return a+(b-a)*smooth(u)

def ledge(x):
    return rail(x,[(-23,14.31),(-14,13.99),(-9,13.24),(-7.25,12.80),
                   (-5,11.84),(-3.6,11.18),(-1.85,10.56),(-.3,10.36),(1.5,10.57),(4.,11.36)])

def shoulder(x):
    return rail(x,[(-3,7.21),(2,7.20),(5,7.07),(8,6.88),(10.2,6.76),(12.5,6.48),
                   (15.2,5.97),(18,5.35),(21.7,4.64)])

def high(x,y):
    # Ease the drop across the whole glass frontage. Keep its recessed rear
    # crest high so that the sea horizon and the lower court leaf stay put.
    h=rail(x,[(-30,8.48),(-17,8.01),(-13.8,7.855),(-9.2,7.745),(-6,7.62),
            (-3.5,7.46),(-1.8,7.295),(0.,7.17),(2.0,7.18),(4.,7.14)])
    crest=8.88+.22*exp(-((x+21)/16)**2-((y-19)/9)**2)
    z=blend(h,crest,(y-ledge(x))/7.8)
    z=blend(z,shoulder(x),(x-1.15)/4.95)
    return blend(old_high(x,y),z,(x+25.)/7.3)

def front_delta(x,y):
    # Signed vertical corrections on the exposed rim, fading towards the
    # glazing. The terrace strip meets the unmodified end behind the nose.
    outer=rail(x,[(-16.,0.),(-13.62,-.10),(-12.45,-.205),(-11.32,-.137),(-9.,.01),
                  (-6.72,.117),(-4.34,.125),(-3.14,.124),(-1.94,.061),(-.74,-.047),
                  (.46,-.166),(1.67,-.268),(2.87,-.338),(5.25,-.344),(7.6,-.319),
                  (10,-.298),(12.3,-.292),(13.9,-.23),(17.,0),(22.,0)])
    inner=rail(x,[(-15,0),(-12.65,-.30),(-11.46,-.135),(-10.3,.038),(-9,.074),(-7.7,-.135),
                  (-6.48,-.12),(-4,-.048),(-1.4,-.018),(1,-.053),(3.67,-.117),(7,-.14),(17,-.13),(21,0)])
    f=blend(outer,inner,(y+.9)/5.8)
    f*=(1-smooth((y-6.2)/3.6))*smooth((x+17)/3.4)*(1-smooth((-x-12.)/1.6)*smooth((y-.1)/1.62))
    # Shape the far boundary of the nose independently of the leading edge.
    lip=rail(x,[(-15,0),(-13.65,-.133),(-13.36,-.119),(-12.73,.096),(-12.23,.28),
               (-11.69,.35),(-11.,.30),(-10,.30),(-9,.22),(-8.2,.135),(-7.6,.105),
               (-6.45,.081),(-4.,.054),(-2,.051),(1.6,.05),(3.7,.028),(6.,0)])
    f+=lip*smooth((y+.8)/2.95)*(1-smooth((y-6.15)/4.65))
    f+=rail(x,[(-13.8,0),(-11.3,.047),(-7.15,.025),(-3.42,.095),(-1.98,.102),
              (0.,.071),(3.,.037),(7,.022),(13,.0)])*(1-smooth((y+.45)/4.26))
    return f

def low(x,y):
    old=level(x,y)
    # Recover the undisturbed sea slab before building a single smooth rise.
    wave=smooth((y-2.57+.055*(x-7))/9.36)
    old-=2.163*wave*(1-smooth((x-4.4)/15.75))*smooth((x-5.4+.695*(y-6.))/2.65+.86*smooth((y-10)/4.1))
    u=old+front_delta(x,y)
    start=7.64-5.3*smooth((x-3.95)/9.5)
    end=11.07+3.62*smooth((x-2.30)/5.15)+.43*smooth((x-7.4)/5.)
    t=(y-start)/(end-start)
    # The shoulder levels out briefly before curving up behind the lower well.
    q=.34*smooth(t/.36)+.66*smooth((t-.31)/.69)
    eased=blend(smooth(t),q,.78*smooth((x-3.85)/2.3)*(1-smooth((x-8.)/3.6)))
    z=u+(high(x,y)-u)*eased
    return blend(level(x,y)+front_delta(x,y),z,(x-.1)/2.05)

def visor_delta(x,y):
    return rail(x,[(-16.,.0),(-13.7,-.095),(-11.7,.018),(-9,.055),(-6,-.024),
              (-3,-.025),(0,.02),(2.7,.078),(4.4,.1)])

def points(ob):
    if ob.type=='MESH':return ob.data.vertices
    return [v for sp in ob.data.splines for v in sp.points]

def main_sheet():
    # The two charts overlap only behind the west glass. Classify them by
    # their 08 elevations there. Move top and soffit by the same amount.
    shell=s.objects['Roof | continuous sweep']
    def recut(v,upper):
        x,y,z=v.co[:3]
        if x< -25:return
        if upper:
            d=.325*exp(-((x+3.21)/1.56)**2)*smooth((-x-.95)/.88)
            d*=1-smooth((y-10.65)/3.9)
            v.co.y+=d
            v.co.z+=high(x,y+d)-old_high(x,y)
        else:
            v.co.z+=low(x,y)-old_low(x,y)
    for v in shell.data.vertices:
        x,y,z=v.co
        # Both formulae coincide across the welded joint.
        upper=(x<=2.28 and z>6.4 and y>10.2)
        recut(v,upper)
    for v in points(s.objects['Roof | shaded edge']):recut(v,True)
    shell.data.update()
    # Scribe the top of the timber screen along the actual underside.
    ob=s.objects['Suite screen']
    inverse=ob.matrix_world.inverted()
    for v in ob.data.vertices:
        p=ob.matrix_world@v.co
        if p.z>7.:
            p.z=high(p.x,p.y)-.404
            v.co=inverse@p
    for ob in list(s.objects):
        if ob.name in ('Garden | falling arris','Garden | triangular screen'):
            for v in points(ob):
                x,y,z=v.co[:3]
                if z>1.95:v.co.z+=front_delta(x,y)*smooth((x+15.)/1.34)
        if ob.name.startswith('Upper return.'):
            for v in points(ob):
                x,y,z=v.co[:3]
                if z>6.28 and -24<x<8.55 and y<18.51:
                    v.co.z=high(x,y)-.405
        if ob.name.startswith('Panorama.'):
            for v in points(ob):
                x,y,z=v.co[:3]
                if z>2.41 and y<13.8:v.co.z=low(x,y)-.40
        if ob.name.startswith(('Lounge | intermediate visor','Lounge | recessed clerestory','Clerestory | jamb')):
            vs=points(ob)
            for j,v in enumerate(vs):
                x,y,z=v.co[:3]
                if 'visor' in ob.name or j>=len(vs)//2:v.co.z+=visor_delta(x,y)
                else:v.co.z+=front_delta(x,y)
        if ob.name.startswith('Lounge | inset vent'):
            ob.location.z+=visor_delta(*ob.location.xy)
        if ob.name in ('Soffit | west return','Gallery fascia','West gallery wall','Garden | soffit reveal'):
            for v in points(ob):
                x,y,z=v.co[:3]
                if z>1.8:v.co.z+=front_delta(x,y)

def vent(ob,surface):
    x,y=ob.location.xy
    ob.location.z=surface(x,y)+.043
    r=ob.rotation_euler.z
    u=(surface(x+.4,y)-surface(x-.4,y))/.8
    v=(surface(x,y+.4)-surface(x,y-.4))/.8
    ob.rotation_euler.x=atan(v*cos(r)-u*sin(r))
    ob.rotation_euler.y=-atan(u*cos(r)+v*sin(r))

def sill():
    # Restore the silhouette of the low light well in the sea elevation.
    # Keep the curb at exactly its old plan location and retain the foot at the visor.
    body=s.objects['Lounge oculus | cylinder']
    rise=.238
    for v in body.data.vertices:
        if v.co.z>6.0:v.co.z+=rise
    c=list(body['centre'])
    c[2]+=rise
    body['centre']=c
    body.data.update()
    for o in s.objects:
        if o.name.startswith(('Lounge oculus.Glass','Lounge oculus.Ring','Lounge oculus.Spoke')):
            o.location.z+=rise

def detailing():
    # Small rectangular lights just under the projecting edge.
    lamp=s.objects['Lounge | inset vent']
    lamp.location=(-7.62,5.37,5.134)
    lamp.scale=(3.58,1.38,.94)
    lamp.rotation_euler.z=.18
    lamp.rotation_euler.y=-.044
    lamp=s.objects['Lounge | inset vent.001']
    lamp.location=(-1.89,5.49,5.447)
    # Short, low-profile roof vents following the fall, visible on both long bands.
    bronze=mat('Vent | dark nickel',(.15,.121,.093),.44,.39)
    for x,y in [(-13.04,15.75),(-11.64,15.82),(-10.22,15.78)]:
        ob=box('West | small vent',(x,y,0),(.63,.38,.080),metal,.018,.35)
        vent(ob,high)
    for x,y,width in [(-3.465,1.24,.76),(-1.39,1.4,.81),(.21,2.56,.63),(2.3,2.37,1.3)]:
        ob=box('Eave | flush bronze slot',(x,y,0),(width,.29,.058),bronze,.009,.23)
        vent(ob,low)
        ob.location.z-=.022
    # Shift the east row up the shoulder and align to its sweep.
    for j,(x,y,r) in enumerate([(12.96,7.36,1.51),(13.10,9.17,1.29),(12.77,10.64,1.18)]):
        ob=s.objects['Lounge clerestory.%03d'%(j+1)]
        ob.location.xy=(x,y)
        ob.rotation_euler.z=r
        ob.scale.xy=(.68,1.61)
        vent(ob,low)
    # Raking sunlight projects the separate drum and visor onto the same slope.
    sun=s.objects['Sun.WEST']
    d=Vector((1.715,.812,-1.)).normalized()
    sun.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sun.data.angle=.020
    sun.data.energy=3.75/-d.z

def build():
    assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_08'
    group('40 / Eave details')
    main_sheet()
    for ob in list(s.objects):
        if ob.name.startswith('Lounge clerestory'):vent(ob,low)
    sill()
    detailing()
    s.name='Malibu • roof profile 09'
    s['Stage']='09 / Fair west lip, intermediate eave and seaward sweep'
    s.frame_set(1)
    s.camera=s.objects['EXT_NEAR']
    s.render.filepath='//../previews/revision09/'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build/Malibu_09.blend'),compress=True,relative_remap=False)

if __name__=='__main__':build()
