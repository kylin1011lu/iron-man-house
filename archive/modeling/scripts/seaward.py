"""Local study of the sea-facing service level, applied to the 03 scene in memory."""
import bpy
from math import exp, pi, sin


def _finish(source, name, value):
    """Retain the original fine noise and bump, isolating the exposed facade finish."""
    m=source.copy()
    m.name='Sea bay | '+name
    t=m.node_tree
    for n in t.nodes:
        if n.type=='VALTORGB':
            for e in n.color_ramp.elements:
                e.color=(*(v*value for v in e.color[:3]),1)
    bs=t.nodes.get('Principled BSDF')
    c=bs.inputs['Base Color']
    if not c.is_linked:
        c.default_value=(*(v*value for v in c.default_value[:3]),1)
    m.diffuse_color=(*(v*value for v in m.diffuse_color[:3]),m.diffuse_color[3])
    return m


def _brace(ob, finish, side):
    # Preserve the original control-cage survey anchors (0/1 and 64/65).
    mesh=ob.data
    pts=mesh.vertices
    assert len(pts)==68
    root=(pts[0].co+pts[1].co)/2
    foot=(pts[64].co+pts[65].co)/2
    d=abs(root.x)/8.75
    # The heel flares just below the soffit. At the lower slab each fluted
    # web turns back into a broad triangular buttress, tapering to the rock.
    dzs=[.0,.10,.18,.31,.52,.83,1.23,1.93,2.85,3.73,4.30,4.47]
    dzs+=[4.47+(root.z-foot.z-4.47)*i/5 for i in range(1,6)]
    for j,dz in enumerate(dzs):
        u=dz/(root.z-foot.z)
        z=root.z-dz
        x=root.x+(foot.x-root.x)*u
        y=root.y+(foot.y-root.y)*(.35*u**.54+.65*u)-.26*d*sin(pi*u)
        # Slightly splay the outermost faces, leaving the glazed gaps in shadow.
        width=.38+.33*(1-u)+(.74+1.21*d**4)*exp(-2.8*dz)
        if z>=-5.03:
            back=max(y+.27,1.48+.016*x*x-.172*(z+4.68))
            shift=0
        else:
            h=(z+5.19)/(foot.z+5.19)
            back=y+.37+(1-h)*(3.84+.38*d)
            shift=-x*.25*(1-h)
        for k,sign in enumerate((-1,1,1,-1)):
            if k<2:
                pts[4*j+k].co=(x+sign*width*.5,y,z)
            else:
                pts[4*j+k].co=(x+shift+sign*width*.57,back,z)
    mesh.materials[0]=finish
    mesh.materials.append(side)
    for p in mesh.polygons:
        p.material_index=0 if p.index%4==0 else 1
        p.use_smooth=p.index<64
    for e in mesh.edges:
        a,b=e.vertices
        e.use_edge_sharp=abs(a-b)==4 or min(a,b)<4 or min(a,b)>=64
    mesh.update()


def _band(base,name,profile,finish):
    # Sweep an explicit return across the curved wall. Depth and height are in metres.
    xy=[v.co.xy for v in list(base.data.vertices)[:len(base.data.vertices)//2]]
    verts=[(x,y+dy,z) for x,y in xy for dy,z in profile]
    n=len(profile)
    faces=[]
    for j in range(len(xy)-1):
        for k in range(n):
            a=j*n+k
            b=j*n+(k+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(finish)
    ob=bpy.data.objects.new(name,mesh)
    base.users_collection[0].objects.link(ob)
    mod=ob.modifiers.new('Cast edge','BEVEL')
    mod.width=.017
    mod.segments=3
    mod.harden_normals=True
    return ob


def _end_returns(ob, shadow):
    # Side faces are enclosed by the cliff undercut, not part of the bright window band.
    idx=len(ob.data.materials)
    ob.data.materials.append(shadow)
    for p in ob.data.polygons:
        if p.center.y<5.5 and abs(p.normal.z)<.8 and abs(p.center.x)>8.65:
            p.material_index=idx


def build():
    objs=bpy.context.scene.objects
    band=objs['Spandrel below']
    base=band.active_material
    rib=_finish(base,'Rib front',.19)
    # Beneath the window band the fins emerge from the canopy shadow.
    # Gradually restore the pale finish on the lower projecting noses.
    t=rib.node_tree
    pigment=next(n for n in t.nodes if n.type=='VALTORGB')
    split=t.nodes.new('ShaderNodeSeparateXYZ')
    split.location=(-690,430)
    t.links.new(next(n for n in t.nodes if n.type=='NEW_GEOMETRY').outputs['Position'],split.inputs[0])
    fade=t.nodes.new('ShaderNodeMapRange')
    fade.location=(-500,500)
    t.links.new(split.outputs['Z'],fade.inputs[0])
    for q,v in enumerate((-7.4,-3.85,2.72,1.),1):
        fade.inputs[q].default_value=v
    tint=t.nodes.new('ShaderNodeVectorMath')
    tint.operation='SCALE'
    tint.location=(-238,265)
    t.links.new(pigment.outputs['Color'],tint.inputs[0])
    t.links.new(fade.outputs[0],tint.inputs['Scale'])
    t.links.new(tint.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    sun=_finish(base,'Western exposed edge',.65)
    west=_finish(base,'West return',.425)
    side=_finish(base,'Recessed webs',.103)
    edge=_finish(base,'Fascia',.171)
    outer=_finish(base,'Rock returns',.014)
    for i in range(6):
        ob=objs['Buttress.%02d'%(i+1)]
        _brace(ob,sun if i==0 else west if i==1 else rib,side)
    for label in ['Spandrel below','Window header']:
        ob=objs[label]
        ob.data.materials[0]=edge
        _end_returns(ob,outer)
        if label=='Spandrel below':
            ob.data.materials.append(west)
            for p in ob.data.polygons:
                if -8.53 < p.center.x < -5.48:
                    p.material_index=len(ob.data.materials)-1
    slab=objs['Garage slab']
    idx=len(slab.data.materials)
    slab.data.materials.append(edge)
    for p in slab.data.polygons:
        if p.center.y<5.5 and abs(p.normal.z)<.8:
            p.material_index=idx
    _end_returns(slab,outer)
    for ob in objs:
        if ob.name in ('Garage retaining','Garage exit'):
            ob.data.materials.append(outer)
            for p in ob.data.polygons:
                c=ob.matrix_world @ p.center
                if abs(p.normal.z)<.8 and c.y<5.6:
                    p.material_index=len(ob.data.materials)-1
        if ob.name.startswith('Garage rib'):
            ob.data.materials[0]=edge
    pane=objs['Raked lights.Panes']
    glass=_finish(pane.active_material,'Deep glazing',.24)
    angle=next(n for n in glass.node_tree.nodes if n.type=='MATH')
    angle.inputs[1].default_value=.839
    angle.inputs[2].default_value=.042
    glass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.095
    pane.data.materials[0]=glass
    mullion=_finish(objs['Raked lights.Mullion'].active_material,'Window trim',.155)
    for ob in objs:
        if ob.name.startswith(('Raked lights.Mullion','Raked lights.Sill')):
            ob.data.materials[0]=mullion
    for name,profile in [
        ('Sea bay | soffit cove',[(-.63,-.82),(-1.0,-.82),(-.939,-.91),(-.883,-1.07),(-.83,-1.38),(-.54,-1.38)]),
        ('Sea bay | window head',[(-.43,-2.04),(-.69,-2.04),(-.644,-2.288),(-.435,-2.288)]),
        ('Sea bay | sill return',[(-.19,-3.378),(-.394,-3.398),(-.346,-3.504),(-.11,-3.504)])]:
        _end_returns(_band(band,name,profile,edge),outer)
    bpy.context.view_layer.update()
