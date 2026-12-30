"""Render existing and added views in the saved house lighting."""
import hashlib, json, sys, time
from pathlib import Path
import bpy

sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
import plates16


def render():
    src=Path(bpy.data.filepath)
    assert bpy.app.background and src==base/'build/Malibu_22.blend'
    device,width,samples,folder,*keys=sys.argv[sys.argv.index('--')+1:]
    s=bpy.context.scene
    s.frame_set(1)
    labels=plates16.setup(s,device)
    s.cycles.samples=int(samples)
    s.cycles.max_bounces=8
    s.render.resolution_x=int(width)
    s.render.resolution_y=round(int(width)*1608/3840)
    out=Path(folder).resolve()
    out.mkdir(parents=True,exist_ok=True)
    info=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),blender=bpy.app.version_string,
              device=labels,samples=s.cycles.samples,exposure=s.view_settings.exposure,
              gate=[s.render.resolution_x,s.render.resolution_y],plates={})
    for key in keys:
        s.camera=c=s.objects[key]
        path=out/(key+'.png')
        s.render.filepath=str(path)
        start=time.perf_counter()
        bpy.ops.render.render(write_still=True)
        info['plates'][key]=dict(lens=c.data.lens,seconds=round(time.perf_counter()-start,3),
                                 sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (out/'render.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':render()
