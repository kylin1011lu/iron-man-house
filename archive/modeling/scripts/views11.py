"""Render registered exterior plates, a neutral override, or full-scale detail crops.
Use on a disposable background session. Never saves materials or scene overrides.
"""
from pathlib import Path
import sys, time, json, hashlib
import bpy

root = Path(__file__).resolve().parents[1]
src = Path(bpy.data.filepath)
rev = src.stem[-2:]
assert bpy.app.background and src.stem in ['Malibu_'+v for v in ('09','10','11','12','13','14')]
s = bpy.context.scene
s.frame_set(1)
r = s.render
s.cycles.seed = 11
s.cycles.use_animated_seed = False
s.cycles.use_denoising = True
s.cycles.max_bounces = 7
s.cycles.transparent_max_bounces = 16
r.use_persistent_data = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.resolution_percentage = 100
sun = s.objects['Sun.WEST']
main = ['EXT_NEAR','EXT_PULLBACK','F003','F032','SITE_MATCH']
# Top left coordinates at the full film gate.
detail = {'JOIN':('EXT_NEAR',1440,485,1032,420),'JOIN_BACK':('EXT_PULLBACK',1550,503,731,297),
          'OUT':('BAY_OUT',1320,250,1200,1200),'IN':('BAY_IN',930,80,1600,950),
          'RAKE':('BAY_RAKE',800,330,1720,1170),
          'RIB':('EXT_NEAR',1870,720,1210,670), 'RIB_SIDE':('EXT_BUTTRESS',2220,798,1400,810),
          'RIB_ANGLE':('F032',1900,293,690,405), 'RIB_BACK':('EXT_PULLBACK',1750,630,990,480),
          'WEST':('EXT_NEAR',334,249,1450,865), 'WELLS':('SITE_MATCH',805,675,1570,921),
          'EAST':('EXT_PULLBACK',2350,365,750,483),'LIP':('EXT_NEAR',1670,265,1700,1080)}
job, count, *views = sys.argv[sys.argv.index('--')+1:]
if job=='sample' and rev=='11':
    # Borrow exactly the three saved study cameras, never the new window geometry.
    with bpy.data.libraries.load(str(root/'build/Malibu_12.blend'),link=False) as (lib,added):
        added.objects=[name for name in lib.objects if name in ('BAY_OUT','BAY_IN','BAY_RAKE')]
    for camera in added.objects:s.collection.objects.link(camera)
    bpy.context.view_layer.update()
folder = root/'previews'/'exterior11'/rev/job
if job in ('aerial','moon','plan14'):
    assert rev in ('11','13','14')
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(root/'scripts'))
    if rev=='11':
        from site13 import camera
        camera()
    if job=='plan14':
        assert rev in ('13','14')
        if rev=='13':
            from outline14 import plan_camera
            plan_camera()
    if job=='moon':
        from dusk13 import apply
        apply(s)
    folder=root/'previews'/('revision14' if rev=='14' or job=='plan14' else 'revision13')/rev/job
folder.mkdir(exist_ok=True,parents=True)
if job=='clay':
    m=bpy.data.materials.new('Inspection grey')
    m.use_nodes=True
    mat=m.node_tree.nodes.get('Principled BSDF')
    mat.inputs['Base Color'].default_value=(.48,.48,.48,1)
    mat.inputs['Roughness'].default_value=.82
    bpy.context.view_layer.material_override=m
full = job in ['detail','bay','joins']
w,h = (3840,1608) if full else (1920,804)
if job=='plan14':h=1120
r.resolution_x=w
r.resolution_y=h
s.cycles.samples=int(count)
manifest = {'source':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'engine':r.engine,'version':bpy.app.version_string,'device':s.cycles.device,
            'film_gate':[w,h],'samples':int(count),'seed':s.cycles.seed,'max_bounces':s.cycles.max_bounces,
            'view':[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma],
            'sun':[list(sun.rotation_euler),sun.data.energy,sun.data.angle],'plates':{}}
for key in views or main:
    camera,x,y,a,b = detail.get(key,(key,0,0,w,h))
    assert full or key not in detail
    s.camera = cam = s.objects[camera]
    s.view_settings.exposure=manifest['view'][2]+cam.get('preview_delta_ev',0.)
    r.use_border = r.use_crop_to_border = (w,h)!=(a,b)
    if r.use_border:
        r.border_min_x=(x+.03)/w
        r.border_max_x=(x+a+.03)/w
        r.border_min_y=(h-y-b+.03)/h
        r.border_max_y=(h-y+.03)/h
    r.filepath=str(folder/(key+'.png'))
    t=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed=time.perf_counter()-t
    manifest['plates'][key]={'camera':camera,'crop':[x,y,a,b],'seconds':round(elapsed,3),'exposure':s.view_settings.exposure,
        'matrix':[list(row) for row in cam.matrix_world],'lens':cam.data.lens,
        'shift':[cam.data.shift_x,cam.data.shift_y],'sensor':[cam.data.sensor_width,cam.data.sensor_fit]}
    (folder/'render.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('PLATE',rev,key,round(elapsed,2),flush=True)
