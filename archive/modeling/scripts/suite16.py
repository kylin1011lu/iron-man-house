"""A freestanding bed and the west window sitting room, using the existing upper slab.

The turn of the bed and the furniture sizes are inferred from BEDROOM_CLEAR.
The eye point is independent of the saved BEDROOM and WALK_SUITE cameras.
"""
from math import cos, sin, pi, exp, sqrt, atan2
from mathutils import Vector
import bpy
import studio as st

F=4.72
PREFIX='West suite | '
def xyz(p):
    return (p[0],p[1],F+p[2])

def block(n,p,d,m,r=.008,angle=0.):
    return st.box(PREFIX+n,xyz(p),d,m,r,angle)

def roundel(n,x,y,z,r,h,m,b=.003):
    return st.disk(PREFIX+n,x,y,z+F,r,h,m,b,48)

def rail(n,path,r,m,loop=False):
    return st.rod(PREFIX+n,[xyz(p) for p in path],r,m,loop,1)

def form(n,vs,fs,m):
    return st.mesh(PREFIX+n,[xyz(p) for p in vs],fs,m,smooth=True)

def surface(n,nx,ny,func,m,thickness=.0):
    vs=[func(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]
    fs=[(a,a+1,a+nx+2,a+nx+1) for j in range(ny) for i in range(nx)
        for a in [j*(nx+1)+i]]
    obj=form(n,vs,fs,m)
    if thickness:
        mod=obj.modifiers.new('Selvedge','SOLIDIFY')
        mod.thickness=thickness
        mod.offset=0.
    return obj

def finish(n,c,rough=.55,metal=0,glow=0,grain=None,bump=.0,sheen=.0):
    """Object independent mapping in metres keeps fabric and timber at room scale."""
    m=st.mat(PREFIX+n,c,rough,metal,glow=glow)
    t=m.node_tree
    bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED')
    bs.inputs['Sheen Weight'].default_value=sheen
    def add(kind,x,y):
        nd=t.nodes.new(kind)
        nd.location=(x+bs.location.x,y+bs.location.y)
        return nd
    if grain or bump:
        pos=add('ShaderNodeNewGeometry',-1100,80)
        def noise(scale,h):
            nd=add('ShaderNodeTexNoise',-620,h)
            nd.inputs['Scale'].default_value=scale
            nd.inputs['Detail'].default_value=3.5
            nd.inputs['Roughness'].default_value=.68
            return nd
        if grain:
            vec=add('ShaderNodeVectorMath',-850,100)
            vec.operation='MULTIPLY'
            vec.inputs[1].default_value=grain
            t.links.new(pos.outputs['Position'],vec.inputs[0])
            nd=noise(1.,100)
            t.links.new(vec.outputs[0],nd.inputs['Vector'])
            ramp=add('ShaderNodeValToRGB',-330,100)
            a,b=ramp.color_ramp.elements
            a.position=.27;b.position=.73
            a.color=(*[q*.66 for q in c],1);b.color=(*[min(1,q*1.24) for q in c],1)
            t.links.new(nd.outputs[0],ramp.inputs[0])
            t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        if bump:
            nd=noise(370.,-280)
            t.links.new(pos.outputs['Position'],nd.inputs['Vector'])
            bp=add('ShaderNodeBump',-300,-280)
            bp.inputs['Strength'].default_value=.29
            bp.inputs['Distance'].default_value=bump
            t.links.new(nd.outputs[0],bp.inputs['Height'])
            t.links.new(bp.outputs[0],bs.inputs['Normal'])
    return m

def finishes():
    return dict(
        wood=finish('Vertical walnut',(.15,.065,.032),.33,grain=(28,28,.88),bump=.00025),
        ebony=finish('Ebonised ash',(.033,.020,.014),.35,grain=(11,11,.65)),
        bronze=finish('Satin bronze',(.43,.243,.104),.31,.83),
        dark=finish('Black enamel',(.014,.015,.018),.25,.46),
        hide=finish('Saddle leather',(.087,.039,.020),.395,grain=(4,4,5),bump=.0007),
        linen=finish('Washed flax',(.69,.59,.45),.72,grain=(7,7,8),bump=.0012,sheen=.23),
        cotton=finish('Cotton percale',(.81,.75,.625),.71,bump=.00082,sheen=.24),
        sand=finish('Clay velvet',(.264,.123,.065),.61,bump=.001,sheen=.34),
        wool=finish('Umber wool',(.102,.041,.018),.88,grain=(10,7,9),bump=.0018,sheen=.25),
        tape=finish('Woven border',(.285,.155,.074),.82,bump=.0016,sheen=.21),
        rug=finish('Cut pile',(.235,.199,.152),.95,grain=(13,5,12),bump=.002,sheen=.2),
        shade=finish('Parchment',(.94,.7,.39),.7,glow=1.65,bump=.00022),
        inset=finish('Opal',(.96,.72,.475),.36,glow=3.8),
        marble=finish('Veined stone',(.61,.535,.425),.26,grain=(2.,11.,4.),bump=.00024),
        panel=finish('Smoked mirror',(.28,.245,.196),.11,.91),
        ceramic=finish('Celadon',(.112,.223,.207),.19),
        petal=finish('Poppy',(.81,.114,.014),.60,sheen=.18),
        leaf=finish('Sage',(.087,.124,.037),.52),
    )

def pillow(n,x,y,z,depth,width,h,tilt,turn,m,piping,phase):
    # A stuffed envelope, pinched at the four corners. The two faces share a
    # seam. Compression folds fade inwards from the casing.
    def point(u,v,side=1):
        q=(1-u*u)*(1-v*v)
        xx=depth*.5*u*(1-.032*v*v)
        yy=width*.5*v*(1-.034*u*u)
        corner=.044*(u*v)**4*sin(phase+3*u+5*v)
        ripple=.021*cos(4*u-2*v+phase)+.012*sin(5*v+phase)
        ridge=(.022*sin(22*v+7*u+phase)+.01*sin(41*v-5*u))*abs(u)**6
        ridge+=(.015*sin(24*u-3*v)+.009*sin(45*u+2*v+phase))*abs(v)**7
        a=q**.39
        zz=(h*.52+ridge*1.25+ripple)*side*a+corner+(1-a)*(.012*sin(4*v+3*u+phase)+ridge*.38)
        zz+=.009*sin(9*v-2*u+phase)*a
        tx=xx*cos(tilt)-zz*sin(tilt)
        tz=zz*cos(tilt)+xx*sin(tilt)
        return x+tx*cos(turn)-yy*sin(turn), y+yy*cos(turn)+tx*sin(turn),z+tz
    nx,ny=38,56
    vs=[];faces=[];idx={}
    for side in [1,-1]:
        for j in range(ny+1):
            for i in range(nx+1):
                if side==1 or (0<i<nx and 0<j<ny):
                    idx[i,j]=len(vs)
                    vs.append(point(2*i/nx-1,2*j/ny-1,side))
        for j in range(ny):
            for i in range(nx):
                f=(idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1])
                faces.append(f if side>0 else f[::-1])
    form(n,vs,faces,m)
    seam=[point(2*i/nx-1,-1) for i in range(nx)]+[point(1,2*j/ny-1) for j in range(ny)]
    seam+=[point(1-2*i/nx,1) for i in range(nx)]+[point(-1,1-2*j/ny) for j in range(ny)]
    rail('Rolled piping',seam,.0029,piping,True)

def cover(M):
    # Flat centre, rolled arris and gravity-driven drop beyond the mattress.
    # Both blankets use the same rounded bed profile to avoid double edges.
    def fall(t):
        if t<=0:return t,0.
        a=min(pi*.5,t/.112)
        return .112*sin(a)+max(0,t-.176)*.065,.112*(1-cos(a))+max(0,t-.176)
    def drape(u,v,throw=False):
        t=2*v-1
        y=1.99*t+.023*sin(12*u+4*v)+.014*sin(18*u+v)
        length=2.67-3.23*u
        if throw:
            length=-.531+1.34*u+.037*t+.024*sin(t*4)+.027*cos(t*9)
        a,d=fall(.045-length)
        b,e=fall(abs(y)-1.346)
        x=-25.835-a
        y=(1.346+b)*(1 if t>=0 else -1)
        dx=max(0,d);dy=max(0,e)
        s=length
        q=t*1.99
        # Low-amplitude drape gathers, a folded top and wandering ridges.
        r=.011*sin(7*s+3*q+.73*sin(8*q))+.008*sin(11*q-3*s+.5*sin(11*s))
        r+=.011*cos(17*s+6*q+1.4*cos(3*q))+.006*sin(23*q-14*s+.8*sin(16*s))
        r+=.008*sin(31*s-4*q+.42*cos(15*q))+.004*cos(45*q+15*s)
        # Short creases radiating from the near edge and from the turned fold.
        r+=.004*sin(61*s+8*q+3*cos(4*q+s))+.003*sin(82*q+20*s+4*sin(7*s))
        for a,b,c,k in ((1.24,-.65,.74,1.42),(1.56,.4,-.24,1.12),(.484,-.077,-.26,.63),
                        (2.02,.088,-.4,1.008),(1.14,.847,-.04,.48),(.33,1.18,.33,.37)):
            distance=s-a+c*(q-b)+.051*sin(6*q+s)
            r+=.036*exp(-((q-b)/k)**2)*(exp(-(distance/.033)**2)-.56*exp(-((distance-.067)/.043)**2))
        r+=.041*exp(-((s-2.23-.074*sin(4*q))/.115)**2)
        r+=.050*exp(-((s-1.68+.24*q+.14*sin(3*q))/.18)**2)
        r+=.025*exp(-((s-.86+.31*q)/.074)**2)
        x-=dx*(.076*sin(16*q)+.028*sin(34*q+4*d))
        y+=dy*(.081*sin(11*s+.9)+.038*cos(34*s+3*e))
        z=.713+r*(1-.46*max(dx,dy))-sqrt(d*d+e*e-.77*min(d,e)**2)
        if throw:
            f=.064+.012*cos(14*q+1.9*sin(5*s))+.006*sin(28*s+7*q+2*sin(11*q))
            f+=.014*(1+cos(14*s+4*q+1.22*sin(7*q+3*s)))
            k=max(0,min(1,d/.115));l=max(0,min(1,e/.115))
            x-=k*f;y+=(1 if t>=0 else -1)*l*f
            z+=f*(1-max(k,l))+.025
        return x,y+24.12,z
    surface('Duvet',128,148,lambda u,v:drape(1-u,v),M['cotton'],.069)
    for v in [0.,1.]:
        rail('Folded hem',[drape(i/128,v) for i in range(129)],.010,M['linen'])
    plaid=surface('Folded foot blanket',104,160,lambda u,v:drape(u,v,True),M['wool'],.034)
    plaid.data.materials.append(M['tape'])
    for p in plaid.data.polygons:
        i=p.index%104
        if i in (4,7,8,9,94,95,96,99):p.material_index=1

def bedside(M):
    # The partition is independent of the outer shell. Leave the original
    # end of the walk unobstructed beside the new bed.
    block('Veneered screen',(-22.52,24.12,.91),(.23,4.81,1.82),M['ebony'],.038)
    for i in range(12):
        y=21.9325+i*.398
        block('Quarter cut panel',(-22.649,y,.927),(.043,.393,1.742),M['wood'],.006)
        block('Back panel',(-22.399,y,.926),(.028,.392,1.746),M['wood'],.006)
    block('Cornice',(-22.521,24.12,1.822),(.26,4.81,.012),M['bronze'],.003)
    for i in range(5):
        block('Padded head rail',(-22.742,24.12+(i-2)*.616,.859),(.158,.613,.94),M['hide'],.051)
    block('Carpet',(-24.68,24.12,.008),(4.94,4.46,.016),M['rug'],.007)
    for i in [-1,1]:
        for j in (0,.045,.059):
            block('Carpet edge',(-24.68+i*(2.349-j),24.12,.016),( .011,4.442,.002),M['tape'],.0007)
    block('Recessed plinth',(-24.32,24.12,.111),(2.63,2.44,.191),M['ebony'],.055)
    block('Platform',(-24.32,24.12,.249),(3.17,2.899,.108),M['wood'],.039)
    block('Spring mattress',(-24.32,24.12,.427),(3.05,2.82,.257),M['cotton'],.095)
    block('Feather bed',(-24.32,24.12,.587),(3.05,2.83,.117),M['linen'],.052)
    cover(M)
    for k in [-1,1]:
        pillow('Rear bolster',-23.105,24.12+k*.701,1.004,.791,1.377,.374,.986,k*.055,M['linen'],M['cotton'],k*3.)
        pillow('Down pillow',-23.398,24.12+k*.672,.858,.737,1.285,.303,.254,k*.084,M['cotton'],M['linen'],k*.85)
        y=24.12+k*1.958
        block('Nightstand',(-23.068,y,.459),(.786,.761,.353),M['wood'],.019)
        for dz in (.383,.543):
            block('Drawer',(-23.467,y,dz),(.026,.72,.153),M['ebony'],.008)
            block('Finger pull',(-23.486,y,dz+.039),(.012,.185,.009),M['bronze'],.002)
        block('Bedside marble',(-23.076,y,.65),(.819,.786,.035),M['marble'])
        x=-22.922
        roundel('Lamp foot',x,y,.669,.135,.023,M['bronze'])
        roundel('Lamp stem',x,y,.691,.012,.286,M['dark'])
        roundel('Silk drum',x,y,.964,.159,.197,M['shade'],.005)
        for z in (.961,1.161):roundel('Shade trim',x,y,z,.16,.005,M['bronze'],.002)
        st.area(PREFIX+'Night light',xyz((x,y,.948)),xyz((x-.13,y,.65)),7.,.27,.26,(1.,.55,.24))
        block('Folio',(-23.289,y-.076,.691),(.24,.338,.046),M['ebony'],.005,.12)
        block('Leaves',(-23.289,y-.076,.709),(.226,.325,.028),M['linen'],.002,.12)
        block('Book cloth',(-23.289,y-.076,.724),(.236,.333,.005),M['hide'],.002,.12)
    pillow('Accent cushion',-23.779,23.699,.963,.52,.707,.233,.822,.081,M['sand'],M['linen'],1.26)
    pillow('Accent cushion',-23.758,24.485,.927,.48,.735,.229,.728,-.145,M['sand'],M['linen'],2.75)

def sitting(M):
    # Open-backed leather sling and ottoman, anchored to the existing upper slab.
    x,y=-27.68,20.08
    turn=-.674
    def local(u,v,h):
        return x+cos(turn)*u-sin(turn)*v,y+sin(turn)*u+cos(turn)*v,h
    for k in [-1,1]:
        def frame(n,uv,r,m):
            rail(n,st.spline([local(k*d,v,z) for d,v,z in uv],6,False),r,m)
        frame('Chair runner',[(.42,-.495,.023),(.402,-.345,.478),(.405,-.215,.456),
            (.412,.268,.351),(.444,.516,.016)],.026,M['ebony'])
        frame('Back rail',[(.399,-.361,.451),(.404,-.426,.761),(.409,-.543,1.021)],.021,M['ebony'])
        frame('Bent arm rail',[(.424,-.412,.628),(.502,-.232,.637),(.483,.18,.646),
              (.453,.304,.59),(.444,.339,.378)],.016,M['bronze'])
        frame('Leather grip',[(.498,-.224,.635),(.492,-.045,.641),(.479,.195,.645)],.023,M['hide'])
    for y0,z in [(-.337,.441),(.313,.374)]:
        rail('Seat support',[local(k*.414,y0,z) for k in [-1,1]],.039,M['ebony'])
    block('Sling',local(0,0,.42),(.78,.798,.095),M['hide'],.045,turn)
    block('Seat pad',local(0,.005,.491),(.771,.762,.144),M['hide'],.068,turn)
    back=block('Back cushion',local(0,-.391,.764),(.804,.156,.569),M['hide'],.07,turn)
    back.rotation_euler.x=.256
    for k in [-1,1]:
        rail('Top stitch',[local(.366*k,-.248,.536),local(.366*k,-.381,1.0)],.002,M['tape'])
    x,y=-27.017,20.962
    for i in [-1,1]:
        for j in [-1,1]:
            rail('Footstool leg',[local(i*.351,j*.232,.017),local(i*.314,j*.195,.346)],.019,M['ebony'])
    block('Ottoman frame',local(0,0,.31),(.698,.435,.074),M['ebony'],.017,turn)
    block('Leather ottoman',local(0,0,.392),(.738,.502,.142),M['hide'],.058,turn)
    for i in range(-2,3):
        rail('Ottoman welt',[local(i*.111,v,.463) for v in [-.189,.189]],.0015,M['tape'])
    x,y=-26.511,19.407
    roundel('Stone table foot',x,y,0,.233,.031,M['dark'])
    roundel('Fluted table',x,y,.026,.132,.476,M['ebony'])
    for i in range(24):
        a=i*pi/12
        roundel('Flute',x+.129*cos(a),y+.129*sin(a),.031,.011,.47,M['wood'],0.)
    roundel('Stone table rim',x,y,.488,.454,.026,M['bronze'])
    roundel('Stone table',x,y,.511,.454,.038,M['marble'],.008)
    # Glazed flared bottle, stems and cup-shaped poppies.
    def bottle(u,v):
        a=u*2*pi
        r=.076+.026*sin(4.9*v)-.022*v+.009*exp(-((v-.98)/.049)**2)
        return x+.04+r*cos(a),y-.015+r*sin(a),.551+v*.265
    surface('Vase',40,36,bottle,M['ceramic'],.005)
    for i in range(5):
        a=.92+2*pi*i/5
        px=x+.04+.16*cos(a)
        py=y-.015+.13*sin(a)
        h=1.04+.075*sin(3*a)+.043*cos(i)
        rail('Poppy stem',st.spline([(x+.04,y-.015,.79),(x+.052,y-.013,.864),(px,py,h)],7,False),.004,M['leaf'])
        def bloom(u,v):
            t=u*pi*2
            r=.011+.044*v+.012*sin(pi*v)+.005*sin(5*t)
            return px+r*cos(t),py+r*sin(t),h+.046*v+.014*cos(5*t+a)*v+.012*sin(t)
        surface('Poppy',26,6,bloom,M['petal'],.0009)
        roundel('Seed head',px,py,h+.008,.015,.021,M['ebony'])
    # Floor lamp. The fabric itself emits a little and the pool on the floor
    # is produced by a separate soft source just inside the opening.
    x,y=-27.775,18.873
    roundel('Lamp base',x,y,.0,.229,.022,M['ebony'])
    roundel('Standard',x,y,.018,.013,1.709,M['dark'])
    roundel('Neck',x,y,1.23,.023,.146,M['bronze'])
    surface('Silk shade',64,2,lambda u,v:(x+(.303-.02*v)*cos(2*pi*u),y+(.303-.02*v)*sin(2*pi*u),1.335+.371*v),M['shade'],.007)
    for r,z in [(.303,1.335),(.283,1.707)]:
        rail('Gimp',[(a,b,z) for a,b in st.arc(x,y,r,n=64)],.006,M['bronze'],True)
    roundel('Shade diffuser',x,y,1.396,.29,.023,M['inset'])
    st.area(PREFIX+'Standard spill',xyz((x,y,1.35)),xyz((x+.15,y+.05,.22)),29,.48,.48,(1.,.64,.31))

def lookout(M):
    # Compact stargazing telescope on a fork and a splayed three-legged stand.
    x,y=-29.14,18.27
    centre=Vector((x,y,1.492))
    axis=Vector((-.81,-.62,.368)).normalized()
    across=Vector((-axis.y,axis.x,0)).normalized()
    for i in range(3):
        a=i*2*pi/3+.41
        p=Vector((x+.548*cos(a),y+.548*sin(a),.029))
        q=Vector((x+.108*cos(a),y+.108*sin(a),1.074))
        rail('Survey tripod',[p,q],.024,M['dark'])
        rail('Tripod upper',[p.lerp(q,.43),q],.039,M['ebony'])
        rail('Brace',[p.lerp(q,.48),(x,y,.541)],.011,M['dark'])
        roundel('Rubber foot',p.x,p.y,.0,.045,.045,M['dark'])
    roundel('Tripod spider',x,y,1.03,.19,.056,M['dark'])
    roundel('Azimuth',x,y,1.083,.174,.067,M['bronze'])
    for k in [-1,1]:
        grip=centre+across*(k*.177)
        rail('Altazimuth fork',st.spline([centre+Vector((0,0,-.366)),grip+Vector((0,0,-.32)),grip],8,False),.051,M['dark'])
        rail('Pivot',[centre+k*.115*across,centre+k*.231*across],.07,M['dark'])
        rail('Pivot accent',[centre+k*.23*across,centre+k*.238*across],.034,M['bronze'])
    for l,r,t,m in [(-.27,.39,.139,'dark'),(.31,.438,.157,'ebony'),(-.273,-.223,.151,'ebony'),
                    (.412,.421,.159,'bronze'),(.436,.442,.14,'panel'),(-.388,-.276,.034,'dark'),
                    (-.426,-.379,.044,'bronze')]:
        rail('Optical housing',[centre+l*axis,centre+r*axis],t,M[m])
    # Wall return inside the original glazing, console and ochre book stack.
    x,y=-30.64,20.09
    block('Smoked return',(x,y,1.786),(.078,5.46,3.572),M['ebony'],.009)
    for i in range(4):
        block('Mirror',(x+.045,y-2.035+i*1.356,1.797),(.012,1.347,3.471),M['panel'],.003)
    block('Ledge',(x+.382,y,.822),(.66,3.724,.059),M['wood'],.016)
    for k in [-1,1]:
        for d in [.142,.633]:
            rail('Trestle',[(x+d,y+k*1.785,.013),(x+d,y+k*1.546,.811)],.023,M['dark'])
        rail('Trestle stay',[(x+.142,y+k*1.661,.416),(x+.633,y+k*1.661,.416)],.014,M['bronze'])
    for i,m in enumerate(['hide','linen','ebony']):
        block('Atlas',(x+.429,y-.854,.874+i*.047),(.308,.398,.045),M[m],.006,i*.15-.08)

    x,y=-30.235,18.682
    roundel('Desk light foot',x,y,.852,.107,.028,M['dark'])
    rail('Desk light arm',[(x,y,.875),(x-.119,y+.025,1.164),(x+.118,y+.095,1.342)],.013,M['bronze'])
    rail('Desk light hood',[(x+.118,y+.095,1.342),(x+.18,y+.126,1.233)],.076,M['dark'])
    rail('Desk light lens',[(x+.18,y+.126,1.233),(x+.185,y+.128,1.224)],.067,M['inset'])
    st.area(PREFIX+'Desk wash',xyz((x+.185,y+.128,1.214)),xyz((x+.282,y+.306,.85)),
            6.,.135,.128,(1.,.695,.412))

def window(M):
    # Sheers gather in the bays at either side of the view. Keep the balcony
    # opening at the east end of the ribbon clear.
    sheer=finish('Voile',(.64,.551,.408),.62,bump=.00065,sheen=.15)
    t=sheer.node_tree
    mix=t.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.465
    mix.location=(240,40)
    tr=t.nodes.new('ShaderNodeBsdfTransparent')
    tr.location=(-40,260)
    t.links.new(t.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    t.links.new(tr.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs['Surface'])
    for x,y,w in [(-30.45,17.272,.738),(-23.07,16.957,.82)]:
        def hang(u,v):
            phase=u*13*pi+.18*cos(3*v+u*9)+.22*v
            p=x+w*u+.042*(1-v)**2*cos(4*u)+.014*cos(phase)
            q=y+(.082+.048*(1-v))*sin(phase)-.079*u
            return p,q,.029+3.554*v+.012*sin(phase+.9)*(1-v)
        surface('Gathered voile',124,30,hang,sheer)
        rail('Voile hem',[hang(i/124,.024) for i in range(125)],.0045,M['linen'])
        rail('Voile track',[(x-.04,y,3.61),(x+w+.071,y-.079,3.61)],.022,M['dark'])
    st.strip(PREFIX+'Pocket lining',[(-30.68,17.06),(-29.18,16.955),(-26.45,16.743),
            (-24.,16.68),(-22.05,16.666)],F+3.592,F+3.884,M['ebony'],.078,.008)
    rail('Shadow gap',[(-30.68,17.06,3.61),(-29.18,16.955,3.61),(-26.45,16.743,3.61),
           (-24.0,16.68,3.61),(-22.05,16.666,3.61)],.028,M['ebony'])

def return_wall(M):
    # The circular relief in BEDROOM_GLASS repeats across the panel just
    # behind the new eye point. Its slim reveal leaves the walk and dolly clear.
    angle=atan2(-4.1935,11.8)
    def along(t,d,h):
        return -28.0106+cos(angle)*t+sin(angle)*d,29.3754+sin(angle)*t-cos(angle)*d,h
    block('Wall recess',along(4.25,.025,1.819),(8.317,.053,3.64),M['ebony'],.004,angle)
    for k in range(9):
        block('Return veneer',along(.566+.921*k,.058,1.801),(.911,.019,3.442),M['wood'],.003,angle)
    block('Recess lining',along(2.474,.077,1.831),(3.932,.029,2.932),M['ebony'],.011,angle)
    block('Woven panel',along(2.474,.096,1.83),(3.783,.021,2.801),M['rug'],.006,angle)
    for i in range(9):
        for j in range(6):
            for u,w,r in [(0.,0.,.188),(.207,.229,.158)]:
                if u>0 and (i==8 or j==5):continue
                rail('Oval inlay',[along(.816+i*.414+u+r*cos(t*pi/16),.109 if not u else .114,
                    .68+j*.458+w+r*1.166*sin(t*pi/16)) for t in range(32)],.008,M['bronze'] if u else M['ebony'],True)
    block('Linear wall light',along(2.474,.117,3.281),(3.812,.045,.011),M['inset'],.003,angle)
    st.area(PREFIX+'Cove wash',xyz(along(2.474,.205,3.25)),xyz(along(2.474,.046,1.58)),
            48.,3.65,.15,(1.,.646,.333))

def camera():
    cam=bpy.data.cameras.new('SUITE_16')
    cam.sensor_width=36
    cam.sensor_fit='HORIZONTAL'
    cam.lens=29.9
    cam.clip_start=.03
    cam.clip_end=12000
    obj=st.link(bpy.data.objects.new('SUITE_16',cam))
    obj.location=(-25.09,27.94,6.26)
    target=(-25.53,17.,5.73)
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj['aim_xyz']=target
    obj['reference']='BEDROOM_CLEAR'
    obj['tracking_delta_m']=(-.62,-.45,0.)
    obj['preview_delta_ev']=-.34

def apply():
    room=bpy.data.collections['23 / Bedroom + upper landing']
    for obj in list(room.objects):
        if obj.name.startswith(('Bed plinth','Bed light','Headboard','Mattress','Pillow','Throw','Side table','Armchair','Chair back','Window table','Diffuser')):
            bpy.data.objects.remove(obj,do_unlink=True)
    st.group('46 / Suite • walnut and linen')
    M=finishes()
    bedside(M)
    sitting(M)
    lookout(M)
    window(M)
    return_wall(M)
    bounce=st.area(PREFIX+'Morning bounce',xyz((-28.99,17.55,3.283)),xyz((-26.34,21.34,.36)),
            405.,1.38,1.65,(1.,.882,.712))
    bounce.visible_glossy=False
    camera()
    bpy.context.view_layer.update()
