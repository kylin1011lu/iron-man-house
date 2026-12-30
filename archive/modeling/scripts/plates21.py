"""Render only the garage stations. Match 20 framing and exposure exactly."""
import sys,json,hashlib,time
from pathlib import Path
import bpy
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import plates16

def render():
    src=Path(bpy.data.filepath)
    assert src==root/'build/Malibu_21.blend' and bpy.app.background
    device,w,k,*keys=sys.argv[sys.argv.index('--')+1:]
    s=bpy.context.scene
    s.frame_set(1)
    labels=plates16.setup(s,device)
    s.cycles.samples=int(k)
    s.render.resolution_x=int(w)
    s.render.resolution_y=round(int(w)*1608/3840)
    folder=root/'previews/revision21'/('4k' if int(w)==3840 else '21')
    folder.mkdir(parents=True,exist_ok=True)
    old=json.loads((root/'previews/revision20/20/render.json').read_text())
    assert old['sha256']==s['Source 20']
    meta=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),version=bpy.app.version_string,
              device=labels,samples=int(k),seed=s.cycles.seed,gate=[s.render.resolution_x,s.render.resolution_y],
              frame=s.frame_current,transform=s.view_settings.view_transform,plates={})
    assert keys
    for key in keys:
        s.camera=c=s.objects[key]
        d=c.data
        baseline=old['plates'].get(key)
        if key=='FLEET_21':
            baseline=dict(camera=key,reference='references/frames/GARAGE_CARS.jpg',night=False,
                          door_closed=False,pose=[list(row) for row in c.matrix_world],lens=d.lens,
                          gate=[d.sensor_fit,d.sensor_width,d.sensor_height],shift=[d.shift_x,d.shift_y],
                          clipping=[d.clip_start,d.clip_end],exposure=s.view_settings.exposure)
        assert not baseline['night'] and not baseline['door_closed']
        assert d.lens==baseline['lens'] and [list(row) for row in c.matrix_world]==baseline['pose']
        assert [d.shift_x,d.shift_y]==baseline['shift'] and [d.sensor_fit,d.sensor_width,d.sensor_height]==baseline['gate']
        assert s.view_settings.exposure==baseline['exposure']
        output=folder/(key+'.png')
        s.render.filepath=str(output)
        start=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        meta['plates'][key]=dict(baseline,sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                                  seconds=round(time.perf_counter()-start,3))
    (folder/'render.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':render()
