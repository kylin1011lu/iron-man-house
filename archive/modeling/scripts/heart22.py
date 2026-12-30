"""Pepper's keepsake. The glass and stand use Z up. The dial is drawn in XY,
+Z toward the viewer. Dimensions in these local drawings are millimetres.
Reference views from the house source: 01:05:28, 01:39:24 and 01:39:40.
"""
from math import cos, sin, pi, tau, radians
import bpy
from mathutils import Matrix, Vector
from workshop import _Parts

PITCH = radians(14)
PIVOT = Vector((0, -15, 121))
DIAL = Matrix.Rotation(pi/2 - PITCH, 3, 'X')
WORDS = ('PROOF THAT TONY STARK', 'HAS A HEART')


def finish(name, rgb, metal=0., rough=.35, light=0., brush=False):
    m = bpy.data.materials.new('Heart | ' + name)
    m.diffuse_color = (*rgb, 1.)
    m.roughness, m.metallic = rough, metal
    t = m.node_tree
    bsdf = t.nodes['Principled BSDF']
    for key, value in [('Base Color', m.diffuse_color), ('Metallic', metal), ('Roughness', rough)]:
        bsdf.inputs[key].default_value = value
    if light:
        bsdf.inputs['Emission Color'].default_value = m.diffuse_color
        bsdf.inputs['Emission Strength'].default_value = light
    if brush:
        # Draw fine hairlines along local X. Keep their relief below the scale
        # of the lettering even on the close camera.
        tex = t.nodes.new('ShaderNodeTexCoord')
        stretch = t.nodes.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (1., 48., 48.)
        noise = t.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 51.
        noise.inputs['Detail'].default_value = 2.
        bump = t.nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value = .000019
        bump.inputs['Strength'].default_value = .23
        ramp = t.nodes.new('ShaderNodeMapRange')
        ramp.inputs['To Min'].default_value = rough-.12
        ramp.inputs['To Max'].default_value = rough+.12
        for left, output, right, slot in [
            (tex,'Generated',stretch,0), (stretch,'Vector',noise,'Vector'),
            (noise,'Fac',bump,'Height'), (bump,'Normal',bsdf,'Normal'),
            (noise,'Fac',ramp,0), (ramp,0,bsdf,'Roughness')]:
            t.links.new(left.outputs[output],right.inputs[slot])
        for node, x, y in [(tex,-1210,0),(stretch,-1000,0),(noise,-800,0),
                           (bump,-540,-180),(ramp,-540,140)]:
            node.location=(x,y)
    return m


def glass():
    # Approximate the parallel faces by straight transmission plus a grazing
    # reflection. Mixing refracted and straight rays would double the letters.
    m = finish('Low iron glass', (.83,.982,.985), rough=.029)
    t = m.node_tree
    bsdf = t.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = 1
    bsdf.inputs['IOR'].default_value = 1.5
    clear = t.nodes.new('ShaderNodeBsdfTransparent')
    clear.inputs[0].default_value = (.988,.999,1,1)
    mix = t.nodes.new('ShaderNodeMixShader')
    fresnel = t.nodes.new('ShaderNodeFresnel')
    fresnel.inputs[0].default_value = 1.5
    amount = t.nodes.new('ShaderNodeMath')
    amount.operation = 'MULTIPLY_ADD'
    amount.inputs[1].default_value = .47
    amount.inputs[2].default_value = .002
    for left,output,right,slot in [
        (fresnel,0,amount,0),(amount,0,mix,0),(clear,0,mix,1),(bsdf,0,mix,2),
        (mix,0,t.nodes['Material Output'],0)]:
        t.links.new(left.outputs[output],right.inputs[slot])
    fresnel.location=(-580,540)
    amount.location=(-380,540)
    clear.location=(-110,350)
    mix.location=(260,270)
    t.nodes['Material Output'].location=(485,270)
    return m


def palette():
    return dict(
        brushed=finish('Satin aluminium',(.55,.56,.55),.83,.32,brush=True),
        turned=finish('Turned steel',(.34,.38,.41),.89,.216,brush=True),
        rim=finish('Polished lip',(.76,.8,.81),.956,.143),
        graphite=finish('Graphite',(.015,.024,.033),.69,.347),
        black=finish('Rubber',(.008,.012,.014),.06,.49),
        ink=finish('Black enamel',(.002,.003,.004),.04,.53),
        brass=finish('Brass contacts',(.65,.376,.114),.87,.22),
        copper=finish('Copper',(.69,.206,.062),.91,.194),
        amber=finish('Winding varnish',(.41,.11,.029),.87,.22),
        white=finish('Arc',(.61,.856,1.),.12,.24,4.0),
        ice=finish('Diffuser',(.206,.685,1.),.24,.18,1.08),
        blue=finish('Quartz',(.048,.293,.44),.66,.14,.255),
        edge=finish('Cut edge',(.023,.188,.165),.36,.115),
        glass=glass())


class Part(_Parts):
    def ring(self, inner, outer, back, front, key, n=144):
        # Annulus with separate flat end caps and smooth cylindrical walls.
        start = len(self.vertices)
        for r,h in ((inner,back),(outer,back),(outer,front),(inner,front)):
            self.vertices.extend((r*cos(tau*i/n),r*sin(tau*i/n),h) for i in range(n))
        for j in range(4):
            a,b = start+n*j,start+n*((j+1)%4)
            for i in range(n):
                k = (i+1)%n
                self.face((a+i,a+k,b+k,b+i), key, j%2==1)

    def polar_box(self, a, r, z, size, key):
        self.box((r*cos(a),r*sin(a),z),size,key,(0,0,a))

    def finish(self,name,palette,bevel=0,dial=True):
        me = bpy.data.meshes.new('Heart.'+name)
        verts = (PIVOT + DIAL @ Vector(v) for v in self.vertices) if dial else map(Vector,self.vertices)
        me.from_pydata([v*.001 for v in verts],[],self.faces)
        for key in self.palette:
            me.materials.append(palette[key])
        for f,(slot,smooth) in zip(me.polygons,self.info):
            f.material_index, f.use_smooth = slot,smooth
        me.update()
        obj = bpy.data.objects.new(me.name,me)
        self.root.users_collection[0].objects.link(obj)
        obj.parent = self.root
        if bevel:
            b = obj.modifiers.new('Edge highlights','BEVEL')
            b.width, b.segments, b.harden_normals = bevel*.001,3,True
        self.__init__(self.root)
        return obj


def stand(p,m):
    p.box((0,0,.65),(172,172,1.3),'black')
    p.box((0,0,4.8),(178,178,7),'brushed')
    p.box((0,0,8.7),(157,157,.8),'turned')
    p.rod((0,-21,9.1),(0,-21,10.9),16,'turned',96)
    p.rod((0,-21,10.9),(0,-21,58.6),14.35,'brushed',96)
    p.rod((-18.75,-21,57),(18.75,-21,57),8.5,'turned',64)
    for sign in (-1,1):
        p.rod((sign*18.75,-21,57),(sign*20,-21,57),6.03,'rim',48)
        p.rod((sign*20,-21,57),(sign*20.1,-21,57),2.63,'graphite',6)
    p.finish('Pedestal',m,.48,False)
    # Four 4 mm walls and a cap, with a narrow aquamarine line of exposed glass.
    for side in (-1,1):
        p.box((0,side*82,110.15),(168,4,203.6),'glass')
        p.box((side*82,0,110.15),(4,159.96,203.6),'glass')
        for end in (-1,1):
            p.box((side*83.48,end*81.96,110.15),(.84,3.93,203.6),'edge')
        p.box((side*83.48,0,214),(.9,167.84,3.94),'edge')
        p.box((0,side*83.48,214),(166.14,.9,3.94),'edge')
    p.box((0,0,214),(168,168,4),'glass')
    obj = p.finish('Glass',m,.28,False)
    obj.display_type = 'WIRE'


def inscription(p,m):
    # Convert each letter into geometry before bending the two lines. The
    # saved scene has no live font or external text/image dependency.
    font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Futura.ttc')
    curve = bpy.data.curves.new('Typesetter','FONT')
    curve.font,curve.size,curve.extrude,curve.resolution_u = font,1.,.004,10
    curve.offset=.004
    obj = bpy.data.objects.new('Typesetter',curve)
    bpy.context.scene.collection.objects.link(obj)
    cache = {}
    for ch in sorted(set(''.join(WORDS)) - {' '}):
        curve.body = ch
        bpy.context.view_layer.update()
        me = obj.to_mesh()
        verts = [v.co.copy() for v in me.vertices]
        faces = [tuple(f.vertices) for f in me.polygons]
        obj.to_mesh_clear()
        cache[ch]=(verts,faces,min(v.x for v in verts),max(v.x for v in verts))
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(curve)
    bpy.data.fonts.remove(font)
    scale = 8.67/max(v.y for v in cache['H'][0])
    for phrase,upper,span in [(WORDS[0],True,160),(WORDS[1],False,81)]:
        radius=57.35
        widths=[(cache[c][3]-cache[c][2])*scale if c!=' ' else 3.9 for c in phrase]
        length=radians(span)*radius
        tracking=(length-sum(widths))/(len(phrase)-1)
        cursor=-length*.5
        for c,width in zip(phrase,widths):
            theta=(cursor+width*.5)/radius
            cursor+=width+tracking
            if c==' ':continue
            verts,faces,xmin,xmax=cache[c]
            rot = Matrix.Rotation(-theta if upper else theta,3,'Z')
            start = len(p.vertices)
            for v in verts:
                p.vertices.append(rot @ Vector(((v.x-(xmin+xmax)/2)*scale,
                    v.y*scale-4.45+(radius if upper else -radius),.026+v.z*scale)))
            for face in faces:
                p.face(tuple(i+start for i in face),'ink')
    letters=p.finish('Inscription',m)
    letters['Text']=' '.join(WORDS)


def housing(p,m):
    # Front plaque, its machined recess, and the stepped back seen in the
    # shot looking across the work cabinet.
    p.ring(50.33,64.6,-7.6,0,'brushed',224)
    p.ring(49.83,50.34,-7.4,-.29,'graphite',192)
    p.ring(43.6,49.83,-8.3,-.55,'turned',192)
    p.ring(49.15,49.78,-.55,-.19,'rim',192)
    p.ring(43.35,43.87,-7.65,-.24,'rim',192)
    p.ring(42,55,-10,-7.6,'graphite')
    p.ring(38,51.2,-16,-10,'turned')
    p.ring(35,48,-22,-16,'rim')
    p.rod((0,0,-32),(0,0,-20),44,'graphite',128)
    p.ring(34.8,44.7,-30,-26,'brushed')
    p.rod((0,0,-52),(0,0,-32),35,'ice',96)
    p.rod((0,0,-55),(0,0,-52),37,'turned',96)
    p.rod((0,0,-58),(0,0,-55),29,'graphite',96)
    p.rod((0,0,-59),(0,0,-58),24.5,'turned',96)
    p.rod((0,0,-60),(0,0,-59),17,'black',96)
    for i in range(24):
        a=i*tau/24
        p.polar_box(a,36,-42,(3,3.8,20),'graphite')
        p.polar_box(a,19.9,-59.1,(2.8,1.8,.32),'graphite')
    for i in range(8):
        a=i*pi/4
        x,y=30*cos(a),30*sin(a)
        p.rod((x,y,-56),(x,y,-55),1.84,'graphite',16)
    p.finish('Bezel and body',m,.145)
    inscription(p,m)


def coils(p,m):
    p.ring(27.6,43.6,-18.8,-10.4,'white')
    p.ring(32.65,41.85,-10.4,-2.7,'ice')
    p.ring(35.13,38.62,-2.71,-.94,'blue')
    p.ring(36.24,37.44,-.95,-.71,'ice')
    p.ring(40.66,41.81,-2.7,-1.12,'turned')
    for r,surface in [(32.8,'rim'),(34.4,'blue'),(38.65,'blue'),(41.55,'rim')]:
        p.ring(r,r+.67,-5.5,-1.4,surface)
    p.ring(29.85,30.71,-10.4,-2.05,'rim')
    p.ring(30.71,32.26,-10.4,-7.3,'blue')
    p.finish('Light guide',m,.105)
    # Ten dark formers, nickel cheeks and four small brass clamps per winding.
    for i in range(10):
        a=i*tau/10
        p.polar_box(a,36.75,-8,(11.3,11.6,20.4),'graphite')
        for dr in (-5.87,5.87):
            p.polar_box(a,36.75+dr,-7.5,(1.22,12.7,22.5),'turned')
            for side in (-1,1):
                center=Matrix.Rotation(a,3,'Z') @ Vector((36.75+dr,side*4.52,3.8))
                p.box(center,(2.5,2.03,1.22),'brass',(0,0,a))
                p.rod(center+Vector((0,0,.61)),center+Vector((0,0,.97)),.78,'rim',12)
    p.finish('Coil shoes',m,.18)
    for i in range(10):
        turn=Matrix.Rotation(i*tau/10,3,'Z')
        for j in range(13):
            path=[]
            for cx,cy,angle in [(4.72,1.95,0),(-4.72,1.95,90),(-4.72,-17.95,180),(4.72,-17.95,270)]:
                for k in range(5):
                    a=radians(angle+22.5*k)
                    path.append(turn @ Vector((36.75+cx+.97*cos(a),(j-6)*.86,cy+.97*sin(a))))
            p.pipe(path+[path[0]],.411,'copper' if j%4 not in (0,1) else 'amber',8,False)
    p.finish('Copper windings',m)


def core(p,m):
    p.rod((0,0,-20),(0,0,-7.4),29.4,'white',144)
    p.ring(28.35,29.65,-9.4,-3.3,'turned')
    p.ring(27.4,28.35,-8,-3.25,'ice')
    p.rod((0,0,-7.4),(0,0,.92),9.23,'white',128)
    p.ring(9.23,10.31,-6,1.29,'rim')
    p.ring(10.31,10.86,-5.7,.71,'graphite')
    # The light shines through three concentric rings and two rows of windows.
    for r in (12.35,15.13,17.9):
        p.ring(r,r+1.03,-3.4,-.81,'graphite')
    for r,w in [(20.47,.99),(23.57,.85),(26.52,1.2)]:
        p.ring(r,r+w,-4.05,-1.35,'graphite')
    p.finish('Core',m,.11)
    for i in range(33):
        a=tau*i/33
        p.polar_box(a,24.08,-2.86,(5.5,2.12,3.02),'graphite')
        if i%11 not in (0,1,10):
            for j in (-1,1):
                x,y=(24.01+j*1.43)*cos(a),(24.01+j*1.43)*sin(a)
                p.rod((x,y,-1.35),(x,y,-1.11),.42,'turned',10)
    for i in range(3):
        a=tau*i/3+radians(71)
        p.polar_box(a+pi/3,15.85,-2.21,(10.8,.52,1.65),'graphite')
        p.polar_box(a,19.42,-.27,(15.4,4.38,2.35),'graphite')
        p.polar_box(a,24.17,.735,(6.4,9.46,2.03),'graphite')
        turn=Matrix.Rotation(a,3,'Z')
        for side in (-1,1):
            p.box(turn@Vector((16.28,side*.91,1.01)),(7.87,.47,.39),'turned',(0,0,a))
            for d in (22.48,25.47):
                pos=turn@Vector((d,side*2.53,1.77))
                p.rod(pos,pos+Vector((0,0,.49)),1.29,'turned',24)
                p.rod(pos+Vector((0,0,.49)),pos+Vector((0,0,.55)),.86,'black',6)
    p.finish('Grille',m,.085)


def build(scene):
    coll=bpy.data.collections.new('Heart.22')
    scene.collection.children.link(coll)
    root=bpy.data.objects.new('Heart.Root',None)
    coll.objects.link(root)
    root.empty_display_size=.046
    root.parent=scene.objects['Workshop.Root']
    root.location=(-1.483,-.873,.9551)
    root.rotation_euler.z=radians(18)
    root['Inscription']=' '.join(WORDS)
    root['Reference']='Iron Man (2008) 01:05:28, 01:39:24, 01:39:40. Placement adapted to the workshop.'
    p,m=Part(root),palette()
    stand(p,m)
    housing(p,m)
    coils(p,m)
    core(p,m)
    return root
