"""Render matched, full-gate studies in disposable Blender sessions."""
import sys,json,hashlib,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))

from plates19 import DAY as ORIGINAL_DAY, NIGHT as ORIGINAL_NIGHT, camera as original, reference, LUMA
DAY=ORIGINAL_DAY+[('LOUNGE_DAY','LIVING_REVERSE',.25)]
NIGHT=ORIGINAL_NIGHT+[('LOUNGE_20','LIVING_REVERSE',-.15)]
def camera(key):
    return 'LOUNGE_20' if key=='LOUNGE_DAY' else original(key)

def baseline(meta):
    # Use the 38 matched, verified 19 plates in place. Render the supplemental pair only.
    base=root/'previews/revision19/19'
    old=json.loads((base/'render.json').read_text())
    assert all(meta[k]==v for k,v in old.items() if k!='plates')
    for key,info in old['plates'].items():
        path=base/(key+'.png')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']
        meta['plates'][key]=info

def render():
    import bpy,after17,door05,court18,shore18,music19,range19,soffit20,water20,rock20
    import plates16
    src=Path(bpy.data.filepath)
    assert src.stem in ('Malibu_19','Malibu_20') and bpy.app.background
    rev=src.stem[-2:]
    s=bpy.context.scene
    s.frame_set(1)
    device,w,k,*keys=sys.argv[sys.argv.index('--')+1:]
    assert set(keys)<=set(z[0] for z in DAY+NIGHT)
    folder=root/'previews/revision20'/('4k' if int(w)==3840 else rev)
    assert int(w)!=3840 or rev=='20'
    folder.mkdir(exist_ok=True,parents=True)
    if rev=='19':
        names=sorted({camera(row[0]) for row in DAY+NIGHT if camera(row[0]) not in s.objects})
        with bpy.data.libraries.load(str(root/'build/Malibu_20.blend'),link=False) as (_,data):
            data.objects=names
        for o in data.objects:
            assert o and o.type=='CAMERA' and not o.parent
            s.collection.objects.link(o)
        bpy.context.view_layer.update()
    labels=plates16.setup(s,device)
    r=s.render
    r.resolution_x=int(w);r.resolution_y=round(int(w)*1608/3840)
    s.cycles.samples=int(k)
    base=s.view_settings.exposure
    meta=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),version=bpy.app.version_string,
              device=labels,samples=int(k),seed=s.cycles.seed,gate=[r.resolution_x,r.resolution_y],
              frame=s.frame_current,transform=s.view_settings.view_transform,plates={})
    manifest=folder/'render.json'
    if rev=='19':
        baseline(meta)
        keys=[v[0] for v in DAY+NIGHT if v[0] not in meta['plates']]
    if rev=='20' and keys and manifest.exists():
        other=json.loads(manifest.read_text())
        if all(v==other.get(f) for f,v in meta.items() if f!='plates'):
            meta['plates']=other['plates']
    for dusk,group in enumerate([DAY,NIGHT]):
        todo=[v for v in group if not keys or v[0] in keys]
        if not todo:continue
        if dusk:
            plates16.night(s)
            after17.night()
            court18.night()
            shore18.night()
            music19.night()
            range19.night()
            if rev=='20':
                soffit20.night()
                water20.night()
                rock20.night()
        for key,stem,delta in todo:
            path=folder/(key+'.png')
            assert (root/reference(stem)).is_file()
            s.camera=cam=s.objects[camera(key)]
            if key=='DOOR_MATCH':door05.closed(True)
            s.view_settings.exposure=base+delta
            r.filepath=str(path)
            t=time.perf_counter()
            bpy.ops.render.render(write_still=True)
            d=cam.data
            meta['plates'][key]=dict(camera=cam.name,reference=reference(stem),night=bool(dusk),
                door_closed=key=='DOOR_MATCH',pose=[list(row) for row in cam.matrix_world],lens=d.lens,
                gate=[d.sensor_fit,d.sensor_width,d.sensor_height],shift=[d.shift_x,d.shift_y],
                clipping=[d.clip_start,d.clip_end],exposure=s.view_settings.exposure,
                seconds=round(time.perf_counter()-t,3),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            if key=='DOOR_MATCH':door05.closed(False)
            manifest.write_text(json.dumps(meta,indent=2)+'\n')

if __name__=='__main__':render()
