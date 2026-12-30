"""West court from the paired EXT_NEAR / F032 views, in world metres."""
from studio import *
import planting,random
from math import exp
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
get=lambda n:s.objects[n]
material=lambda n:bpy.data.materials[n]
white=material('Ivory | roof')
warm=material('Warm white | concrete')
metal=material('Brushed aluminium')
soil=material('Planting | mass')

def smooth(t):
    x=min(1,max(0,t))
    return x*x*(3-2*x)

def grade():
    ground=get('Headland | erosion study')
    before=BVHTree.FromObject(ground,bpy.context.evaluated_depsgraph_get())
    # The footing emerges from an eroded bench; the saddle rises behind the bridge.
    for v in ground.data.vertices:
        x,y,z=v.co
        a=smooth((x+56)/7)*smooth((-x-22.5)/7)*smooth((y+13)/10)*smooth((16-y)/9)
        if not a:continue
        target=-3.32-3.07*exp(-((x+39.1)/7.75)**2)+.38*sin(x*1.13+y*.39)+.23*sin(y*1.54-x*.6)
        target+=.43*exp(-((x+40.12)/1.6)**2)-.31*exp(-((x+43.4)/2.3)**2)-.42*exp(-((x+37.5)/2.05)**2)
        target-=.767*exp(-((x+45.57)/2.03)**2-((y-3.58)/4)**2)
        target+=.37*exp(-((x+41.31)/1.37)**2-((y-1.26)/2.3)**2)
        target+=.14*max(0,y-3)+.16*max(0,-x-47)
        v.co.z+=a*min(0,target-z)
    ground.data.update()
    bpy.context.view_layer.update()
    after=BVHTree.FromObject(ground,bpy.context.evaluated_depsgraph_get())
    # Transfer the original patch of chaparral by the actual change in ground level.
    down=Vector((0,0,-1))
    cache={}
    def delta(i,j):
        if (i,j) not in cache:
            src=Vector((i/2,j/2,12))
            p,q=(b.ray_cast(src,down,80)[0] for b in (before,after))
            cache[i,j]=q.z-p.z if p and q else 0
        return cache[i,j]
    for name in ['Dume • coastal chaparral','Coastal scrub']:
        data=get(name).data
        for v in data.vertices:
            x,y,z=v.co
            if not (-57<x<-21 and -14<y<17):continue
            i,j=int(2*x//1),int(2*y//1)
            u,t=2*x-i,2*y-j
            v.co.z+=(1-t)*((1-u)*delta(i,j)+u*delta(i+1,j))+t*((1-u)*delta(i,j+1)+u*delta(i+1,j+1))
        data.update()

def fieldstone():
    m=mat('Court | local fieldstone',(.29,.21,.134),.81)
    t=m.node_tree
    def node(typ,x,y):
        n=t.nodes.new('ShaderNode'+typ)
        n.location=(x,y)
        return n
    bs=t.nodes.get('Principled BSDF')
    link=t.links.new
    coords=node('NewGeometry',-1240,0).outputs['Position']
    noise=node('TexNoise',-1020,100)
    link(coords,noise.inputs[0])
    for k,v in (('Scale',1.85),('Detail',6.),('Roughness',.715)):noise.inputs[k].default_value=v
    stone=node('TexVoronoi',-1020,-235)
    stone.inputs['Scale'].default_value=2.1
    link(coords,stone.inputs[0])
    mix=node('MixRGB',-740,80)
    mix.inputs[0].default_value=.28
    link(noise.outputs[0],mix.inputs[1])
    link(stone.outputs['Color'],mix.inputs[2])
    ramp=node('ValToRGB',-460,150).color_ramp
    for i,(pos,c) in enumerate([(.245,(.059,.051,.041)),(.41,(.165,.132,.105)),(.512,(.32,.25,.17)),(.61,(.46,.414,.348)),(.73,(.66,.564,.47))]):
        e=ramp.elements[i] if i<2 else ramp.elements.new(pos)
        e.position=pos;e.color=(*c,1)
    r=next(n for n in t.nodes if n.type=='VALTORGB')
    link(mix.outputs[0],r.inputs[0]);link(r.outputs[0],bs.inputs['Base Color'])
    b=node('Bump',-238,-217)
    b.inputs['Distance'].default_value=.078;b.inputs['Strength'].default_value=.76
    link(mix.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
    return m

def basin():
    group('12 / Pool and west court')
    for o in list(s.objects):
        if o.name.startswith(('Infinity pool','Pool datum','Pool stone plinth','Pool | overflow channel','Pool.Step','Pool stair','Stair spandrel','Stone rail','Pool landing','West approach')):
            bpy.data.objects.remove(o,do_unlink=True)
    # The broad white face is the infinity edge. The paving and two short parapets sit higher.
    contour=[(-49.3,4.31),(-46.1,3.95),(-38.91,.29),(-34.37,1.62),(-31.47,3.66),(-31.29,5.82),(-32.76,9.4),(-36.1,12.62),(-42.6,12.04),(-47.92,9.26)]
    front=spline(contour,14)
    wet=spline([(-49.01,4.56),(-46.06,4.19),(-38.91,.503),(-34.39,1.84),(-31.78,3.74),(-33.72,5.19),(-38.35,6.64),(-43.61,7.74),(-47.67,7.46)],14)
    shell=slab('Infinity pool',front,-3.60,-1.34,white)
    cut(shell,slab('Pool cutter',wet,-3.08,-.75,None))
    bevel(shell,.035)
    # The rear side of the pool is lit by the shallow water. Its coping is not part of the water.
    water=material('Pool | mass')
    bs=water.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.208
    bs.inputs['Specular IOR Level'].default_value=.178
    bs.inputs['Emission Color'].default_value=(.011,.436,.527,1)
    bs.inputs['Emission Strength'].default_value=.72
    for node in water.node_tree.nodes:
        if node.type=='BUMP':node.inputs['Distance'].default_value=.052
    slab('Pool datum',wet,-1.43,-1.35,material('Pool | mass'))
    floor=slab('Sand court | surround',front,-1.365,-.57,warm)
    opening=spline([(-51,2),(-47,-1),(-36,-2),(-29.1,2.5),(-31.08,4.3),(-33.63,5.43),(-38.35,6.85),(-43.61,7.96),(-47.7,7.73),(-49.1,5.1)],14)
    cut(floor,slab('Sunken waterline',opening,-2,1,None))
    floor.data.materials.append(material('Travertine | mass'))
    for f in floor.data.polygons:
        if f.normal.z>.9:f.material_index=1
    bevel(floor,.043)
    stone=fieldstone()
    plinth=[(-39.9+(x+39.9)*.979,5.5+(y-5.5)*.961) for x,y in front]
    slab('Pool stone plinth',plinth,-9.35,-3.585,stone,.048)
    rod('Pool stone | top reveal',[(x,y,-3.634) for x,y in plinth],.04,stone,True)
    strip('Court | rear parapet',spline([(-49.17,5.1),(-48.49,7.52),(-47.64,9.66),(-45.07,11.34),(-42.57,11.89)],12,False),-.6,-.035,white,.27,.043)
    # Shaded reveal on the west stop, and mottling of the outer masonry.
    reveal=mat('Pool | dark outlet',(.112,.135,.124),.42,.2)
    box('Pool | outfall',(-48.73,4.109,-1.66),(.663,.316,.606),reveal,.041,.024)
    # End returns of the overflow trough.
    for x,y,rot in [(-49.15,4.91,.12),(-31.45,4.03,-.34)]:
        box('Pool | end stop',(x,y,-1.30),(.46,1.21,1.75),white,.058,rot)
    for i in range(4):
        box('Pool.Step',(-34.66-.39*i,4.01,-1.52-.245*i),(.42,1.74,.24),white,.02)
    for i in range(4):
        box('Pool landing',(-39.05,10.61+.4*i,-.57+(i+1)*.1425-.145),(3.19,.425,.29),warm,.016)
    # Recess the main floor locally. The bridge carries four broad garden steps.
    deck=get('01 | Main continuous slab')
    for mod in list(deck.modifiers):
        if mod.type=='BEVEL':deck.modifiers.remove(mod)
    cut(deck,slab('Court | deck cut',[(-52,-2),(-29.1,-2),(-29.1,9.5),(-35.2,11.35),(-40.8,12.15),(-52,12.15)],-2,.9,None))
    bevel(deck,.065)
    for ob in s.objects:
        if ob.name.startswith('Edge shadow | 01 | Main continuous slab'):
            for sp in ob.data.splines:
                for p in sp.points:
                    if p.co.x < -28.9 and p.co.y<12.2:p.co.z-=.64*smooth((-p.co.x-28.9)/2.3)
    def level(x,y):return -.877+.877*smooth((x+30.26)/4.43)
    path=spline([(-31.73,4.08),(-30.16,5.04),(-28.49,7.06),(-26.9,10.40),(-25.62,12.10),(-24.5,12.61),(-23.35,12.56)],12,False)
    # Watertight ruled slab with matched stations, not a flat card over the ravine.
    vv=[];ff=[]
    for i,(x,y) in enumerate(path):
        t=i/(len(path)-1)
        q,r=-35.78+12.95*t,11.7+3.21*t
        vv.extend([(a,b,level(a,b)+dz) for dz in (-.795,.012) for a,b in ((x,y),(q,r))])
        if i:
            j=i*4
            for a,b in ((0,1),(1,3),(3,2),(2,0)):ff.append((j+a-4,j+b-4,j+b,j+a))
    j=len(vv)-4
    ff.extend([(0,1,3,2),(j,j+1,j+3,j+2)])
    mesh('Court | rising bridge',vv,ff,warm,.039,recalc=True)
    strip('Court | curved nosing',path,lambda x,y:level(x,y)-.79,lambda x,y:level(x,y)+.107,white,.168,.033)
    rod('Court | edge bead',[(x,y,level(x,y)+.1) for x,y in path],.038,metal)
    for i in range(4):
        x=-31.28+i*.61
        box('West approach',(x,7.53+.42*i,-.57+.1425*(1+i)-.424),(.628,2.31,.848),white,.018)

def garden():
    col=group('13 / Lower garden and stair')
    for name in ['Terrace planter','Planter infill','Terrace planter.001','Planter infill.001']:
        bpy.data.objects.remove(get(name),do_unlink=True)
    bronze=mat('Court | weathered brass',(.363,.245,.124),.374,.64)
    tread=mat('Court | honed limestone',(.26,.226,.19),.54)
    # Equal run along the walking line. The winding upper flight lands next to the west gallery.
    pts=[Vector(p) for p in spline([(-40.33,8.78),(-41.57,10.4),(-42.98,13.6),(-43.21,16.46),(-42.83,18.76),(-41.28,20.54),(-38.7,21.79)],24,False)]
    length=[0.]
    for p,q in zip(pts,pts[1:]):length.append(length[-1]+(q-p).length)
    n=31
    edges=[[],[]]
    for i in range(n+1):
        dist=length[-1]*i/n
        k=next(j for j in range(1,len(pts)) if length[j]>=dist-1e-6)
        base=pts[k-1].lerp(pts[k],(dist-length[k-1])/(length[k]-length[k-1]))
        d=(pts[k]-pts[k-1]).normalized()
        for j in (0,1):
            edges[j].append(tuple(base+Vector((-d.y,d.x))*(1.091-2.182*j)))
        if i:
            z=-.57+5.29*i/n
            xy=[edges[0][-2],edges[1][-2],edges[1][-1],edges[0][-1]]
            slab('Pool stair',xy,z-.49,z-.054,tread,.014)
            slab('Garden | stair nosing',xy,z-.061,z,tread,.012)
    for side,path in enumerate(edges):
        line=spline([(*v,-.57+5.29*i/n+(.73 if side else .46)+.21*smooth((i-18)/9)) for i,v in enumerate(path)],4,False)
        wall=mesh('Stair spandrel',[(x,y,z+dz) for x,y,z in line for dz in (-1.426,0.)],[(i,i+1,i+3,i+2) for i in range(0,len(line)*2-2,2)],white,smooth=True)
        m=wall.modifiers.new('Parapet','SOLIDIFY')
        m.thickness=.193;m.offset=0
        bevel(wall,.03)
        rod('Stone rail',line,.058,white)
    # Anchor the uppermost winding step into the landing under both nosings.
    slab('Garden | stair landing',[edges[0][-1],edges[1][-1],(-37.48,20.88),(-37.6,23.24),(-39.22,23.36)],4.244,4.715,warm,.028)
    # Return behind the stair, then the low poolside planter with its shaded vine.
    strip('Garden | curved pier',spline([(-38.11,18.74),(-38.08,17.14),(-37.14,15.68),(-35.03,14.7),(-32.07,14.4)],12,False),-.74,4.38,white,.34,.04)
    garden=spline([(-37.19,8.93),(-36.1,8.35),(-33.68,8.47),(-31.77,9.89),(-30.42,13.55),(-32.23,14.31),(-36.43,14.13),(-37.39,11.77)],8)
    slab('Garden | soil',garden,-.655,.91,soil)
    strip('Garden | curved seat',garden,-.689,1.07,white,.219,.037,True)
    for i in (0,9,18,25):
        x,y=garden[i]
        disk('Garden | inlay',x,y,.06,.15,.107,metal,.009)
    x,y=-37.96,8.69
    disk('Court | palm barrel',x,y,-.58,1.565,1.75,bronze,.036,96)
    disk('Court | soil',x,y,1.165,1.402,.04,soil)
    for z in (-.51,.83,.904,1.162):rod('Court | hoop',[(a,b,z) for a,b in arc(x,y,1.549,n=96)],.028,bronze,True)
    trunk=get('Palm | bole.002')
    sp=trunk.data.splines[0]
    prev=sp.points[-1].co.xyz.copy()
    for j,p in enumerate(sp.points):
        u=j/(len(sp.points)-1)
        p.co.xyz=Vector((x+1.45*u+.41*u*u,y+.25*sin(pi*u),1.17+10.93*u))
    trunk.data.bevel_depth=.128
    tip=sp.points[-1].co.xyz.copy()
    for name in ('Palm | leaves.002','Dume • palm crowns'):
        for v in get(name).data.vertices:
            if v.co.x<-32 and v.co.y<15:v.co=tip+(v.co-prev)*.735
        get(name).data.update()
    # Vine trained above the curved pier, with hanging leafy tips at the edge.
    rng=random.Random(4209)
    u=rng.uniform
    batch=planting._Batch()
    for i in range(31):
        base=Vector((u(-36.66,-32.57),u(9.31,13.81),.90))
        planting._scrub(batch,base,u(.41,1.08),rng,23,rng.choice((1,2,7)))
    root=Vector((-34.7,13.16,.78))
    for j in range(29):
        p=root+Vector((u(-.4,.4),u(-.2,.2),0))
        q=Vector((u(-38.12,-29.2),u(13.17,14.24),u(4.47,5.68)))
        pts=[Vector(v) for v in spline([p,p+Vector((.3,.12,1.64)),p.lerp(q,.68)+Vector((0,0,.5)),q,q+Vector((.01,-.39,-u(.42,1.37)))],5,False)]
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            batch.stem(a,b,.048-.0019*i,.046-.0019*i)
            if i>6:planting._scrub(batch,b,u(.21,.56),rng,11,rng.choice((0,1,2,7)))
    batch.finish('Garden | bay, sage and climber',col,[material('Dume | '+name) for name,_ in planting._PALETTE])
    orange=mat('Court | vermilion',(.69,.075,.012),.34,.36)
    for x,z in [(-22.02,2.96),(-21.68,2.34)]:
        box('Garden | lacquer',(x,14.2,z/2),(.117,.24,z),orange,.018)
        box('Garden | lacquer',(x+.116,14.2,z),(.354,.24,.11),orange,.018)
    fascia=spline([(-38.1,17.3),(-32,14.8),(-23,14.28),(-12.8,14.35),(-5.3,12.5),(-1.6,12.05)],9,False)
    strip('West | opaque balcony fascia',fascia,4.145,5.291,white,.194,.035)
    rod('West | gallery coping',[(x,y,5.305) for x,y in fascia],.032,white)
    strip('West | curved return',spline([(-24.8,13.8),(-21.14,12.26),(-18.4,10.01),(-15.51,5.31),(-13.34,3.52)],10,False),.02,1.042,white,.167,.031)

def build():
    grade()
    basin()
    garden()
