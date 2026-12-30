"""20 • Exposed sandstone beds, tilted faces, collapse fans and cliff-top openings."""
from math import sin,cos,pi
from random import Random
import bpy
import numpy as np
from mathutils import noise
from shore17 import bend,ease
from studio import group,mesh

def rockface(s):
    # The sandstone steps run out on the right shoulder. Return each solid
    # well into the host rock so it remains attached as the bed dips away.
    faces=[];pts=[];index=[]
    run=Random(19653)
    r=run.uniform
    def bank(x,y,bottom,top,w,d,lean,dip,tilt,side,kind=0):
        start=len(pts)
        # Broken leading edge with two families of joints. Coordinates on
        # all rings advance anticlockwise as seen from above.
        cuts=[(-.51,.26),(-.48,.112),(-.41,.02),(-.28,.006),(-.12,-.014),(.04,.009),(.17,0),(.31,.028),(.44,.067),(.49,.17),(.51,.365),(.44,.81),(.16,1.),(-.39,.94),(-.52,.595)]
        corners=[]
        for i,(a,b) in enumerate(cuts):
            c,e=cuts[(i+1)%len(cuts)]
            n=7 if i in (1,2,3,4,5,6,7,8) else 4
            sk=r(-.013,.013)
            for j in range(n):
                t=j/n
                u=a+t*(c-a)
                v=b+t*(e-b)+sk*sin(pi*t)
                corners.append((u,v))
        m=len(corners)
        shelves=sorted([r(.054,.268),r(.32,.648),r(.754,.912)])
        width=r(.029,.088);skew=r(-.128,.136)
        cracks=[(r(-.425,.425),r(.01,.029),r(-.1,.1),r(.09,.292))for _ in range(int(w*.45+1))]
        def fb(x,y,z):
            return noise.fractal((x*.85,y*.8,z*.66),.66,2.12,4,noise_basis='PERLIN_NEW')
        levels=max(19,int((top-bottom)*2.5))
        for i in range(levels+1):
            t=i/levels
            a=np.interp(t,[0,.06,.216,.72,.9,.97,1],[.71,.92,1.015,.97,1.,1.-width,1.-width*2])
            u22=sin(pi*t)
            for j,(u,v) in enumerate(corners):
                X=x+w*a*u+lean*(t-.47)
                Y=y+d*(a*(v-.5)+.5)+tilt*(t-.46)+w*side*u
                Z=bottom+(top-bottom)*t+dip*(X-x)+(.092+.2*skew)*(Y-y)
                f=fb(X*.513,Y*.41,Z*.91)
                g=fb(X*1.74,Y*1.15,Z*1.77)
                layer=max(max(1-abs(t-a0-.031*u-.006*f)/.025,0) for a0 in shelves)
                joint=max(max(1-abs(u-c-(t-.5)*du-.011*g)/q,0)*h for c,q,du,h in cracks)
                Y+=min(1,max(0,1.1-3*v))*(joint+.212*layer+.37*f+.138*g)+u22*cos(u*4)*.273
                X+=.051*f+.019*g+.046*sin(Y*.33+Z*.537)
                Z+=.102*f+.026*g+.122*sin(.892*X-.42*Y)+.213*cos(.56*X+.72*Y)
                if not kind:
                    X+=1.712
                    Y+=.48+.411*sin(.851*Z+.167*X+1.15)+2.13*t+.79*u22*cos(X*.467)+.42*sin(.736*X+.099*Z)**12+.261*sin(2.31*Z+.32*X)**4
                    Z+=.331+.288*cos(X*.724)+.48*sin(X*.391)-.034*(Y-y-1)*t
                else:
                    Y+=1.38 if x<-48. else 3.458
                    Z-=.77
                pts.append((X,Y,Z))
                if i:
                    b=start+i*m+j
                    n=start+i*m+(j+1)%m
                    faces.append((b-m,n-m,n,b))
                    index.append(kind)
        faces.extend([tuple(range(start+m-1,start-1,-1)),tuple(range(len(pts)-m,len(pts)))])
        index.extend([kind,kind])
    # x, seaward edge, bottom, crest, width, depth, lateral drift,
    # bedding dip, forward fall and strike.
    for data in [
        (-36.94,-28.88,-25.9,-14.1,7.48,16.,-1.11,-.149,1.84,.224),
        (-31.47,-30.06,-26.1,-13.124,5.37,16.,-1.36,.091,.241,-.171),
        (-24.32,-28.65,-27.84,-11.846,8.713,15.23,-1.62,-.099,.43,.205),
        (-18.67,-26.3,-25.06,-12.42,3.76,15.44,.617,-.061,1.34,-.148),
        (-11.94,-27.019,-25.86,-13.67,10.347,15.81,1.11,.085,1.66,.133),
        (-4.415,-25.47,-25.834,-14.369,5.849,15.1,-1.643,-.248,-.19,.378),
        (1.877,-27.32,-26.12,-15.319,6.53,18.43,-1.61,-.173,1.56,-.281),
        (8.875,-29.8,-26.51,-15.942,8.67,16.88,-1.87,-.021,1.26,-.083),
        (18.81,-26.03,-24.546,-16.177,13.473,15.26,-1.2,.063,1.13,.353)]:
        bank(*data)
    # The shorter beds buttress the right beach spur and the exposed foot
    # of the large western ledge. Keep the intertidal crest clear.
    for data in [
        (-64.11,-31.31,-41.6,-29.3,9.22,11.67,2.74,.12,.28,-.242),
        (-56.683,-33.94,-42.5,-27.93,8.18,14.,1.46,.04,1.58,-.195),
        (-43.77,-39.81,-41.3,-31.83,13.48,13.9,-1.86,-.209,3.39,.276),
        (-32.422,-37.28,-40.41,-30.52,9.714,15.,.741,-.146,4.16,.043),
        (-23.86,-34.46,-42.84,-30.7,9.08,15.,1.5,.149,2.08,.274),
        (5.566,-42.07,-42.42,-34.38,8.65,15.,-.874,.11,2.57,-.204),
        (14.604,-44.58,-39.28,-29.34,12.18,14.6,-1.82,-.14,2.564,-.198)]:
        bank(*data,1)
    old=s.objects['Cove | exposed sandstone']
    old.hide_render=old.hide_viewport=True
    ob=mesh('Dume VII | jointed sandstone',pts,faces,bpy.data.materials['Cove | bedded sandstone'],smooth=True)
    ob.data.materials.append(bpy.data.materials['Cliff | mass'])
    ob.data.polygons.foreach_set('material_index',np.asarray(index,dtype=np.int32))
    ob.data.update()

def surface(s):
    for label in ('Cliff | mass','Cove | bedded sandstone'):
        bed=label.startswith('Cove')
        n=bpy.data.materials[label].node_tree.nodes
        n['Noise Texture'].inputs['Scale'].default_value=.387
        n['Noise Texture.001'].inputs['Scale'].default_value=1.06
        n['Noise Texture.003'].inputs['Scale'].default_value=.147
        n['Vector Math'].inputs[1].default_value=(1.267,.82,1.56)if bed else (.82,.84,1.036)
        n['Map Range'].inputs[1].default_value=.432
        n['Map Range'].inputs[2].default_value=.531
        n['Map Range.001'].inputs[1].default_value=-18.6 if bed else -24.
        n['Map Range.001'].inputs[2].default_value=-4.7
        n['Map Range.002'].inputs[1].default_value=-46.14
        n['Map Range.002'].inputs[2].default_value=-40.415
        n['Vector Math.002'].inputs[1].default_value=(.557,.68,2.17)
        n['Noise Texture.004'].inputs['Scale'].default_value=.085
        n['Mix (Legacy).003'].inputs[0].default_value=.354
        n['Mix (Legacy).004'].inputs[0].default_value=.522
        n['Mix (Legacy)'].inputs[0].default_value=.32
        n['Bump'].inputs['Distance'].default_value=.092
        n['Bump.001'].inputs['Distance'].default_value=.041
        n['Principled BSDF'].inputs['Emission Strength'].default_value=.356 if bed else .365
        n['Map Range.005'].inputs[1].default_value=.477 if not bed else .562
        n['Map Range.005'].inputs[2].default_value=.563 if not bed else .679
        n['Map Range.006'].inputs[1].default_value=.454
        n['Map Range.006'].inputs[2].default_value=.568
        n['Mix (Legacy).005'].inputs[2].default_value=(.721,.554,.358,1.)
        for e,c in zip(n['Color Ramp'].color_ramp.elements,[(.077,.034,.016),(.168,.085,.038),(.331,.151,.044),(.429,.212,.071),(.556,.312,.122),(.661,.432,.258)]):
            e.color=(*c,1.)
        for e,c in zip(n['Color Ramp.001'].color_ramp.elements,[(.014,.011,.005),(.04,.031,.009),(.078,.06,.019),(.124,.085,.033)]):
            e.color=(*c,1.)

def shelves(s):
    def shift(x,y,z):
        t=ease((-z-11.)/6.1)*ease((z+43)/10)*ease((-y-6.)/8.)
        h=ease((x+48)/12)*ease((32-x)/12.)
        v=ease((-z-15.)/6.)*ease((z+28)/4.)
        y+=t*h*(1.67+1.72*v)+t*ease((x-6)/9)*ease((36-x)/9)*ease((z+41.)/12)*2.98
        y-=t*ease((z+41.)/12)*ease((-z-20.4)/9.32)*(1.83+.73*np.sin(x*.173))
        # Deep recesses below the tidal cap meet an inclined talus fan
        # which terminates before the foreshore.
        apron=ease((z+47.24)/5.64)*ease((-z-29.)/8.)*ease((-y-8)/13.)
        y+=apron*(.81+.37*np.cos(x*.27))*np.maximum(0,-y-24)*.263
    for k in ('Headland | erosion study','Shore outcrops','Dume | fractured bedding',
              'Dume IV | salt scrub and sage','Dume • coastal chaparral','Dume V | scrub belts','Cove | cliff sage'):
        bend(s.objects[k],shift)
    # Lift the shrub over the sixth buttress back to the former screen height.
    def crest(x,y,z):
        a=ease((.66-abs(x-7.186))/.27)*ease((.98-abs(y-.46))/.45)*ease((1.-abs(z+7.99))/.49)
        z+=a*.112
    bend(s.objects['Dume • coastal chaparral'],crest)
    def gap(x,y,z):
        g=ease((8.7-abs(x+9.01))/4.8)*ease((y+12.)/6.)*ease((4.-y)/2.)*ease((-z-2.1)/2)
        z-=.563*g
    for key in ('Dume IV | salt scrub and sage','Dume V | scrub belts','Cove | cliff sage','Dume • coastal chaparral'):
        bend(s.objects[key],gap)
    # A vein of coarse ochre detritus on the spur just west of the
    # buttresses. It is part of the existing rock, not an extra decal.
    land=s.objects['Headland | erosion study']
    m=land.data.materials[0].copy()
    m.name='Dume VII | scree'
    n=m.node_tree.nodes
    n['Map Range'].inputs[1].default_value=.515
    n['Map Range'].inputs[2].default_value=.593
    n['Mix (Legacy).004'].inputs[0].default_value=.283
    n['Noise Texture.003'].inputs['Scale'].default_value=.218
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.279
    n['Vector Math'].inputs[1].default_value=(.88,.86,.9)
    n['Noise Texture'].inputs['Scale'].default_value=.298
    land.data.materials.append(m)
    p=land.data.polygons
    xyz=np.empty((len(p),3),dtype=np.float32)
    idx=np.empty(len(p),dtype=np.int32)
    p.foreach_get('center',xyz.ravel())
    p.foreach_get('material_index',idx)
    x,y,z=xyz.T
    g=((x+9.4)/5.7)**2+((z+7.45)/6.02)**2
    idx[(idx==0)&(g<1.+.32*np.sin(1.31*x+.57*z)+.34*np.sin(2.03*z))&(y<4)]=len(land.data.materials)-1
    p.foreach_set('material_index',idx)
    land.data.update()

def apply():
    s=bpy.context.scene
    group('61 / Headland • lithology')
    shelves(s)
    rockface(s)
    surface(s)
    bpy.context.view_layer.update()

def night():
    for name in ['Cove | bedded sandstone','Dume VII | scree']:
        bpy.data.materials[name].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.002
