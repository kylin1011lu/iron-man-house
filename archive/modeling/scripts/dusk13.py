"""Apply once to a disposable render session for the landward aerial views."""
import bpy
from mathutils import Vector


def apply(scene):
    def shader(name):
        nodes = bpy.data.materials[name].node_tree.nodes
        return next(n for n in nodes if n.type == 'BSDF_PRINCIPLED').inputs

    def area(name, position, target, watts, width, height, color=(1, .71, .48)):
        lamp = bpy.data.lights.new('Moonrise | ' + name, 'AREA')
        lamp.shape = 'RECTANGLE'
        lamp.size, lamp.size_y = width, height
        lamp.energy, lamp.color = watts, color
        obj = bpy.data.objects.new(lamp.name, lamp)
        scene.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

    world = scene.world.node_tree
    sky = next(n for n in world.nodes if n.type == 'BACKGROUND')
    for link in list(sky.inputs['Color'].links):
        world.links.remove(link)
    sky.inputs['Color'].default_value = (.021, .032, .056, 1)
    sky.inputs['Strength'].default_value = 1
    moon = scene.objects['Sun.WEST']
    moon.rotation_euler = Vector((.448, 1.114, -1)).to_track_quat('-Z', 'Y').to_euler()
    moon.data.energy, moon.data.color, moon.data.angle = .185, (.73, .84, 1), .049

    # Keep the two wind-driven normals, with a wider swell for the moon track.
    sea = shader('Sea | datum')
    sea['Emission Strength'].default_value = 0
    sea['Roughness'].default_value = .146
    for node in bpy.data.materials['Sea | datum'].node_tree.nodes:
        if node.type == 'VALTORGB':
            for point in node.color_ramp.elements:
                point.color = (.034, .055, .084, 1)
        if node.type == 'BUMP':
            distance = node.inputs['Distance']
            distance.default_value = .437 if distance.default_value > .1 else .0335
        if node.type == 'TEX_NOISE' and .1 < node.inputs['Scale'].default_value < 1:
            node.inputs['Detail'].default_value = 2.7
            node.inputs['Scale'].default_value = .45
    pool = shader('Pool | mass')
    pool['Emission Strength'].default_value = .001
    pool['Base Color'].default_value = (.006, .012, .018, 1)
    pool['Roughness'].default_value = .41
    pool['Specular IOR Level'].default_value = .09

    # Object overrides leave the shared mesh slots intact.
    glass = shader('Oculus | diffusing glass')
    glass['Emission Color'].default_value = (1, .85, .66, 1)
    glass['Emission Strength'].default_value = 1.4
    rear = bpy.data.materials['Oculus | diffusing glass'].copy()
    shader(rear.name)['Emission Strength'].default_value = .34
    slot = scene.objects['Lounge oculus.Glass'].material_slots[0]
    slot.link, slot.material = 'OBJECT', rear
    strip = bpy.data.materials['Light / slots'].copy()
    shader(strip.name)['Emission Strength'].default_value = .39
    for obj in scene.objects:
        if obj.name.startswith(('East slot', 'Lounge clerestory.', 'Canopy | recessed')):
            slot = obj.material_slots[0]
            slot.link, slot.material = 'OBJECT', strip

    area('cross light', (-34, 4, 18), (-24, 24, 8), 180, 18, 10, (.69, .82, 1))
    area('lower cove', (10, 14, 7.1), (10, 12, 5.8), 112, 6, .32)
    area('mid cove', (-4, 11, 6.82), (-4, 9.3, 5.8), 500, 8, .32)
    area('rear reveal', (3, 4.7, 5.18), (3, 3.7, 4.4), 82, 6, .32)
    area('crescent', (1, 22.6, 8.1), (0, 25, 7), 14, 2.4, .45)
    area('entry', (-3.5, 29.9, 3.45), (-3.5, 29, 0), 680, 4, .6)
    area('portico', (-9, 28.8, 3.4), (-9, 27, 1), 520, 2.5, .3)
    area('arcade', (-16, 28.8, 3.2), (-16, 30, 0), 440, 3, .5)
    area('east wing', (20, 36.5, 7.6), (20, 35, 4.4), 740, 9, 1)
    area('west wing', (-23, 30, 4), (-23, 31, 0), 220, 1.2, 1)

    area('visor wash', (-6.5, 1.2, 5.05), (-6.3, -.7, 3.9), 160, 5, .35)
    area('gate', (-19, 26.5, 6.9), (-19, 28.1, 3.9), 370, 4, .65)
