"""Isolate the saved stairs, clip the actual three decks, and render without saving the scene."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
from studio import group,box,area,link

assert bpy.app.background and Path(bpy.data.filepath).stem=='Malibu_05'
sc=bpy.context.scene
group('05 | Stair detail')
decks=('Garage slab','01 | Main continuous slab','Upper gallery')
for o in sc.objects:
    o.hide_render=not (o.name in decks or o.name.startswith(('Flight.','Tread |','Landing | cut stone','B1 |',
        'Stair | limestone panel','Atrium | recess backing','West print','Gallery | console','Gallery | tray','Console | plant')))
# Sample the stairwell from just inside the reveal to the back of the panel lining.
clip=box('Cut plane',(-.44,22.1,-.15),(14.25,2.23,10.13),None)
clip.hide_render=True
for o in list(sc.objects):
    if o.hide_render:continue
    if o.name in decks or o.name.startswith(('Stair | limestone panel','Atrium | recess backing')):
        mod=o.modifiers.new('Section box','BOOLEAN')
        mod.operation='INTERSECT';mod.solver='EXACT';mod.object=clip
cam=link(bpy.data.objects.new('Stair | orthogonal',bpy.data.cameras.new('Axonometric')))
aim=Vector((-.44,22.1,-.15))
cam.location=aim+Vector((9.,-24.,11.4))
cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=16.15
sc.camera=cam
sc.world=bpy.data.worlds.new('Studio | charcoal')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.011,.021,.027,1.)
area('Slice | left',(-6.,13.,7.),aim,1610,8,7)
area('Slice | fill',(6.,15.,4.),aim,950,5,4,(.8,.9,1.))
area('Slice | lower',(-2.,15.,-.53),(-1.,22.,-4.),470,6,2)
sc.view_settings.exposure=.11
sc.render.resolution_x=1640;sc.render.resolution_y=1330;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.use_border=False
sc.cycles.samples=12;sc.cycles.max_bounces=4;sc.cycles.use_denoising=True
sc.render.filepath=str(root/'previews/revision05/CUTAWAY.png')
bpy.ops.render.render(write_still=True)
