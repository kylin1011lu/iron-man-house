"""Render matched, full-gate studies in disposable Blender sessions."""
import sys,json,hashlib,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'scripts'))

# key, reference stem, delta EV from the saved scene. No crops or image warps.
DAY=[
 ('EXT_NEAR','EXT_NEAR',0),('EXT_BUTTRESS','EXT_BUTTRESS',0),
 ('GARDEN_17','EXT_POOL',0),('EXT_PULLBACK','EXT_PULLBACK',0),
 ('F003','F003',0),('F032','F032',0),('COAST_16','EXT_COAST',0),
 ('F004','F004',.54),('ALCOVE_17','LIVING_ALCOVE',.25),
 ('LIVING_REVERSE_DAY','LIVING_REVERSE',.25),
 ('BEDROOM','BEDROOM',0),('SUITE_16','BEDROOM_CLEAR',-.34),
 ('SUITE_17','BEDROOM_CLEAR',-.411),('BALCONY_17','EXT_BALCONY',0),
 ('FENESTRA_17','BEDROOM_GLASS',0),
 ('GARAGE','GARAGE',0),('BENCH_17','GARAGE',0),('WORKSHOP_16','GARAGE_CARS',0),
 ('CARS_17','GARAGE_CARS',0),('RAMP_17','GARAGE_RAMP',0),('DOOR_MATCH','GARAGE_DOOR',0)]
NIGHT=[
 ('SITE_13','EXT_SITE',0),('ROOF_17','EXT_ROOF',0),('APPROACH_17','EXT_APPROACH',-.05),
 ('CASCADE_17','STAIRS',-.15),('ATRIUM_TURN','STAIRS',-.15),('AXIAL_17','ATRIUM_AXIAL',-.43),
 ('REVERSE_17','LIVING_REVERSE',-.15),('LIVING_REVERSE','LIVING_REVERSE',-.15),
 ('LOUNGE_16','LIVING_PIANO',.12),('PIANO_17','LIVING_PIANO',.02),('SETTEE_17','LIVING_NIGHT',.05)]
LUMA={'EXT_SITE','EXT_ROOF','EXT_APPROACH'}
def camera(key):
    return 'LIVING_REVERSE' if key=='LIVING_REVERSE_DAY' else key

def reference(stem):
    return f"references/{'luma' if stem in LUMA else 'frames'}/{stem}.jpg"

def render():
    import bpy,after17,door05
    import plates16
    src=Path(bpy.data.filepath)
    assert src.stem in ('Malibu_16','Malibu_17') and bpy.app.background
    rev=src.stem[-2:]
    s=bpy.context.scene
    s.frame_set(1)
    device,w,k,*keys=sys.argv[sys.argv.index('--')+1:]
    assert set(keys)<=set(z[0] for z in DAY+NIGHT)
    folder=root/'previews/revision17'/('4k' if int(w)==3840 else rev)
    assert int(w)!=3840 or rev=='17'
    folder.mkdir(exist_ok=True,parents=True)
    if rev=='16':
        names=sorted({camera(row[0]) for row in DAY+NIGHT if camera(row[0]) not in s.objects})
        with bpy.data.libraries.load(str(root/'build/Malibu_17.blend'),link=False) as (_,data):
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
    if keys and manifest.exists():
        other=json.loads(manifest.read_text())
        if all(v==other.get(f) for f,v in meta.items() if f!='plates'):
            meta['plates']=other['plates']
    for dusk,group in enumerate([DAY,NIGHT]):
        todo=[v for v in group if not keys or v[0] in keys]
        if not todo:continue
        if dusk:
            plates16.night(s)
            if rev=='17':after17.night()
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
