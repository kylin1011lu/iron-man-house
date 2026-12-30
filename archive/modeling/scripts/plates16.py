"""Same-camera contact sheets. No changes are saved to either house."""
import bpy,time,json,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))


def setup(s,device):
    r=s.render
    r.engine='CYCLES'
    r.resolution_percentage=100
    r.use_persistent_data=True
    r.use_border=False
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.image_settings.compression=15
    c=s.cycles
    c.use_animated_seed=False
    c.seed=16
    c.use_denoising=True
    c.max_bounces=6
    c.transparent_max_bounces=16
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_prefilter='FAST'
    c.denoising_use_gpu=(device=='METAL')
    c.device='CPU'
    if device=='CPU':return ['CPU']
    prefs=bpy.context.preferences.addons['cycles'].preferences
    dev=prefs.get_devices_for_type(device)
    names=[d.name for d in dev if d.type==device]
    if not names:raise RuntimeError('Missing render device '+device)
    prefs.compute_device_type=device
    for d in dev:d.use=(d.type==device)
    c.device='GPU'
    return names


def night(s):
    import dusk13
    dusk13.apply(s)
    if 'Marine layer' in bpy.data.materials['Sea | datum'].node_tree.nodes:
        bpy.data.materials['Sea | datum'].node_tree.nodes['Marine layer'].inputs[1].default_value=.004
        # Remove the daylight fill on the cliff and the dry scrub at night.
        bpy.data.materials['Cliff | mass'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.002
        for key in ['Dume IV | salt scrub and sage','Dume • coastal chaparral','Coastal scrub']:
            for m in s.objects[key].data.materials:
                n=m.node_tree.nodes.get('Principled BSDF')
                if n:n.inputs['Emission Strength'].default_value=.0005


if __name__=='__main__':
    src=Path(bpy.data.filepath)
    assert src.stem in ['Malibu_14','Malibu_16'] and bpy.app.background
    rev=src.stem[-2:]
    folder=root/'previews/revision16'/rev
    folder.mkdir(exist_ok=True,parents=True)
    s=bpy.context.scene
    s.frame_set(1)
    device,w,k,*names=sys.argv[sys.argv.index('--')+1:]
    if rev=='14':
        with bpy.data.libraries.load(str(root/'build/Malibu_16.blend'),link=False) as (_,data):
            data.objects=[n for n in names if n not in s.objects and n!='DUSK']
        for o in data.objects:s.collection.objects.link(o)
        bpy.context.view_layer.update()
    labels=setup(s,device)
    s.cycles.samples=int(k)
    r=s.render
    r.resolution_x=int(w);r.resolution_y=round(int(w)*1608/3840)
    base=s.view_settings.exposure
    meta=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),version=bpy.app.version_string,
              device=labels,samples=int(k),seed=s.cycles.seed,gate=[r.resolution_x,r.resolution_y],plates={})
    for name in names:
        if name=='DUSK':
            assert names[-1]==name
            night(s)
        s.camera=cam=s.objects['SITE_13' if name=='DUSK' else name]
        delta={'F004':.54,'LOUNGE_16':.18,'LIVING_REVERSE':.25,
               'ATRIUM_TURN':.19,'BAY_IN':.18,'BAY_RAKE':.45}.get(name,cam.get('preview_delta_ev',0.))
        s.view_settings.exposure=base+delta
        r.filepath=str(folder/(name+'.png'))
        t=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        meta['plates'][name]=dict(camera=cam.name,pose=[list(row) for row in cam.matrix_world],
            lens=cam.data.lens,shift=[cam.data.shift_x,cam.data.shift_y],seconds=round(time.perf_counter()-t,3),
            exposure=s.view_settings.exposure)
        (folder/'render.json').write_text(json.dumps(meta,indent=2)+'\n')
