"""Two aligned flights along a single back wall. All dimensions are metres."""
from studio import *
import random
import routes
from math import tau
from mathutils import noise

X0,X1=3.75,-4.62
Y=21.92
D=1.9
B,U=-4.68,4.72
N=27
A=(0.,18.5)
UP='21b / L1 to L2 • floating treads'
DOWN='21a / B1 to L1 • stairs'
LAND='21c / Stacked landings'
WALL='21d / Stairwell • stone lining'
POOL='21e / Water wall and basalt'
s=bpy.context.scene
def rm(o):bpy.data.objects.remove(o,do_unlink=True)
def lookup(n):return bpy.data.materials[n]

def mottled(name,c0,c1,scale,stretch=(1,1,1),rough=.54,bump=.004):
    m=mat(name,c0,rough)
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    def new(kind,x,y):
        n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    wire=t.links.new
    pos=new('NewGeometry',-1230,0)
    v=new('VectorMath',-1030,50);v.operation='MULTIPLY';v.inputs[1].default_value=stretch
    wire(pos.outputs['Position'],v.inputs[0])
    tex=new('TexNoise',-815,170)
    wire(v.outputs[0],tex.inputs[0]);tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=5
    tex.inputs['Roughness'].default_value=.61
    ramp=new('ValToRGB',-551,175)
    for e,c,p in zip(ramp.color_ramp.elements,(c0,c1),(.262,.75)):e.position=p;e.color=(*c,1)
    wire(tex.outputs[0],ramp.inputs[0]);wire(ramp.outputs[0],bs.inputs['Base Color'])
    grain=new('TexNoise',-750,-230);wire(v.outputs[0],grain.inputs[0]);grain.inputs['Scale'].default_value=scale*8
    b=new('Bump',-310,-230);b.inputs['Distance'].default_value=bump;b.inputs['Strength'].default_value=.33
    wire(grain.outputs[0],b.inputs['Height']);wire(b.outputs[0],bs.inputs['Normal'])
    return m

def floors():
    # Close the old circular cuts in the actual deck meshes before cutting the new stairwell.
    group(LAND)
    for n,lo,hi in [('01 | Main continuous slab',-.86,0.),('Upper gallery',4.14,U)]:
        deck=s.objects[n]
        for mod in list(deck.modifiers):
            assert mod.type=='BEVEL'
            deck.modifiers.remove(mod)
        plug=disk('Former void',*A,lo,4.32,hi-lo,deck.data.materials[0],n=112)
        mod=deck.modifiers.new('Close original opening','BOOLEAN');mod.operation='UNION'
        mod.solver='EXACT';mod.object=plug
        bpy.context.view_layer.objects.active=deck
        bpy.ops.object.modifier_apply(modifier=mod.name);rm(plug)
        cut(deck,box('Straight stair opening',((X0+X1)/2,Y,(lo+hi)/2),(X0-X1,D+.055,2),None))
        if hi>1:
            cut(deck,disk('Oculus light shaft',*A,lo-.4,2.316,2,None,n=128))
        else:
            for face in deck.data.polygons:
                if face.normal.z>.99:face.material_index=1
        bevel(deck,.024)
    for name in ('Edge shadow | 01 | Main continuous slab.001',):
        if s.objects.get(name):rm(s.objects[name])
    # Temporary site geometry used by 04 is removed along with both old arcs.
    for o in list(bpy.data.collections['21 / Atrium waterfall + circulation'].objects):rm(o)
    for z,h in [(0,.86),(U,.58)]:
        for x in (X1-.045,X0+.045):
            box('Landing | cut stone',(x,Y,z-h/2),(.09,D+.045,h-.014),stone,.006)
    # Clear front guard at the upper stair opening. One curved screen over the light well only.
    strip('Upper lightwell guard',arc(*A,2.336,n=128),U,U+1.015,clear,.018,.003,True)
    rod('Oculus | edging',[(x,y,U+1.015) for x,y in arc(*A,2.336,n=128)],.015,steel,True)
    box('Upper | gallery glass',((X0+X1)/2,20.918,U+.498),(X0-X1+.05,.021,1.03),clear,.005)
    box('Upper | gallery trim',((X0+X1)/2,20.918,U+1.012),(X0-X1+.068,.028,.023),steel,.006)
    box('Upper | short return',(X0+.038,Y,U+.5),(.026,1.996,1.03),clear,.006)
    box('Lower | side glass',((X0+X1)/2,20.914,.47),(X0-X1+.04,.015,.95),clear,.003)

def stairs():
    group(WALL)
    box('Atrium | recess backing',(-.52,23.047,1.78),(15.76,.192,13.05),joint,.003)
    # The west end of each run opens onto a separate landing.
    for inx in range(20):
        x=-8.40+.788*(inx+.5)
        for z0,z1 in [(B,-.03),(-.025,4.153),(4.16,8.31)]:
            box('Stair | limestone panel',(x,22.936,(z0+z1)/2),(.784,.053,z1-z0-.006),lining,.004)
    # Independent wall sockets and knife edges. No axial column, continuous stringer or riser.
    for label,col,z0,z1 in [('LOW',DOWN,B,0.),('HIGH',UP,0.,U)]:
        group(col)
        going=(X0-X1)/N
        for i in range(N):
            x=X0-(i+.5)*going
            z=z0+(i+1)*(z1-z0)/N
            h=.099 if label=='LOW' else .091
            tread=box('Flight.'+label+'.%02d'%(i+1),(x,Y,z-h*.5),(going+.016,D,h),stone,.009)
            tread['station']=i+1
            tread['level_m']=z
            tread.data.materials.append(under)
            for face in tread.data.polygons:
                if face.normal.z<-.9:face.material_index=1
            box('Tread | socket',(x,22.889,z-h*.55),(going-.027,.064,h*.74),joint,.004)
            box('Tread | dark inset',(x,21.92,z-h-.003),(going-.056,D-.105,.014),under,.006)
        if label=='LOW':
            def height(x):return B+.923+(X0-x)*(0.-B)/(X0-X1)
            a,b=X0+.06,X1-.08
            rod('B1 | wall rail',[(x,22.806,height(x)) for x in (a,b)],.031,steel,res=4)
            for k in range(9):
                x=a+(b-a)*(.023+.954*k/8)
                z=height(x)
                rod('B1 | bracket',[(x,22.804,z),(x,22.804,z-.069),(x,22.907,z-.069)],.012,steel)
                box('B1 | mounting plate',(x,22.901,z-.069),(.071,.018,.091),steel,.015)
    # Two prints, console and a small dish seen beside the stair in the reverse shot.
    group(WALL)
    bronze=mat('Gallery | dark patina',(.046,.026,.012),.31,.58)
    border=mat('Gallery | warm mat',(.63,.569,.456),.71)
    ink=mottled('Gallery | etchings',(.006,.002,.001),(.21,.127,.064),5,(1.,1.,.85))
    for x in (-6.73,-5.735):
        for y,w,d,m in [(22.84,.951,.084,bronze),(22.79,.858,.018,border),(22.776,.661,.014,ink)]:
            box('West print',(x,y,1.798),(w,d,w),m,.009)
    box('Gallery | console top',(-6.24,22.573,.979),(2.16,.612,.088),bronze,.016)
    for x in (-7.182,-5.298):box('Gallery | console side',(x,22.573,.47),(.18,.588,.943),bronze,.011)
    disk('Gallery | tray',-5.98,22.512,1.02,.216,.043,steel,.017)
    import planting
    batch=planting._Batch()
    planting._scrub(batch,Vector((-5.98,22.5,1.063)),.264,random.Random(964),30,7)
    batch.finish('Console | plant',bpy.data.collections[WALL],[lookup('Dume | '+k) for k,_ in planting._PALETTE])
    for x in [-7.48,-4.92,3.97]:
        disk('Hall | recessed trim',x,21.8,4.10,.109,.047,bronze,.004)
        disk('Hall | lit centre',x,21.8,4.091,.075,.013,lit,.003)
    for x in [-6.29,-2.42,.79]:
        area('Stair | wash',(x,20.52,3.94),(x,22.835,1.51),48 if x<-5 else 27,1.69,.77,(1.,.712,.391))
    area('Stair | slot',(-3.61,22.44,-1.15),(-1.64,22.85,-2.9),38,1.57,.24,(1.,.66,.242))

def waterfall():
    group(POOL)
    # The elliptical appearance in the reference comes from a low oblique view of a circular bed.
    r=2.23
    disk('Water bed',*A,-.007,2.352,.048,lining,.01,n=144)
    ring('Water bed | low rim',*A,2.174,2.338,0,359.997,.038,.061,stone,144,.015)
    disk('Water bed | shadow',*A,.04,2.18,.011,under,.002,n=112)
    # Only the rear half carries water. Stone edging stays below the descending handrail.
    path=arc(*A,r,1,179,124)
    strip('Atrium | curved retaining wall',path,.057,.631,lining,.165,.013)
    rod('Screen | catchment',[(x,y,.641) for x,y in path],.022,steel)
    for angle in range(1,180,7):
        a=radians(angle)
        x,y=r*cos(a),18.5+r*sin(a)
        rod('Screen | seam',[(x,y,.621),(x,y,4.166)],.004,steel)
    # Shallow moving-water appearance, transparent in troughs. Coordinates anchored to the model.
    film=mottled('Atrium | water film',(.083,.136,.101),(.466,.412,.281),3.7,(2.6,2.6,.52),.15,.014)
    film.surface_render_method='BLENDED'
    t=film.node_tree;l=t.links.new
    bs=t.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.4
    def node(key,x,y):
        ob=t.nodes.new('ShaderNode'+key);ob.location=(x,y);return ob
    tex=next(n for n in t.nodes if n.type=='TEX_NOISE')
    tr=node('BsdfTransparent',80,-299);mix=node('MixShader',359,58)
    fac=node('MapRange',-146,534)
    for j,num in enumerate([.412,.674,.938,.59],1):fac.inputs[j].default_value=num
    l(tex.outputs[0],fac.inputs[0]);l(fac.outputs[0],mix.inputs[0]);l(bs.outputs[0],mix.inputs[1]);l(tr.outputs[0],mix.inputs[2])
    out=t.nodes.get('Material Output');out.location=(621,30);l(mix.outputs[0],out.inputs[0])
    strip('Water screen',path,.646,4.156,film)
    rod('Screen | weir',[(x,y,4.116) for x,y in path],.032,steel)
    # Highlights break into narrow rivulets on the glass.
    shine=mat('Screen | highlights',(.816,.757,.539),.185,.16,.755,.08)
    rng=random.Random(331);u=rng.uniform
    vs=[];fs=[]
    for i in range(7860):
        a=u(.03,3.11);z=u(.656,4.09)
        h=min(4.109-z,u(.013,.144));w=u(.00071,.00262)
        k=len(vs)
        for j in range(4):
            t=j/3;ang=a+u(-.0017,.0017)
            for side in [-1,1]:
                b=ang+side*w*(.16+sin(t*pi)*.684)
                vs.append(((r-.005)*cos(b),18.5+(r-.005)*sin(b),z+t*h))
            if j:fs.append((k,k+1,k+3,k+2));k+=2
    mesh('Curtain | highlights',vs,fs,shine)
    # Light gravel, varied profiles and muted colour, batched by material.
    gravel=[mat('River stone '+str(i),c,.688) for i,c in enumerate([(.48,.379,.24),(.77,.7,.534),(.87,.824,.718),(.442,.391,.342),(.212,.143,.091)])]
    vs=[];fs=[];ids=[]
    for i in range(4960):
        a=u(0,tau);d=2.115*sqrt(rng.random());x=d*cos(a);y=d*sin(a)
        if abs(x)<.4 and abs(y)<.4:continue
        b=len(vs);m=rng.choice((0,0,1,1,1,2,2,2,3,4))
        w=u(.021,.067);h=w*u(.51,.94);q=u(.51,.996);ang=u(0,tau)
        for j in range(4):
            for k in range(7):
                a=k*tau/7+.255*j
                r=w*(.59,1.,.884,.417)[j]*u(.844,1.133)
                xx=r*cos(a);yy=r*q*sin(a)
                vs.append((x+xx*cos(ang)-yy*sin(ang),y+18.5+yy*cos(ang)+xx*sin(ang),.055+h*(-.61,.07,.63,1)[j]))
                if j:
                    p=b+(j-1)*7+k;v=b+(j-1)*7+(k+1)%7
                    fs.append((p,v,v+7,p+7));ids.append(m)
        fs.append(tuple(range(b+21,b+28)));ids.append(m)
    pebs=mesh('Palos | water-washed pebbles',vs,fs,smooth=True)
    for m in gravel:pebs.data.materials.append(m)
    pebs.data.polygons.foreach_set('material_index',ids)
    box('Totem base',(0,18.5,.277),(.798,.798,.552),basalt,.011)
    def twist(rows):
        vs=[];fs=[]
        for i,(x,y,z,w,d,a) in enumerate(rows):
            for b,c in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                vs.append((x+w*b*cos(a)-d*c*sin(a),y+w*b*sin(a)+d*c*cos(a),z))
            if i:
                for j in range(4):
                    k=i*4+j;l=i*4+(j+1)%4
                    fs.extend(((k-4,l-4,l),(l,k,k-4)))
        k=len(vs)-4;fs.extend(((3,2,1,0),(k,k+1,k+2,k+3)))
        mesh('Atrium | oxidised fin',vs,fs,basalt,.006,recalc=True)
    twist([(0,18.5,.55,.087,.11,.7),(-.116,18.47,1.115,.124,.095,.183),(.017,18.57,1.596,.125,.117,1.082),
           (-.113,18.47,2.087,.087,.155,.71),(-.038,18.47,2.583,.104,.107,.478),
           (.094,18.52,3.13,.094,.103,1.44),(.425,18.611,3.644,.015,.049,.4)])
    twist([(-.058,18.5,2.816,.064,.094,.144),(-.025,18.48,3.14,.074,.119,1.31),(-.34,18.574,3.854,.019,.04,.7)])
    area('Hall | reflected wash',(-2.69,20.83,.86),(-2.77,22.85,1.19),27,2.39,.23,(1.,.763,.508))
    area('Descending | step wash',(-4.72,21.621,-.638),(-4.06,22.92,.28),24,1.141,.24,(1.,.633,.34))
    area('Cove | amber grazing',(0.,19.84,.816),(0.,20.85,3.6),41,2.95,.155,(1.,.73,.38))
    area('Door | warm fill',(3.,18.4,-1.53),(4.,20.38,-3.),31,2.1,1.38,(1.,.823,.612))

def cam(name,loc,look,f,source=None):
    if source:
        o=s.objects[source].copy();o.data=o.data.copy();o.name=o.data.name=name
    else:
        o=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        o.data.clip_start=.033;o.data.clip_end=1900.;o.data.sensor_fit='HORIZONTAL'
    bpy.data.collections['00 / Cameras • film references'].objects.link(o)
    o.data.lens=f;o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o

def walks(up):
    path=[(-3.6,34.,0.),(-3.6,28.75,0.),(-3.59,27.29,.0)]
    if up:
        path.extend([(0.,25.45,0),(6.96,25.28,0),(8.60,24.55,0),(8.93,23.19,0),(8.,21.92,0),(5.96,Y,0),(X0,Y,0)])
        for i in range(1,N+1):path.append((X0+(X1-X0)*i/N,Y,i*U/N))
        path.extend([(x,y,U) for x,y in [(-6.32,Y),(-10.99,21.73),(-14.93,21.71),(-18,21.67),(-20.85,21.32),(-24,20.74)]])
    else:
        path.extend([(-6.83,25.827,0),(-9.19,25.16,0),(-9.725,24.065,0),(-9.46,22.173,0),(-8.61,21.485,0),
                     (-7.28,21.412,0),(-6.032,21.738,0),(-5.28,Y,0),(X1,Y,0)])
        for i in range(1,N+1):path.append((X1+(X0-X1)*i/N,Y,i*B/N))
        path.extend([(x,y,B) for x,y in [(4.56,Y),(5.228,21.725),(5.46,21.232),(5.46,20.4),(5.46,16.44),(5.46,12.42),(4.98,10.76),(3.99,9.82),(1.87,9.39),(-.5,9.37)]])
    return routes.Path(path).smooth(.322)

def atrium_accents():
    group('21f / Atrium • evening fixtures')
    for name,location,aim,power,w,h,color in [
        ('Prints',(-5.65,22.38,3.85),(-5.75,22.7,1.38),28,.34,.25,(1.,.73,.35)),
        ('Pebbles',(.82,20.4,2.78),(.12,18.25,.21),159,1.84,.3,(1.,.89,.65)),
        ('Landing',(-4.3,21.4,.58),(-4.8,21.8,.05),20,.65,.11,(1.,.76,.43)),
        ('Rivulets',(.3,20.89,1.09),(.05,22.81,2.83),39,2.1,.21,(1.,.9,.73)),
    ]:
        lamp=area('Evening | '+name,location,aim,power,w,h,color)
        lamp.hide_render=lamp.hide_viewport=True

def interior_light(scene,evening=True,atrium=False):
    # Saved scene opens in daylight. Reference stills use the film's lower interior exposure.
    scene.view_settings.exposure=-.635 if evening else .28
    scene.objects['Sun.WEST'].data.energy=.86 if evening else 5.21
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Strength'].default_value=.139 if evening else .486
    for lamp in bpy.data.collections['21f / Atrium • evening fixtures'].objects:
        lamp.hide_render=lamp.hide_viewport=not atrium
    scene.objects['Cove | amber grazing'].data.energy=123 if atrium else 41
    scene.objects['Descending | step wash'].data.energy=84 if atrium else 24
    scene.objects['Stair | wash'].data.energy=18 if atrium else 48

def refresh_paths():
    # Keep the original frame rate and velocity, regenerate only the two walk paths.
    def reuse(name,loc,aim,f):
        o=s.objects[name]
        o.animation_data_clear()
        o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        return o
    routes.install(s,reuse,walk=walks,walk_only=True)
    for n in ('WALK_GARAGE','WALK_SUITE','DRIVE_IN'):
        s.timeline_markers[n+' end'].frame=s.objects[n]['end_frame']
    s.frame_set(1)

def build():
    global stone,lining,joint,lit,under,steel,basalt,clear
    stone=mottled('Step | umber limestone',(.18,.134,.082),(.576,.482,.312),4.3,(1.7,.36,2.1))
    lining=mottled('Stair | champagne limestone',(.281,.212,.134),(.507,.413,.302),2.,(1.2,1.7,.37))
    joint=mat('Lining | recessed bronze',(.052,.032,.017),.56,.31)
    lit=mat('Gallery | lamp',(1.,.657,.266),.32,0,0,5.)
    under=mat('Step | honed underside',(.05,.032,.017),.59)
    steel=mat('Stair | brushed champagne',(.454,.393,.292),.327,.74)
    basalt=mat('Atrium | basalt',(.009,.008,.006),.325,.472)
    clear=mat('Stair | crystal',(.073,.089,.067),.151,.321,.983)
    floors()
    stairs()
    waterfall()
    s.objects['Toplight'].data.energy=165
    atrium_accents()
    cam('ATRIUM_MATCH',(-1.44,13.04,1.38),(-1.09,18.5,1.695),26.5,'ATRIUM')
    cam('FLOATING_DETAIL',(-6.18,17.92,1.13),(-1.62,22.,2.32),23.6)
    refresh_paths()
