"""Verify registered plates, export the original crops, and compare pixels between matched renders."""
import hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'previews/exterior11'
dest=out/'film'
dest.mkdir(exist_ok=True)
def read(path):
    return json.loads(path.read_text())
def magick(*args):
    return subprocess.check_output(['magick',*map(str,args)])
def rgb(path):
    data=magick(path,'-alpha','off','-depth','8','rgb:-')
    return np.frombuffer(data,dtype=np.uint8).reshape(804,1920,3).astype(np.int16)

def source(key):
    return root/'references'/('luma/EXT_SITE.jpg' if key=='SITE_MATCH' else 'frames/'+key+'.jpg')
def crops():
    for name,info in {**read(out/'10/detail/render.json')['plates'],**read(out/'10/joins/render.json')['plates']}.items():
        x,y,w,h=info['crop']
        magick(source(info['camera']),'-crop',f'{w}x{h}+{x}+{y}','+repage',dest/(name+'.png'))

def compare(a,b,key,job):
    p,q=[out/rev/job/(key+'.png') for rev in (a,b)]
    lhs,rhs=rgb(p),rgb(q)
    err=np.max(np.abs(rhs-lhs),axis=2)
    y,x=np.unravel_index(err.argmax(),err.shape)
    counts=err>16
    # Find the 64x67 tile containing the most >16-level changes.
    tiles=counts.reshape(12,67,30,64).sum(axis=(1,3))
    j,i=np.unravel_index(tiles.argmax(),tiles.shape)
    return dict(mean_max_channel=round(float(err.mean()),4),pixels_gt16=int(counts.sum()),
                peak=int(err[y,x]),peak_xy=[int(x),int(y)],
                busiest_tile_xywh=[int(i*64),int(j*67),64,67],tile_count=int(tiles[j,i]))

def validate(versions):
    report={'files':{},'pairs':{},'resolution':[1920,804],
        'method':'Compare 8-bit sRGB renders. Count a pixel if the maximum channel change exceeds 16. '
                 'Includes lighting, transparency, Monte Carlo sampling and denoising. Not geometry error or film similarity.'}
    for v in versions:
        report['files'][v]=hashlib.sha256((root/'build'/('Malibu_'+v+'.blend')).read_bytes()).hexdigest()
    for job in ('sun','clay'):
        versions_here=[v for v in versions if not (job=='clay' and v=='12')]
        for a,b in zip(versions_here,versions_here[1:]):
            lhs,rhs=[read(out/rev/job/'render.json') for rev in (a,b)]
            for value in ['sun','view','engine','version','film_gate','samples','seed','max_bounces','device']:
                assert lhs[value]==rhs[value],(value,a,b)
            assert lhs['sha256']==report['files'][a] and rhs['sha256']==report['files'][b]
            assert len(lhs['plates'])==len(rhs['plates'])==5
            results={}
            for key,p in lhs['plates'].items():
                q=rhs['plates'][key]
                assert all(p[name]==q[name] for name in ('camera','matrix','lens','sensor','shift','crop'))
                assert p.get('exposure',lhs['view'][2])==q.get('exposure',rhs['view'][2])
                results[key]=compare(a,b,key,job)
                print(job,a,b,key,results[key])
            report['pairs'][f'{a}_{b}_{job}']=results
    if len(versions)==4:
        for f in sorted(out.glob('*/*/render.json')):
            info=read(f)
            assert info['sha256']==report['files'][f.parent.parent.name],f
            for k,plate in info['plates'].items():
                w,h=plate['crop'][2:]
                assert magick('identify','-format','%wx%h',f.with_name(k+'.png')).decode()==f'{w}x{h}',(k,w,h)
        before,after=[read(out/v/'sample/render.json')['plates'] for v in ('11','12')]
        assert len(before)==len(after)==3
        assert all({n:x for n,x in row.items() if n!='seconds'}==
                   {n:x for n,x in after[k].items() if n!='seconds'} for k,row in before.items())
        report['bay_camera_and_exposure_match']=True
        (root/'reports/plates_12.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    crops()
    validate(sys.argv[1:] or ['09','10','11','12'])
