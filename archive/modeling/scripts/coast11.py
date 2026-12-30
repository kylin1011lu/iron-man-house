"""Reconcile the six exposed webs and the garage window ribbon with the terrain.
Run on the completed 10 only. All working units in metres.
"""
from pathlib import Path
from math import sin, cos, exp, radians
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
s = bpy.context.scene
rock = s.objects['Headland | erosion study']
# Front edge of the bearing, clockwise around the garage. The buried return
# behind the visible contact is inferred. The garage slab stays at -4.68.
beds=[(-7.15,2.30,-7.30),(-4.70,1.78,-9.85),(-1.52,1.44,-10.53),
      (1.46,1.42,-10.47),(4.65,1.74,-9.85),(7.22,1.15,-8.27)]

def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)

def terrace(x,y,z):
    # Continuous eroded apron through the six bed elevations. Blend into the
    # existing headland and stop below the garage on the inland side.
    if abs(x)>17 or y>6.5 or y<-15:return z
    # Lower the outlying ridge which masks the east returns in oblique views.
    shoulder=smooth((x-6)/4)*smooth((17-x)/3)*smooth((-y+2)/4)*smooth((y+15)/4)
    k=abs(x)
    for (a,b,c),(d,e,f) in zip(beds,beds[1:]):
        if x<=d:break
    u=(x-a)/(d-a)
    plane=c+u*(f-c)
    y0=b+u*(e-b)
    dy=y-y0
    rough=.17*sin(1.81*x+1.34*y)+.12*sin(3.24*y-.72*x)+.09*cos(4.3*x+2.76*y)
    target=plane+(.31 if dy<0 else .44)*dy+rough
    if k>7.2:
        target-=(k-7.2)*(.43 if x<0 else .33)
    if y>1.5 and k<9.35:target=min(target,-5.45)
    target=min(target,-5.41+3.4*max(0,1.75-y))
    w=smooth((14-k)/4.15)*smooth((6.5-y)/3.1)*smooth((y+8)/5.7)
    return z+w*(target-z)-.8*shoulder+1.06*exp(-((x-10.55)/1.75)**2-((y+4)/2.85)**2)

def rockwork():
    dg=bpy.context.evaluated_depsgraph_get()
    before=BVHTree.FromObject(rock,dg)
    for v in rock.data.vertices:
        v.co.z=terrace(*v.co)
    rock.data.update()
    bpy.context.view_layer.update()
    after=BVHTree.FromObject(rock,bpy.context.evaluated_depsgraph_get())
    # Each spray or bush keeps its shape. Transfer its entire connected
    # component by the change in contact level under the lowest point.
    for key in ('Coastal scrub','Dume • coastal chaparral','Dume IV | salt scrub and sage'):
        me=s.objects[key].data
        vs=me.vertices
        graph={}
        for v in vs:
            x,y,z=v.co
            if abs(x)<20 and -18<y<9.5 and z<-1:graph[v.index]=[]
        for edge in me.edges:
            a,b=edge.vertices
            if a in graph and b in graph:
                graph[a].append(b)
                graph[b].append(a)
        while graph:
            j,stack=graph.popitem()
            ids=[j]
            while stack:
                p=stack.pop()
                if p in graph:
                    stack.extend(graph.pop(p))
                    ids.append(p)
            v=min((vs[i].co for i in ids),key=lambda p:p.z)
            if abs(v.x)>18 or v.y<-16 or v.y>7.5:continue
            src=Vector((v.x,v.y,2))
            a,b=[tree.ray_cast(src,(0,0,-1),45)[0] for tree in (before,after)]
            if a and b:
                for i in ids:vs[i].co.z+=b.z-a.z
        me.update()

def fins():
    for i,(fx,fy,bed) in enumerate(beds):
        ob=s.objects['Buttress.%02d'%(i+1)]
        me=ob.data
        vs=me.vertices
        assert len(vs)==68
        # Back edge fans out below the slab. Recess it at the bottom so
        # the front nose still tapers smoothly where it enters sandstone.
        toe=bed-.71
        offset=(1.52,1.70,1.28,-1.18,-1.89,-1.99)[i]
        for j in range(17):
            p=[vs[4*j+k].co for k in range(4)]
            a=(p[0]+p[1])*.5
            w=(p[1]-p[0]).length
            if j<=10:
                w+=.046*smooth(j/5)
                p[0].x=a.x-w/2
                p[1].x=a.x+w/2
                continue
            u=(j-11)/5
            x,y,z=a.x,a.y,-5.19+(toe+5.19)*u
            w=.64-.166*u
            back=y+.55+(1-u)*(4.69+.32*abs(x)/8)
            for k,sign in enumerate((-1,1,1,-1)):
                if k<2:p[k][:]=(x+sign*w*.5,y,z)
                else:p[k][:]=(x+offset*(1-u)+sign*w*.61,back,z+.07*(1-u))
        ob.modifiers[0].width=.072
        me.update()
    for key,factor in [('Recessed webs',3.6),('Fascia',1.39)]:
        mat=bpy.data.materials['Sea bay | '+key]
        for n in mat.node_tree.nodes:
            if n.type=='VALTORGB':
                for e in n.color_ramp.elements:e.color=(*(v*factor for v in e.color[:3]),1.)

def windows():
    # Move jambs, metal sections, sills, reveals and glazing together.
    # Keep the two outer strip boundaries and all landing geometry fixed.
    for o in s.objects:
        if not o.name.startswith(('Raked lights.', 'Sea bay | window head','Sea bay | sill return',
                                  'Spandrel below','Window header')):continue
        points=o.data.vertices if o.type=='MESH' else o.data.splines[0].points
        for v in points:
            if -3.6<v.co.z<-1.9:
                dz=.347 if v.co.z<-3 else .285
                v.co.z+=dz
                v.co.y-=.177*dz
        if o.type=='MESH':o.data.update()
    # Dark anodised framing and low-reflectance smoke coating.
    glass=s.objects['Raked lights.Panes'].active_material
    n=next(n for n in glass.node_tree.nodes if n.type=='MATH')
    n.inputs[1].default_value=.57
    n.inputs[2].default_value=.032

def site_camera():
    # Sensitivity study only. Keep the original pose and both layout references.
    base=s.objects['SITE_MATCH']
    test=base.copy()
    test.data=base.data.copy()
    test.name=test.data.name='SITE_PITCH_05'
    base.users_collection[0].objects.link(test)
    pivot=Vector((0.,18.5,9.51))
    delta=base.location-pivot
    rot=Matrix.Rotation(radians(5),4,Vector((delta.y,-delta.x,0.)).normalized())
    test.matrix_world=Matrix.Translation(pivot)@rot@Matrix.Translation(-pivot)@base.matrix_world
    test['Purpose']='Elevation +5 deg only. Rim spacing sensitivity. Do not substitute for SITE_MATCH.'

def save(rev,cam):
    s.frame_set(1)
    s.camera=s.objects[cam]
    for screen in bpy.data.screens:
        if screen.name=='Layout':
            for a in screen.areas:
                if a.type=='VIEW_3D' and not a.spaces.active.use_local_camera:
                    a.spaces.active.camera=s.camera
    s.render.filepath='//../previews/exterior11/'+rev+'/'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'build'/('Malibu_'+rev+'.blend')),compress=True,relative_remap=False)

if __name__=='__main__':
    assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_10'
    s.frame_set(1)
    rockwork()
    fins()
    windows()
    site_camera()
    s.name='Malibu • seaward structure 11'
    s['Stage']='11 / Atrium 10, bedded webs and raised service glazing'
    save('11','EXT_NEAR')
