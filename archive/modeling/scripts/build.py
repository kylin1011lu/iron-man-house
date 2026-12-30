"""Run in a fresh factory Blender background process only."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
import residence as R
assert bpy.app.background and not bpy.data.filepath, 'Use blender -b --factory-startup -P scripts/build.py'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Malibu • spatial study 01'
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=24
s.cycles.max_bounces=7
s.cycles.transparent_max_bounces=12
s.cycles.use_denoising=True
s.render.resolution_x=3840
s.render.resolution_y=1608
s.render.resolution_percentage=100
s.render.fps=24
s.render.fps_base=1.001
s.render.image_settings.file_format='PNG'
s.render.filepath='//../previews/'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Cool white sky')
s.world=world
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.72,.825,1,1)
bg.inputs[1].default_value=.66
R.init()
for fn in (R.platforms,R.roofs,R.rooms,R.garage):
    print('BUILD',fn.__name__,flush=True)
    fn()
if hasattr(R,'coast'):R.coast()
group('70 / Daylight + practicals')
sun=bpy.data.lights.new('Sun','SUN')
sun.energy=3.1
sun.angle=.13
sun.color=(1,.88,.716)
source=link(bpy.data.objects.new('Sun.WEST',sun))
source.rotation_euler=Vector((.68,1.,-1.08)).to_track_quat('-Z','Y').to_euler()
for x,y in [(-5,6),(3,7),(-2,12),(2,13),(-4,24),(6,20),(-18,21),(-29,20)]:
    area('Bounce',(x,y,3.77),(x,y,0),124,4,3)
for x in [-7,-2,3,8]:
    area('Service',(x,10.6,-1.13),(x,9,-4),253,4,4,(.91,.95,1))
    area('Wash',(x,4.6,-1.22),(x,2,-4),180,2,1)
area('Toplight',(0,18.5,7.99),(0,18.5,1),900,4,4)
area('Ramp',(18,10,-1.15),(18,10,-4),620,4,4)
area('Suite',(-23,22,8.09),(-23,22,4.72),320,5,5)
group('00 / Cameras • film references')
cameras={}
def cam(name,pos,aim,f,ref=None):
    cd=bpy.data.cameras.new(name)
    cd.lens=f;cd.sensor_width=36;cd.sensor_fit='HORIZONTAL'
    cd.clip_start=.04;cd.clip_end=2200;cd.passepartout_alpha=1
    o=link(bpy.data.objects.new(name,cd));o.location=pos
    o.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    if ref:
        im=ROOT/'references'/('luma' if ref=='EXT_SITE' else 'frames')/(ref+'.jpg')
        if im.is_file():
            v=cd.background_images.new()
            v.image=bpy.data.images.load(str(im),check_existing=True)
            v.image.pack()
            v.image.filepath='//../'+im.relative_to(ROOT).as_posix()
            v.alpha=.45;v.display_depth='FRONT'
            cd.show_background_images=False
            o['reference']=ref
    cameras[name]=o
    return o
fit=json.loads((ROOT/'reports/camera_fit.json').read_text())
for n,(x,y,z,angle,pitch,lens) in fit['cameras'].items():
    a=radians(angle);d=radians(pitch)
    cam(n,(x,y,z),(x-sin(a)*cos(d),y+cos(a)*cos(d),z-sin(d)),lens,n)
cam('EXT_SITE',(-26,94,91),(-7.12,14.4,5.85),31.5,'EXT_SITE')
cam('F004',(1.72,15.08,1.53),(-4.82,5.94,1.53),24,'F004')
cam('LIVING_REVERSE',(-7.4,11,1.34),(2.65,12.55,1.43),19.3,'LIVING_REVERSE')
cam('GARAGE',(-9.69,9.29,-3.04),(11.2,9.21,-3.52),18.9,'GARAGE')
cam('GARAGE_DOOR',(-1.1,9.05,-3.13),(-.54,14.7,-3.37),24,'GARAGE_DOOR')
cam('BEDROOM',(-27.97,25.26,6.26),(-23.84,20.27,5.74),20,'BEDROOM')
cam('ATRIUM',(-6.44,14.1,1.53),(.8,20.45,1.94),22,'STAIRS')
cam('DRIVE',(-3.5,40,1.64),(-3,26.1,2.35),21)
cam('AXON',(68,-93,79),(-5,14,1),44)
cam('WATERLINE',(21,-43,-8),(1,2,1),37)
cam('POOL',(-45.2,6.3,1.52),(-16,13,2.56),26)
import routes
routes.install(s,cam)
s.camera=cameras['EXT_NEAR']
# Leave unobstructed rig markers in a separate, hidden collection for 2D checks.
guides=group('90 / Fitted landmarks • toggle to inspect')
for key, info in fit['points'].items():
    o=link(bpy.data.objects.new('REF.'+key,None))
    o.location=info['world'];o.empty_display_type='SPHERE';o.empty_display_size=.20
    o.show_name=True;o.show_in_front=True
    o['kind']='Fitted point • not a measured length'
guides.hide_viewport=True
s.timeline_markers.new('DRIVE_IN end',frame=cameras['DRIVE_IN']['end_frame'])
s.timeline_markers.new('WALK_GARAGE end',frame=cameras['WALK_GARAGE']['end_frame'])
s.timeline_markers.new('WALK_SUITE end',frame=cameras['WALK_SUITE']['end_frame'])
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type!='VIEW_3D':continue
        space=a.spaces.active
        space.overlay.show_overlays=False
        space.clip_end=2600
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=8.
        space.region_3d.view_distance=70.
        space.region_3d.view_location=(-8,11,1)
        space.shading.light='STUDIO'
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.shading.cavity_type='BOTH'
        space.shading.show_object_outline=False
s['Stage']='Connected layout v01 / preliminary. Cabinetry, furnishings and site are study geometry.'
s['Reference']='Enable Camera > Background Images for the matching shot. Metres. +Y inland.'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=s.camera
print('Built',len(bpy.data.objects),'objects',len(bpy.data.images),'images',flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/Malibu_01.blend'),compress=True,relative_remap=False)
