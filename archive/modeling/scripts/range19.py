"""19 • Santa Monica foothills, valley and raised marine terraces, in metres."""
import bpy
import numpy as np
from shore17 import bend,ease
from shore18 import fb

def highlands(s):
    # Keep the town and lower hollows of the old near ridge. Regrade the
    # hillside beyond them as a low spur rather than a competing skyline.
    def lower(x,y,z):
        f=ease((y-145.)/72.)*ease((z-4.)/16.)
        z-=f*(z-5.)*(.75+.096*np.sin(.031*x+.01*y))
    bend(s.objects['Distant hills | silhouette'],lower)

    # North range behind the saddle. The crest rises on either side of a
    # drainage basin, with narrower incised gullies on the seaward face.
    def high(x,y,z):
        a=x/(y+218.)
        spine=np.interp(a,[-1.,-.57,-.44,-.34,-.30,-.23,-.16,-.095,-.044,-.021,.007,.079,.106,.156,.215,.261,.313,.411,.65],
                            [.2,.188,.174,.133,.129,.107,.091,.074,.054,.055,.069,.097,.102,.112,.094,.114,.119,.131,.157])
        g=np.array([fb(u*.0021,v*.00165,14.,5) for u,v in zip(x,y)])
        h=np.array([fb(u*.0068,v*.0041,3.72,4) for u,v in zip(x,y)])
        k=np.array([fb(u*.015,v*.0072,1.6,3) for u,v in zip(x,y)])
        depth=y-260*np.sin(x*.0026)-122*g
        t=ease((depth-1020)/2010)*ease((4280-depth)/982)
        t*=ease((x+4640)/640)*ease((2470-x)/510)*ease((a+1.06)/.34)
        # Three scales of relief. Reduce the noise at the very crest.
        lift=(y+218.)*(spine-.0036)+(g*76+h*64+k*31)*(1-.65*t)
        z[:]=-59+(lift+59)*t
    bend(s.objects['Dume V | outer ridge'],high)

    # Lighter tones and less contrast along the seaward range. The two
    # belts now share a blue-grey marine layer at similar view distances.
    for label,base,top,near,far,palette in [
        ('Dume IV | sage ridgeline',.072,.285,206,631,
         [(.011,.016,.01),(.024,.039,.022),(.045,.057,.027),(.114,.091,.056),(.261,.182,.115)]),
        ('Cove | marine terrace',.078,.47,385,4700,
         [(.017,.018,.007),(.021,.027,.013),(.052,.065,.031),(.143,.129,.073),(.374,.293,.199)])]:
        n=bpy.data.materials[label].node_tree.nodes
        for i,v in enumerate((near,far,base,top),1):n['Map Range'].inputs[i].default_value=v
        n['Principled BSDF'].inputs['Emission Color'].default_value=(.711,.862,.774,1.)
        n['Mix (Legacy)'].inputs[0].default_value=.371
        for e,c in zip(n['Color Ramp'].color_ramp.elements,palette):e.color=(*c,1)
    n=bpy.data.materials['Cove | marine terrace'].node_tree.nodes
    n['Noise Texture'].inputs['Scale'].default_value=.0114
    n['Noise Texture.001'].inputs['Scale'].default_value=.068
    # Treat the near slopes separately from the inland crest to keep the
    # lightly vegetated terraces and settlement visible in the salt haze.
    slot=s.objects['Dume V | coastal ranges'].material_slots[1]
    foothills=slot.material.copy()
    foothills.name='Dume VI | seaward slope'
    slot.material=foothills
    n=foothills.node_tree.nodes
    n['Map Range'].inputs[4].default_value=.306
    n['Map Range'].inputs[2].default_value=5360
    n['Principled BSDF'].inputs['Emission Color'].default_value=(.723,.902,.687,1.)
    n['Noise Texture'].inputs['Scale'].default_value=.00681
    for k in ('Dume V | stucco','Dume V | sunlit stucco','Dume V | terracotta orange','Dume V | hill road'):
        m=bpy.data.materials[k]
        m.node_tree.nodes['Sea haze'].inputs[0].default_value=(.891,.942,.831,1.)
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value*=1.4
    n=bpy.data.materials['Cove | bleached sand'].node_tree.nodes
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.248


def vegetation(s):
    # Part the chaparral in shallow swales to expose soil and bedrock.
    def trim(x,y,z):
        f=ease((-z-.84)/2.2)*ease((z+27)/8)*ease((20-y)/14)
        h=.56*np.cos(x*.53-.33*y)+.37*np.cos(.91*x+.19*y)+.28*np.sin(x*.19+y*.64)
        z-=f*(.042+.318*ease((h+.31)/.91))
    for k in ('Dume IV | salt scrub and sage','Dume • coastal chaparral','Cove | cliff sage','Dume V | scrub belts'):
        bend(s.objects[k],trim)
    # On the low shelf, thin the crowns just enough to reveal houses.
    def thin(x,y,z):
        t=ease((y-66.)/26.)*ease((225.-y)/84.)*ease((z+14.)/14.)
        z-=t*(.925+.51*np.cos(.14*x)+.53*np.tanh(x/44))
    for key in ('Dume IV | layered oak crowns','Dume V | oak groves'):
        bend(s.objects[key],thin)
    for m in bpy.data.materials:
        if m.name.startswith(('Dume IV | dry leaves','Littoral | sage')):
            n=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
            if n:
                n.inputs['Emission Color'].default_value=(.194,.164,.079,1.)
                n.inputs['Emission Strength'].default_value=.14
        if m.name.startswith(('Dume IV | backshore','Dume V | distant oak')):
            b=m.node_tree.nodes['Principled BSDF'].inputs
            b['Emission Color'].default_value=(.603,.731,.73,1.)
            b['Emission Strength'].default_value=.105

def face(s):
    # Retain surveyed contact areas down to -12.2 and the waterline.
    # Recede the centre of the overhanging face. Remap the ledges,
    # fractured strata and vegetation in the same space.
    def change(x,y,z):
        t=ease((-z-12.2)/5.9)*ease((z+44)/6.)*ease((-y-4.)/12.)
        face=ease((x+69)/32)*ease((46-x)/28)
        k=ease((-z-19.4)/8.7)
        # A talus apron runs out below the vertical beds. A continuous
        # lateral falloff carries the fans onto both outer shoulders.
        y+=t*face*(3.07-13.*k)
        y-=t*k*face*(1.2*np.sin(.192*x+.2*z)+1.36*np.cos(.34*x-.18*z))
        y+=t*(.47*np.sin(.881*x+.092*z)+.23*np.sin(1.37*x+.24*z))
    for k in ('Headland | erosion study','Shore outcrops','Dume • coastal chaparral',
              'Dume IV | salt scrub and sage','Dume | fractured bedding','Cove | cliff sage',
              'Dume V | scrub belts'):
        bend(s.objects[k],change)
    # Separate the six sandstone piers at their original bedding joints.
    # Fit their heads into the slope and shift their toes into the talus.
    def cut(x,y,z):
        bounds=[(-27,-19.5,9.8,-34.,-21.08,6.9),(-20.3,-17.1,4.2,-28.02,-21.07,3.7),
              (-13.9,-15.5,11.7,-21.23,-18.93,9.7),(-7.6,-15.2,3.3,-15.28,-18.2,3.8),
              (-.42,-15.4,13.4,-6.18,-16.09,12.9),(8,-19.3,7.1,4.9,-19.74,8.8)]
        assert len(x)==len(bounds)*80*39
        for i,(cx,cy,w,u,v,r) in enumerate(bounds):
            X,Y,Z=(a.reshape((len(bounds),39,80))[i] for a in (x,y,z))
            X[:]=u+(X-cx)*r/w
            t=ease((-Z-14.)/18.)
            Y+=v-cy+.61*t+(u*.027)*np.sin(.16*Z)
            Y+=.35*np.sin(2.31*X+.12*Z)+.99*np.sin(.68*X+.044*Z)**16
            Y+=.92*np.sin(1.377*X-.291*Z)**4+.91*np.sin(2.01*X+.17*Z)**10
            Y+=.36*np.cos(.71*X+.88*Z)
            Z+=.42+.55*np.cos(.27*X)+.71*np.sin(.44*X+.32*Y)
            X+=.25*np.sin(.53*Y+1.33*Z+.18*X)
            if i==4:
                Y+=2.*ease((X+7)/5.)*ease((-Z-16)/4.)
                Z+=.4*(1.-ease((X+8)/3.6))-.8*np.sin(.46*X)
    bend(s.objects['Cove | exposed sandstone'],cut)

    for label in ('Cliff | mass','Cove | bedded sandstone'):
        n=bpy.data.materials[label].node_tree.nodes
        n['Noise Texture'].inputs['Scale'].default_value=.405
        n['Noise Texture.001'].inputs['Scale'].default_value=1.52
        n['Noise Texture.003'].inputs['Scale'].default_value=.167
        n['Vector Math'].inputs[1].default_value=(1.12,1.13,.84)
        n['Map Range'].inputs[1].default_value=.429
        n['Map Range'].inputs[2].default_value=.506
        n['Map Range.001'].inputs[1].default_value=-26.5
        n['Map Range.001'].inputs[2].default_value=-5.4
        n['Map Range.002'].inputs[1].default_value=-47.2
        n['Map Range.002'].inputs[2].default_value=-42.
        n['Vector Math.002'].inputs[1].default_value=(.92,.8,2.27)
        n['Noise Texture.004'].inputs['Scale'].default_value=.115
        n['Mix (Legacy).003'].inputs[0].default_value=.208
        n['Mix (Legacy).004'].inputs[0].default_value=.54
        n['Mix (Legacy)'].inputs[0].default_value=.32
        n['Bump'].inputs['Distance'].default_value=.113
        n['Bump.001'].inputs['Distance'].default_value=.044
        n['Principled BSDF'].inputs['Emission Strength'].default_value=.388
        n['Map Range.005'].inputs[1].default_value=.453
        n['Map Range.005'].inputs[2].default_value=.59
        n['Map Range.006'].inputs[1].default_value=.48
        n['Map Range.006'].inputs[2].default_value=.601
        n['Mix (Legacy).005'].inputs[2].default_value=(.766,.598,.416,1.)
        for e,c in zip(n['Color Ramp'].color_ramp.elements,[(.053,.032,.015),(.153,.076,.032),
             (.321,.156,.042),(.468,.216,.064),(.652,.357,.137),(.882,.67,.487)]):
            e.color=(*c,1.)
        for e,c in zip(n['Color Ramp.001'].color_ramp.elements,[(.008,.011,.006),(.019,.029,.015),(.042,.043,.017),(.197,.113,.035)]):
            e.color=(*c,1.)

    n=bpy.data.materials['Cove | bedded sandstone'].node_tree.nodes
    n['Noise Texture'].inputs['Scale'].default_value=.531
    n['Vector Math'].inputs[1].default_value=(1.24,1.12,.825)
    n['Map Range.005'].inputs[1].default_value=.513
    n['Map Range.005'].inputs[2].default_value=.656
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.334
    for e,c in zip(n['Color Ramp'].color_ramp.elements,[(.066,.04,.02),(.217,.104,.042),
             (.297,.133,.044),(.383,.193,.067),(.521,.283,.119),(.698,.404,.207)]):
        e.color=(*c,1.)

def apply():
    s=bpy.context.scene
    highlands(s)
    vegetation(s)
    face(s)
    bpy.context.view_layer.update()

def night():
    for m in bpy.data.materials:
        if m.name.startswith(('Dume IV | backshore','Dume V | distant oak','Littoral | sage','Dume IV | dry leaves')):
            n=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
            if n:n.inputs['Emission Strength'].default_value=.0005
    for k in ['Dume IV | sage ridgeline','Cove | marine terrace','Dume VI | seaward slope']:
        n=bpy.data.materials[k].node_tree.nodes
        n['Map Range'].inputs[3].default_value=.001
        n['Map Range'].inputs[4].default_value=.008
