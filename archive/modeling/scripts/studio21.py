"""Standalone vehicle inspection. Example: blender -b -t 5 -P scripts/studio21.py -- cobra /tmp/cobra 920 8 front side"""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fleet21,plates16

def studio():
    key, out, width, samples, *views=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    root=bpy.data.objects.new('Study',None)
    s.collection.objects.link(root)
    fleet21.assemble(key, root, fleet21.palette(), 'wheels' not in views)
    if 'wheels' in views: views.remove('wheels')
    w=bpy.data.worlds.new('Cyclorama')
    w.use_nodes=True
    w.node_tree.nodes.get('Background').inputs[0].default_value=(.198,.212,.246,1)
    s.world=w
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(fleet21.finish('Slate',(.093,.101,.11),.36,.18))
    def softbox(pos, sx, sy, power, tint):
        d=bpy.data.lights.new('Panel','AREA')
        d.shape='RECTANGLE'
        d.size,d.size_y,d.energy,d.color=sx,sy,power,tint
        o=bpy.data.objects.new(d.name,d)
        s.collection.objects.link(o)
        o.location=pos
        o.rotation_euler=(Vector((0,0,.55))-o.location).to_track_quat('-Z','Y').to_euler()
    softbox((2.45,1.4,4.9),4.2,2.1,490,(.94,.967,1))
    softbox((-2.39,-1,3.55),6.4,.85,540,(1,.917,.815))
    softbox((-3.6,3.3,1.32),2.7,1.88,162,(.887,.94,1))
    softbox((1,-4.5,2.13),4.5,1.26,390,(.78,.875,1))
    cam=bpy.data.cameras.new('Inspection')
    o=bpy.data.objects.new('Inspection',cam)
    s.collection.objects.link(o)
    s.camera=o
    plates16.setup(s,'METAL')
    s.render.resolution_x=int(width)
    s.render.resolution_y=int(int(width)*.54)
    s.cycles.samples=int(samples)
    s.view_settings.look='AgX - Medium High Contrast'
    for view in views or ['front']:
        pos,lens={'front':((-5.55,6.25,2.28),60),'side':((-10,.05,1.45),65),
                  'rear':((5.3,-6.2,2.48),57),'nose':((.01,7.23,1.4),80),
                  'high':((-4.55,5.7,5.8),51),'low':((-5.41,6.44,.81),60)}[view]
        cam.lens=lens*{'tesla':1.07,'audi':.986,'cobra':1.02}.get(key,.928)
        o.location=pos
        o.rotation_euler=(Vector((0,0,.537))-o.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=out+'-'+view+'.png'
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':studio()
