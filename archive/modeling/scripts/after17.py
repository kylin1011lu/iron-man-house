"""Additional sight lines, waterfall finish and lighting for the night plates."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from studio import group,link,area,mat,rod,arc

def cameras():
    s=bpy.context.scene
    group('57 / Survey • cove and return')
    for name,eye,aim,lens,ref in [
            ('GARDEN_17',(-16,-41,10.1),(-20.37,7,3.29),45,'EXT_POOL'),
            ('REVERSE_17',(-7.245,10.48,1.362),(1.,12.58,1.475),18.9,'LIVING_REVERSE'),
            ('AXIAL_17',(-4.87,8.15,1.081),(-4.56,19,1.091),24.4,'ATRIUM_AXIAL'),
            ('CASCADE_17',(-1.56,13.29,1.43),(-1.135,18.5,1.239),26.7,'STAIRS'),
            ('SETTEE_17',(-2.49,10.68,1.17),(-2.88,4.49,1.015),22.8,'LIVING_NIGHT')]:
        o=link(bpy.data.objects.new(name,bpy.data.cameras.new(name)))
        o.data.clip_start=.024
        o.data.clip_end=12000
        o.data.lens=lens
        o.location=eye
        o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
        o['reference']=ref
    c=s.objects['SITE_13']
    for label,lens,x,y,ref in [('ROOF_17',166,.382,.66,'EXT_ROOF'),('APPROACH_17',132,.405,.623,'EXT_APPROACH')]:
        o=link(bpy.data.objects.new(label,c.data.copy()))
        o.data.name=label
        o.matrix_world=c.matrix_world
        o.data.lens=lens
        o['reference']=ref
        bpy.context.view_layer.update()
        p=world_to_camera_view(s,o,Vector((3.915,18.35,9.23)))
        o.data.shift_x+=p.x-x
        o.data.shift_y+=(p.y+y-1)*s.render.resolution_y/s.render.resolution_x
    bpy.context.view_layer.update()

def apply():
    group('57b / Atrium • falling water')
    # The screen, catchment, water bed, cut stringers and stairs keep their
    # footprint. Stretched noise and the highlights follow the curved screen.
    film=bpy.data.materials['Atrium | water film'].node_tree
    n=film.nodes
    n['Vector Math'].inputs[1].default_value=(3.91,3.91,.295)
    n['Map Range'].inputs[3].default_value=.867
    n['Map Range'].inputs[4].default_value=.43
    b=n['Principled BSDF']
    b.inputs['Roughness'].default_value=.111
    b.inputs['Metallic'].default_value=.23
    b.inputs['Emission Strength'].default_value=.128
    film.links.new(n['Color Ramp'].outputs[0],b.inputs['Emission Color'])
    n['Bump'].inputs['Distance'].default_value=.006
    n=bpy.data.materials['Screen | highlights'].node_tree.nodes
    next(v for v in n if v.type=='MIX_SHADER').inputs[0].default_value=.406
    n['Principled BSDF'].inputs['Emission Strength'].default_value=.28
    lip=mat('Rill | pale brass',(1.,.744,.318),.24,.64,glow=.95)
    rod('Rill | collector trim',[(x,y,.665)for x,y in arc(0,18.5,2.208,1,179,124)],.008,lip)
    a=area('Rill | reflected light',(-.7,19.3,.711),(-.67,20.64,2.91),12,1.36,.13,(1,.85,.58))
    a.visible_glossy=False
    bpy.context.view_layer.update()

def night():
    """Only used after the 16 twilight preset in an unsaved session."""
    s=bpy.context.scene
    group('57c / Dusk • portico and pool')
    for lamp in s.objects:
        if lamp.type=='LIGHT' and lamp.name.startswith(('Salon17 | Overhead','Salon17 | Ceiling bounce',
                'Salon17 | Cove light','Salon17 | Window gradient','West suite | Morning',
                'West suite | Bedside daylight','West suite | Low west window','West suite | Woven wash')):
            lamp.data.energy*=.015
        if lamp.type=='LIGHT' and lamp.name.startswith(('Toplight','Bounce','Music | ceiling wash','Music | piano edge','Short | wash','Court | art','Court | low','Hall | reflected','Stair | wash','Evening | Pebbles','Salon | canvas wash','Salon17 | Vessel','Salon17 | Alcove art')):
            lamp.data.energy*=.17
    def bs(key):
        return bpy.data.materials[key].node_tree.nodes['Principled BSDF'].inputs
    for k in ('Salon17 | Satin opal','Cove | bleached sand'):
        if k in bpy.data.materials:bs(k)['Emission Strength'].default_value=.019
    for lamp in bpy.data.collections['21f / Atrium • evening fixtures'].objects:
        lamp.hide_render=lamp.hide_viewport=False
    s.objects['Descending | step wash'].data.energy=35
    s.objects['Stair | wash'].data.energy=12
    s.objects['Cove | amber grazing'].data.energy=12
    s.objects['Sun.WEST'].data.energy=.295
    for key in ('Rill | reflected light','Evening | Rivulets','Cove | amber grazing'):
        s.objects[key].data.color=(.684,.978,.753)
    emission=bs('Atrium | water film')
    emission['Emission Strength'].default_value=.043
    # Preserve the silhouette of the cantilevered flight behind the water.
    film=bpy.data.materials['Atrium | water film'].node_tree.nodes
    film['Map Range'].inputs[3].default_value=.925
    film['Map Range'].inputs[4].default_value=.576
    bs('Screen | highlights')['Emission Strength'].default_value=.195
    for k in ('Dume IV | sage ridgeline','Cove | marine terrace'):
        bpy.data.materials[k].node_tree.nodes['Map Range'].inputs[4].default_value=.008
    bs('Cove | bedded sandstone')['Emission Strength'].default_value=.002
    sea=bpy.data.materials['Sea | datum'].node_tree.nodes
    sea['Vector Math'].inputs[1].default_value=(.66,1.79,1.)
    sea['Bump'].inputs['Distance'].default_value=.385
    sea['Bump.001'].inputs['Distance'].default_value=.039
    b=bs('Pool | mass')
    b['Emission Color'].default_value=(.064,.556,.645,1)
    b['Emission Strength'].default_value=.91
    b['Roughness'].default_value=.23
    b['Specular IOR Level'].default_value=.35
    glow=mat('Dusk | approach marker',(1,.831,.622),.44,glow=9.)
    for j,p in enumerate(o for o in list(s.objects) if o.name.startswith('Paver light')):
        slot=p.material_slots[0]
        slot.link='OBJECT'
        slot.material=glow
        if j%2==0:
            center=p.matrix_world@(sum((Vector(v) for v in p.bound_box),Vector())/8)
            assert 6.7<(center-Vector((-4,46,0))).length<14.9
            area('Dusk | pools of light',center+Vector((0,0,.63)),center,8,.45,.45)
    area('Dusk | palm',(-31,3,1.5),(-25,8,7.1),340,2.6,.48)
    area('Dusk | canopy',(-23,39,6),(-17,33,1),420,2.2,.65)
    area('Dusk | south rim',(7,3,10),(12,9,5.8),690,2.8,.64)
    area('Dusk | upper flight',(-2.9,18.54,2.93),(-2.63,21.94,2.64),30,1.41,.82,(1,.799,.484))
    area('Dusk | landing',(-.18,16.38,2.86),(-.25,18.94,.08),24,1.5,.57,(.91,.92,.73))
    area('Dusk | salon table',(-2.96,6.71,2.48),(-3.91,5.2,.22),38,.96,.47)
    area('Dusk | piano rim',(6.76,4.31,2.63),(6.89,7.21,1.69),29,.52,1.12,(.69,.834,.989))
    area('Dusk | gallery rim',(-.77,12.64,2.6),(3.14,13.5,.2),18,1.67,.74,(.89,.898,.78))
    area('Dusk | rim light',(-.3,9.8,2.58),(-.9,5.7,.81),14,2.44,.3,(1,.763,.484))
    for lamp in bpy.data.collections['57c / Dusk • portico and pool'].objects:
        lamp.visible_glossy=lamp.visible_transmission=False
    bpy.context.view_layer.update()
