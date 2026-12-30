"""Fit residual horizontal/vertical lens shift from the local reference only.
Python 3 + numpy, scipy, opencv-python-headless, FFmpeg. No image is projected onto the building.
"""
from pathlib import Path
import numpy as np,cv2,json,sys
from scipy.signal import savgol_filter
root=Path(__file__).resolve().parents[1]
fit=json.loads((root/'reports/camera_fit.json').read_text())
def projection(c,p):
    x,y,z,a,d,f=c
    a,d=np.radians([a,d])
    right=np.array([np.cos(a),np.sin(a),0])
    along=np.array([-np.sin(a),np.cos(a),0])
    ray=along*np.cos(d)-np.array([0,0,np.sin(d)])
    up=along*np.sin(d)+[0,0,np.cos(d)]
    dif=p-np.array([x,y,z])
    return np.array([480,201])+np.stack([dif@right,-dif@up],1)*(960*f/36)/(dif@ray)[:,None]
def track(src):
    v=cv2.VideoCapture(str(src))
    img=[]
    while True:
        ok,frame=v.read()
        if not ok:break
        img.append(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY))
    v.release()
    assert len(img)==160 and img[0].shape==(402,960)
    # Exclude moving vegetation. Track in both directions and subtract endpoint drift.
    keys=[k for k in fit['points'] if k!='palm']
    points=np.array([fit['points'][k]['world'] for k in keys])
    kn=np.array([0,2669/6631*159,159.])
    poses=np.array([fit['cameras'][k] for k in ('EXT_NEAR','EXT_PULLBACK','F003')])
    pred=[]
    for t in range(160):
        weights=[]
        for i,x in enumerate(kn):
            a,b=np.delete(kn,i)
            weights.append((t-a)*(t-b)/((x-a)*(x-b)))
        pred.append(projection(np.array(weights)@poses,points))
    pred=np.array(pred)
    def walk(start,end,idx):
        data=[]
        u=np.float32([fit['validation'][k]['image'] if idx==1 else fit['points'][k]['image'][idx//2] for k in keys])*(2/3)
        data.append(u.copy())
        step=1 if end>start else -1
        for i in range(start,end,step):
            q,ok,err=cv2.calcOpticalFlowPyrLK(img[i],img[i+step],u,None,winSize=(25,25),maxLevel=2)
            if not np.all(ok):raise ValueError('Lost target '+str(i))
            data.append(q.copy())
            u=q
        return np.array(data)
    result=np.zeros((160,2))
    stats=[]
    for idx,(start,end) in enumerate([(0,64),(64,159)]):
        fwd=walk(start,end,idx)
        rev=walk(end,start,idx+1)[::-1]
        w=np.linspace(0,1,end-start+1)[:,None,None]
        err=fwd*(1-w)+rev*w-pred[start:end+1]
        delta=err-err[0]*(1-w)-err[-1]*w
        med=np.median(delta,axis=1)
        smooth=savgol_filter(med,13,2,axis=0)
        smooth-=smooth[0]*(1-w[:,:,0])+smooth[-1]*w[:,:,0]
        result[start:end+1]=smooth
        stats.append({'start':start+1,'end':end+1,'median_forward_backward_difference':float(np.median(np.linalg.norm(fwd-rev,axis=2)))})
    shifts=result*np.array([-1,1])/960.
    out={'method':'Bi-directional Lucas-Kanade. 18 static points in SDR reference, interpolated anchor residual removed, filtered median residual in camera sensor-width units. No camera correction at frames 1,65,160.',
         'segments':stats,'shift_xy':shifts.round(8).tolist()}
    (root/'reports/lens_shift.json').write_text(json.dumps(out,indent=2)+'\n')
    print('offsets at check frames in 960px',result[[32,96,128]],stats)
if __name__=='__main__':track(sys.argv[1])
