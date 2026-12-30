"""Independent Cycles jobs. Run Blender in background on a local copy of the saved project.

Example:
  blender -b build/Malibu_02.blend --python-exit-code 1 -P scripts/render_frames.py -- --device OPTIX --camera SEA_PULLBACK --first 1 --last 2 --samples 16 --out trial
No network, preference save or .blend save. Each process uses its own output directory.
"""
from pathlib import Path
import bpy,sys,argparse,hashlib,time,json,os

def main():
    s=bpy.context.scene
    if not bpy.app.background or not bpy.data.filepath:raise ValueError('Open a saved .blend in background mode')
    parser=argparse.ArgumentParser()
    parser.add_argument('--device',choices=('CPU','OPTIX','CUDA','METAL'),required=True)
    parser.add_argument('--camera',required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int)
    parser.add_argument('--samples',type=int,default=16)
    parser.add_argument('--width',type=int,choices=(960,1280,1920,3840),default=3840)
    parser.add_argument('--format',choices=('PNG','EXR'),default='EXR')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    cam=s.objects.get(args.camera)
    if cam is None or cam.type!='CAMERA':parser.error('Camera not found')
    a=args.first;b=args.last if args.last is not None else a
    if not 1<=a<=b<=int(cam.get('end_frame',1)):parser.error('Frame range outside this shot')
    if args.samples<1:parser.error('Set a positive sample count')
    src=Path(bpy.data.filepath)
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    s.camera=cam
    s.render.engine='CYCLES'
    device=args.device
    labels=['CPU']
    if device!='CPU':
        pref=bpy.context.preferences.addons['cycles'].preferences
        devices=pref.get_devices_for_type(device)
        labels=[d.name for d in devices if d.type==device]
        if not labels:raise RuntimeError('No Cycles '+device+' GPU detected. No render was started.')
        pref.compute_device_type=device
        for d in devices:d.use=(d.type==device)
        s.cycles.device='GPU'
    else:
        s.cycles.device='CPU'
    s.render.resolution_x=args.width
    s.render.resolution_y=round(args.width*1608/3840)
    s.render.resolution_percentage=100
    s.cycles.samples=args.samples
    s.cycles.use_denoising=True
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='OPEN_EXR' if args.format=='EXR' else 'PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16'
    if args.format=='EXR':s.render.image_settings.exr_codec='ZIP'
    ext='.'+args.format.lower()
    dest=args.out.resolve()/f'{src.stem}_{digest[:10]}'/cam.name/f'{args.width}_{args.samples}spp_{args.format}'
    dest.mkdir(parents=True,exist_ok=True)
    # One folder per worker. Each completed frame is promoted from a temporary file.
    settings=dict(scene=src.name,sha256=digest,blender=bpy.app.version_string,engine=device,
        devices=labels,camera=cam.name,samples=args.samples,format=args.format,
        width=s.render.resolution_x,height=s.render.resolution_y,rate=[24000,1001])
    print(settings,flush=True)
    for frame in range(a,b+1):
        path=dest/(f'{frame:04d}'+ext);metadata=path.with_suffix('.json')
        if path.is_file() and metadata.is_file():
            prev=json.loads(metadata.read_text(encoding='utf8'))
            if prev.get('sha256')==digest and prev.get('bytes')==path.stat().st_size and prev.get('frame')==frame:
                print('Already rendered',path,flush=True)
                continue
        if path.exists() or metadata.exists():raise FileExistsError('Unmatched frame or report: '+str(path))
        tmp=path.with_name(f'.part-{os.getpid()}-'+path.name)
        s.frame_set(frame)
        s.render.filepath=str(tmp)
        t=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        elapsed=time.perf_counter()-t
        if not tmp.is_file() or tmp.stat().st_size<32:raise RuntimeError('Missing output')
        tmp.rename(path)
        info=dict(settings,frame=frame,seconds=round(elapsed,3),bytes=path.stat().st_size)
        metadata.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        print('Saved',path,'seconds',info['seconds'],flush=True)

if __name__=='__main__':
    main()
