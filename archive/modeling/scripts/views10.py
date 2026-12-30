"""Render matched 09/10 views and two isolated axonometric views of the actual 10 meshes."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
from studio import group, area, link, box, slab
import stair10, stair05, door05

s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
dst=Path(args[0]).resolve()
dst.mkdir(exist_ok=True,parents=True)
width=int(args[1])
r=s.render
r.resolution_x=width
r.resolution_percentage=100
r.use_border=False
r.use_persistent_data=True
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
s.cycles.samples=int(args[2])
s.cycles.use_denoising=True
s.cycles.max_bounces=6
s.cycles.transparent_max_bounces=16


def study(view):
    upper=view=="UPPER"
    section=view=="SECTION"
    group('10 / Section studio')
    keep={stair10.UP,stair10.PLATFORM,stair05.POOL} if upper else {stair10.DOWN}
    if section:
        keep.update((stair10.UP,stair10.PLATFORM))
    for ob in s.objects:
        visible=any(c.name in keep for c in ob.users_collection)
        if upper:
            if ob.type=='LIGHT' or ob.name.startswith(('Landing | returning','Landing | recessed','Water screen','Curtain |','Screen | seam','Screen | weir')):
                visible=False
        else:
            if ob.name.startswith(('Workshop door |','Workshop | door','Workshop | hinge','Workshop | screen',
                                   'Workshop | glazing','Workshop | gravel','Workshop | washed','Workshop | cove',
                                   'Workshop | transom','Stair print |','Landing | West')):
                visible=True
        if section and ob.name.startswith(('Landing | returning','Landing | recessed','Workshop |','Workshop door |','Stair print |')):
            visible=False
        ob.hide_render=not visible
    if not upper:
        # Crop the real floor, wall lining and threshold in the disposable render scene.
        mask=box('Section volume',(5.16,21.68,stair10.B+1.09),(2.82,2.56,3.06),None)
        mask.hide_render=True
        for part in list(s.objects):
            if part.name=='Garage slab' or (not section and part.name.startswith('Stair | limestone panel') and
                    3.34<part.location.x<6.88 and part.location.z<0):
                part.hide_render=False
                mod=part.modifiers.new('Section','BOOLEAN')
                mod.solver='EXACT'
                mod.operation='INTERSECT'
                mod.object=mask
    if section:
        # Small pieces of the real decks beyond the two west thresholds.
        for name,level,start,limit in [('01 | Main continuous slab',0,stair10.LOWER_START,5.87),
                                       ('Upper gallery',stair10.U,stair10.UPPER_END,8.18)]:
            deck=s.objects[name]
            deck.hide_render=False
            footprint=stair10.band(stair10.line,start-.02,limit,-1.055 if level else -.862,.977,18)
            mask=slab('Section | gallery cut',footprint,level-1.,level+.15,None)
            mask.hide_render=True
            mod=deck.modifiers.new('Section','BOOLEAN')
            mod.solver='EXACT'
            mod.operation='INTERSECT'
            mod.object=mask
    centre=Vector((-.91,19.63,1.12) if upper else (1.26,21.00,-2.34))
    if section:
        centre=Vector((-.42,20.05,-.25))
    ob=link(bpy.data.objects.new('Top view',bpy.data.cameras.new('Axonometric')))
    ob.location=centre+Vector((1,-10,21) if upper else (1,-9,16))
    if section:
        ob.location=centre+Vector((5,-27,2.45))
    ob.rotation_euler=(centre-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.data.type='ORTHO'
    ob.data.ortho_scale=12.55 if upper else 13.35
    if section:
        ob.data.ortho_scale=16.2
    s.camera=ob
    s.world=bpy.data.worlds.new('Stone | studio')
    s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.012,.023,.027,1.)
    area('Section | key',(-6.,14.,8.),centre,1530,5,5,(1,.85,.62))
    area('Section | bounce',(6.,22.,7.),centre,1080,6,4,(.8,.9,1.))
    area('Section | rim',(-3.,25.,5.),centre,860,5,3,(1.,.8,.56))
    s.view_settings.exposure=.5
    r.resolution_y=round(width*.675)
    if section:
        area('Section | return',(3,16,-.9),(2,22,-3.2),460,5,3,(1,.87,.69))
        r.resolution_y=round(width*.714)


for name in args[3:]:
    door05.closed(name=='GARAGE_DOOR')
    if name in ('UPPER','LOWER','SECTION'):
        assert Path(bpy.data.filepath).stem=='Malibu_10'
        study(name)
    else:
        r.resolution_y=round(width*1608/3840)
        stair05.interior_light(s,True,atrium=name!='GARAGE_DOOR')
        if name!='GARAGE_DOOR' and 'Short | wash' in s.objects:
            # The legacy preset resets two lamps. Keep their new stair-specific aim and levels.
            s.objects['Cove | amber grazing'].data.energy=62
            s.objects['Descending | step wash'].data.energy=24
        if name.startswith('ATRIUM'):
            camera='ATRIUM_TURN' if name=='ATRIUM' else name
            s.camera=s.objects.get(camera) or stair10.atrium_camera(camera)
        elif name=='GARAGE_DOOR':
            s.camera=s.objects['DOOR_MATCH']
            s.view_settings.exposure=-.68
        else:
            s.camera=s.objects[name]
    r.filepath=str(dst/(name+'.png'))
    bpy.ops.render.render(write_still=True)
