"""Full living room curtain wall fitted to the saved 14 sill and soffits."""
from pathlib import Path
from math import floor, ceil
from mathutils import Vector
import sys, bpy, bmesh
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import group, link, mat
from bay12 import glazing, stone, sweep, Z
from site13 import smooth

ZONE='43 / Panorama • curved glass & bronze'
def apply():
    s=bpy.context.scene
    assert ZONE not in bpy.data.collections
    group(ZONE)
    shell=s.objects['Roof | continuous sweep']
    p=s.objects['Panorama.Panes']
    v=[p.matrix_world@a.co for a in p.data.vertices]
    assert len(v)==200
    # Measure the mullion stations on the existing 14 floor line before
    # removing any of the thin proxy surfaces or their tubular rails.
    posts=[]
    for o in list(s.objects):
        if not o.name.startswith('Panorama.'):continue
        if 'Mullion' in o.name:
            pt=o.matrix_world@o.data.splines[0].points[0].co.xyz
            nearest=min(range(100),key=lambda i:(v[i]-pt).length)
            assert (v[nearest]-pt).length<.001
            posts.append(nearest)
        bpy.data.objects.remove(o,do_unlink=True)
    posts.sort()
    assert len(posts)==20 and posts[0]==0 and posts[-1]==99
    glass=glazing()
    glass.name='Panorama | solar bronze 16 mm'
    bs=glass.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(.84,.89,.91,1)
    bs.inputs['Roughness'].default_value=.019
    shadow=next(n for n in glass.node_tree.nodes if n.type=='BSDF_TRANSPARENT')
    shadow.inputs[0].default_value=(.72,.755,.773,1.)
    metal=mat('Panorama | brushed bronze',(.144,.108,.076),.28,.77)
    bronze=mat('Panorama | champagne bevel',(.426,.295,.161),.27,.83)
    seal=mat('Panorama | rubber',(.014,.011,.009),.56)
    stonework=stone()
    lining=mat('Panorama | shadow vault',(.19,.13,.084),.48,.29)

    def at(u,row):
        # Clamp endpoints and use the original measured tangent at each end.
        i=min(98,max(0,floor(u)))
        a,b,c,d=[v[max(0,min(99,k))+row] for k in range(i-1,i+3)]
        t=u-i
        return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
    def level(q):
        ok,p,n,_=shell.ray_cast((q.x,q.y,2.1),Z,distance=4.2)
        if ok and n.z<-.72:return p.z
    def profile(u):
        bottom,top=at(u,0),at(u,100)
        along=(at(u+.008,0)-at(u-.008,0)).normalized()
        inside=Z.cross(along)
        height=top.z-.035
        # Two independent link soffits step down below the main canopy.
        if u<3:height=3.96-.355*smooth((u-1.6)/1.4)
        elif u>=86:height=4.
        elif u>83:
            target=level(top) or height
            height=target+(4.-target)*smooth((u-83)/3.)
        elif u<=6 or u>=23.4:height=level(top) or height
        else:
            # Return the head beneath the overhang without modifying the
            # silhouette. Only the top line of these raked bays moves.
            d=.30*smooth((u-6)/4)+.43*smooth((u-9)/6)+.31*smooth((u-13)/4)
            d*=smooth((23.4-u)/3.7)
            top+=inside*d
            height=level(top) or height
        top.z=height
        return bottom,along,inside,(top-bottom)/height,height
    def run(a,b,n):
        return [profile(a+(b-a)*i/n) for i in range(n+1)]
    def track(name,path,m,depth,zs,r,head=False):
        rows=[]
        for base,t,inside,up,height in path:
            rows.append([base+up*((height if head else 0)+z)+inside*d
                         for d,z in ((depth[0],zs[0]),(depth[1],zs[0]),(depth[1],zs[1]),(depth[0],zs[1]))])
        return sweep(name,rows,m,r)
    # Continuous channels. Keep stone joints discrete across bays.
    path=run(0,99,99*8)
    track('Continuous sill',path,metal,(-.059,.059),(-.002,.052),.002)
    track('Continuous head',path,metal,(-.053,.053),(-.071,.021),.002,True)
    for sign in (-1,1):
        def span(a,b):return sorted((a*sign,b*sign))
        track('Sill gasket',path,seal,span(.006,.019),(.049,.062),.001)
        track('Sill bead',path,bronze,span(.019,.049),(.051,.058),.0014)
        track('Head gasket',path,seal,span(.006,.020),(-.077,-.064),.001,True)
        track('Soffit reveal',path,metal,span(.05,.108),(-.025,.023),.0016,True)
        track('Shadow fillet',path,bronze,span(.101,.107),(-.029,-.024),.001,True)
        track('Expansion joint',path,seal,span(.059,.07),(-.001,.003),.0007)
        track('Inlay',path,bronze,span(.07,.079),(-.001,.005),.001)
        track('Outer inlay',path,bronze,span(.548,.554),(-.001,.005),.001)
    for i in posts:
        base,t,inside,up,height=profile(i)
        def jamb(name,m,w,d0,d1,r):
            sweep(name,[[base+up*h+t*x+inside*y for x,y in
                         ((-w/2,d0),(w/2,d0),(w/2,d1),(-w/2,d1))]
                        for h in (.048,height-.066)],m,r)
        jamb('Glazing pocket',seal,.049,-.018,.018,.001)
        jamb('Exterior jamb',metal,.043,-.045,-.017,.0023)
        jamb('Interior jamb',metal,.043,.017,.055,.0023)
        jamb('Snap cap',bronze,.033,-.049,-.044,.0013)
        jamb('Room side bead',bronze,.032,.054,.061,.0013)
    for j,(a,b) in enumerate(zip(posts,posts[1:])):
        n=(b-a)*8
        line=run(a,b,n)
        length=sum((u[0]-w[0]).length for u,w in zip(line,line[1:]))
        rows=[]
        for k,(base,t,inside,up,height) in enumerate(line):
            normal=up.cross(t).normalized()
            delta=.016 if k==0 else -.016 if k==n else 0.
            low,high=base+t*delta+up*.047,base+t*delta+up*(height-.059)
            rows.append([low-normal*.008,low+normal*.008,high+normal*.008,high-normal*.008])
        pane=sweep('Laminated %02d'%(j+1),rows,glass)
        for f in pane.data.polygons:
            f.use_smooth=abs(f.normal.z)<.75 and f.index not in (0,len(pane.data.polygons)-1)
        for edge in pane.data.edges:
            if edge.vertices[0]%4==edge.vertices[1]%4:edge.use_edge_sharp=True
        # Raked bays twist. Match diagonals across the 16 mm depth so the
        # two skins cannot cross when Blender triangulates long quads.
        bm=bmesh.new()
        bm.from_mesh(pane.data)
        bm.verts.ensure_lookup_table()
        for face in list(bm.faces):
            ids=sorted(v.index for v in face.verts)
            if {i%4 for i in ids} in ({0,3},{1,2}):
                bmesh.utils.face_split(face,bm.verts[ids[0]],bm.verts[ids[-1]])
        bm.to_mesh(pane.data)
        bm.free()
        pane.data.update()
        pane['arc_at_sill_m']=length
        pane['original_stations']=[a,b]
        pane['thickness_m']=.016
        stones=ceil(length/1.03)
        for k in range(stones):
            section=run(a+k*(b-a)/stones+.003,a+(k+1)*(b-a)/stones-.003,10)
            for d in ((-.548,-.079),(.079,.548)):
                track('Limestone inset',section,stonework,d,(-.001,.005),.0012)
    # Close the transition from the two horizontal link soffits to the
    # sloping eave. Keep all of the extra lining below the original roof.
    for label,a,b in [('west',1.55,3.15),('east',83.,89.5)]:
        rows=[]
        for base,t,inside,up,height in run(a,b,52):
            q=base+up*height
            high=(3.96 if label=='west' else max(4.0,level(q) or 4.))+.024
            rows.append([Vector((q.x,q.y,z))+inside*d for d,z in
                         ((-.036,height-.018),(.035,height-.018),(.035,high),(-.036,high))])
        sweep('Stepped '+label+' transom',rows,lining,.002)
    # The old exterior study camera sits inside the extension made in 13.
    # Lower it below the soffit. Interior and grazing views stay registered.
    with bpy.data.libraries.load(str(Path(__file__).resolve().parents[1]/'build/Malibu_12.blend'),link=False) as (_,data):
        data.objects=['BAY_IN','BAY_OUT','BAY_RAKE']
    for cam in data.objects:link(cam)
    outside=s.objects['BAY_OUT']
    outside.location.z=1.67
    outside.rotation_euler=(Vector((-1.9,1.64,1.63))-outside.location).to_track_quat('-Z','Y').to_euler()
    outside['purpose']='Exterior detail under 14 eave, lowered from study 12.'
    bpy.context.view_layer.update()
