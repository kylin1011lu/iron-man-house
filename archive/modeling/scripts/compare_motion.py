"""Make a frame-accurate dual view of the camera test against the user's local film."""
import argparse,json,subprocess,re,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
meta=json.loads((root/'references/index.json').read_text(encoding='utf8'))
shots={item['id']:item for item in meta['frames']}
frames=['EXT_NEAR','EXT_PULLBACK','F003']
times=[shots[k]['pts_ms'] for k in frames]
def prepare(src,hw,dir):
    dir.mkdir(parents=True,exist_ok=True)
    display=meta['conversion']['display_jpeg'].replace('3840:-2','960:402')
    converted=display+',scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p'
    p=subprocess.run(['ffmpeg','-y','-hide_banner','-copyts','-ss','%.3f'%((times[0]-2)*.001),
                      '-hwaccel',hw,'-i',str(src),'-map','0:v:0','-an','-sn','-frames:v','160',
                      '-vf','trim=end_pts='+str(times[-1]+1)+',showinfo,'+converted+',setpts=PTS-STARTPTS',
                      '-r','24000/1001','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                      '-c:v','libx264','-threads','3','-crf','12','-preset','fast',str(dir/'reference.mp4')],
                     capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr[-1200:])
    pts=[int(n) for n in re.findall(r'n:\s*\d+ pts:\s*(\d+)',p.stderr)]
    if len(pts)!=160 or [pts[i] for i in (0,64,159)]!=times:raise ValueError((len(pts),pts[:2],pts[-2:]))
    assert all(41<=b-a<=42 for a,b in zip(pts,pts[1:]))
    print('Matched 160 PTS including',times)
    return pts

def stack(dir):
    clip=root/'previews/coast/SEA_PULLBACK.mp4'
    assert clip.exists()
    out=clip.with_name('SEA_COMPARE.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(dir/'reference.mp4'),'-i',str(clip),
                    '-an','-filter_complex','[0:v][1:v]vstack=inputs=2:shortest=1',
                    '-c:v','libx264','-threads','4','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
    print(out)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('--hwaccel',default='none')
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        prepare(a.source,a.hwaccel,Path(temp))
        stack(Path(temp))
