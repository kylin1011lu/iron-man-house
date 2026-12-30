"""Render a subset of the edited 16 camera, with restartable per-frame reports.
The same .blend, this script, plates16.py and dusk13.py are sufficient on each worker.
"""
from pathlib import Path
import argparse,sys,os,time,json,hashlib
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plates16 import setup,night

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--device',choices=['CPU','METAL','CUDA','OPTIX'],required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--width',type=int,choices=[640,768,960,1280,1920,3840],default=3840)
    parser.add_argument('--samples',type=int,required=True)
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int)
    parser.add_argument('--stride',type=int,default=1)
    parser.add_argument('--exr',action='store_true')
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath)
    assert bpy.app.background and src.stem=='Malibu_16'
    s=bpy.context.scene
    s.camera=cam=s.objects['TOUR_16']
    shots=json.loads(cam['edit_json'])
    last=cam['end_frame'] if a.last is None else a.last
    assert 1<=a.first<=last<=cam['end_frame'] and a.stride>0 and a.samples>0
    out=a.out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    if a.exr:(out/'linear').mkdir(exist_ok=True)
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    devices=setup(s,a.device)
    s.cycles.samples=a.samples
    r=s.render
    r.resolution_x=a.width
    r.resolution_y=round(a.width*1608/3840)
    assert r.resolution_y%2==0
    r.resolution_percentage=100
    exposure=s.view_settings.exposure
    c=s.cycles
    c.sample_clamp_indirect=4.0
    c.diffuse_bounces=3
    c.glossy_bounces=3
    c.transmission_bounces=6
    c.use_adaptive_sampling=True
    c.adaptive_threshold=.048
    c.adaptive_min_samples=min(4,a.samples)
    c.use_animated_seed=False
    c.seed=16
    config=dict(sha256=digest,shots=shots,gate=[r.resolution_x,r.resolution_y],
                fps=[24000,1001],samples=a.samples,exr=a.exr,seed=c.seed,
                engine=r.engine,version=bpy.app.version_string,view=s.view_settings.view_transform)
    configfile=out/'job.json'
    if configfile.exists():assert json.loads(configfile.read_text())==config, 'Output belongs to a different job'
    else:configfile.write_text(json.dumps(config,indent=2)+'\n')
    dark=False
    for i in range(a.first,last+1,a.stride):
        png=out/f'{i:04d}.png'
        exr=out/'linear'/f'{i:04d}.exr'
        stamp=png.with_suffix('.json')
        if stamp.exists():
            prev=json.loads(stamp.read_text())
            assert prev['sha256']==digest and prev['frame']==i and prev['bytes']==png.stat().st_size
            if a.exr:assert prev['exr_bytes']==exr.stat().st_size
            continue
        shot=next(sh for sh in shots if sh['start']<=i<=sh['end'])
        if shot['night'] and not dark:
            night(s);dark=True
        assert dark==shot['night']
        s.view_settings.exposure=exposure+shot['delta_ev']
        s.frame_set(i)
        t=time.perf_counter()
        # One render. Save scene-linear data and a display-referred copy with the shot's exposure.
        bpy.ops.render.render()
        result=bpy.data.images['Render Result']
        def save(name):
            part=name.with_name(f'.{os.getpid()}-{name.name}')
            result.save_render(filepath=str(part),scene=s)
            assert part.stat().st_size>4096
            part.replace(name)
        if a.exr:
            r.image_settings.file_format='OPEN_EXR'
            r.image_settings.color_mode='RGB'
            r.image_settings.color_depth='16'
            r.image_settings.exr_codec='ZIP'
            save(exr)
        r.image_settings.file_format='PNG'
        r.image_settings.color_mode='RGB'
        r.image_settings.color_depth='8'
        r.image_settings.compression=12
        save(png)
        info=dict(sha256=digest,frame=i,shot=shot['label'],camera=cam.name,lens_mm=cam.data.lens,
                  matrix=[list(row) for row in cam.matrix_world],exposure=s.view_settings.exposure,
                  seconds=round(time.perf_counter()-t,3),device=devices,bytes=png.stat().st_size,
                  exr_bytes=exr.stat().st_size if a.exr else 0)
        temp=stamp.with_suffix('.tmp')
        temp.write_text(json.dumps(info,indent=2)+'\n')
        temp.replace(stamp)
        if i<=a.first+2 or i%10==0 or i==last:
            print('FRAME',i,shot['label'],info['seconds'],'s',time.strftime('%H:%M:%S'),flush=True)

if __name__=='__main__':main()
