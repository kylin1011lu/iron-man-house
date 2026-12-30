"""Three shot bundle fit. Run with Python 3, numpy and scipy; Blender reads the saved JSON.
Observed by hand in 1440x603 previews. Priors in metres constrain the gauge.
Camera origins are fitted independently because the VFX shots have different framing.
"""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]
# name, first estimate, allowed 1-sigma adjustment, near/front/side image positions, digitizing uncertainty
POINTS=[
('lip',(0,0,0),(.001,.001,.001),((915,306),(782,237),(838,148)),3),
('finL',(-8,1.5,-.6),(.6,.8,.15),((786,315),(737,241),(777,154)),4),
('finR',(8,1.5,-.6),(.6,.8,.15),((1053,315),(837,241),(901,154)),4),
('toeL',(-7.4,2.6,-7.3),(.7,1.3,1.5),((805,409),(743,281),(795,215)),4),
('toeM',(-1.5,1.2,-10.8),(.45,1,.8),((889,467),(774,299),(834,225)),3),
('toeR',(7.4,2.6,-8.0),(.7,1.3,1.5),((1027,426),(827,284),(878,205)),5),
('pool',(-49,3,-.6),(5,5,.6),((184,297),(499,244),(558,161)),3),
('pool_end',(-36,1,-.6),(4,5,.6),((446,311),(600,246),(662,158)),5),
('stair',(-43,11,3.6),(4,4,.6),((298,238),(536,220),(646,130)),5),
('west',(-39,14,8.9),(4,4,.35),((384,171),(573,193),(681,96)),4),
('bed',(-25,13,4.5),(4,4,.4),((573,204),(644,208),(756,113)),6),
('bridge',(-24,11,0),(4,3,.4),((555,281),(645,235),(737,148)),5),
('beak',(-13.5,3,3.65),(2,3,.45),((705,258),(695,218),(731,130)),4),
('crown',(7,15,10.5),(3,5,.7),((1007,135),(827,179),(959,67)),3),
('rightRoof',(21,8,4.6),(4,4,.7),((1232,231),(909,210),(1000,111)),5),
('terrace',(28,7,0),(3,5,.2),((1337,281),(958,236),(1073,139)),4),
('wing',(38,23,8.6),(6,6,.6),((1397,163),(993,193),(1181,81)),4),
('wing_base',(36,23,4.5),(6,6,.5),((1364,222),(982,213),(1160,109)),5),
('palm',(-17,-2,-4.8),(3,3,1.2),((646,385),(682,276),(725,196)),4),
]
# camera XYZ, heading away from +Y toward -X, downward pitch, horizontal lens mm
cams=np.array([[-13,-104,10,0,5.5,41],[-29,-282,9,-3,5.8,42],[119,-179,10,34,10,42]],float)
weights=np.array([[7,42,6,5,5,17],[22,75,5,8,4,16],[52,64,5,9,5,16]])
pts=np.array([p[1] for p in POINTS],float)
sigma=np.array([p[2] for p in POINTS])
obs=np.array([p[3] for p in POINTS],float)
noise=np.array([p[4] for p in POINTS])
def project(c,p):
 x,y,z,a,d,f=c
 a,d=np.radians([a,d])
 right=np.array([np.cos(a),np.sin(a),0])
 along=np.array([-np.sin(a),np.cos(a),0])
 ray=along*np.cos(d)-np.array([0,0,np.sin(d)])
 up=along*np.sin(d)+np.array([0,0,np.cos(d)])
 v=p-[x,y,z]
 return np.stack([720+40*f*(v@right)/(v@ray),301.5-40*f*(v@up)/(v@ray)],axis=-1)
def unpack(X):
 c=X[:18].reshape((3,6))
 p=X[18:].reshape((-1,3))
 return c,p,np.stack([project(b,p) for b in c],axis=1)
def residual(X):
 c,p,pix=unpack(X)
 return np.concatenate([((c-cams)/weights).ravel(),((p-pts)/sigma).ravel(),((pix-obs)/noise[:,None,None]).ravel(),np.array([(p[1,1]-p[2,1])/.4,(p[16,1]-p[17,1])/1.3,(p[16,2]-p[17,2]-4.2)/.4,(p[9,2]-p[10,2]-4.2)/.3,(p[7,2]-p[6,2])/.15,(p[7,0]-p[6,0]-15)/2])])
if __name__=='__main__':
 X=np.concatenate([cams.ravel(),pts.ravel()])
 fit=least_squares(residual,X,x_scale='jac',max_nfev=100,ftol=1.e-8)
 c,p,px=unpack(fit.x)
 err=np.linalg.norm(px-obs,axis=2)
 print('camera\n',c.round(3))
 for i,(key,*_) in enumerate(POINTS):print(key,p[i].round(2),px[i].round(0).T.reshape(-1),err[i].round(1))
 print('median & max UHD px:',np.median(err,axis=0)*8/3,err.max(axis=0)*8/3)
 out={'notes':'Manual visual correspondences in 1440x603. Fitted landmarks, not mesh residuals or survey data. +Z up, camera facing +Y turned toward -X.','image_wh':[1440,603],'cameras':dict(zip(['EXT_NEAR','F003','F032'],c.round(7).tolist())),'points':{k[0]:dict(world=pt.round(4).tolist(),image=o.astype(int).tolist(),residual_3840px=(e*8/3).round(2).tolist()) for k,pt,o,e in zip(POINTS,p,obs,err)}}
 # Freeze structure. Use six anchors only for pose of an additional pullback frame.
 check=np.array([(809,272),(729,280),(889,280),(739,336),(789,361),(868,343),(383,279),(537,285),(447,243),(504,199),(623,225),(602,267),(684,245),(869,181),(997,234),(1060,269),(1110,200),(1092,224),(646,326)],float)
 train=[0,4,6,9,13,16]
 initial=np.array([-9,-176,9,1,5,40.])
 def pose_error(q):
  return np.r_[((project(q,p)[train]-check[train])/4).ravel(), (q-initial)/[5,22,4,3,3,5]]
 q=least_squares(pose_error,initial).x
 errors=np.linalg.norm(project(q,p)-check,axis=1)*8/3
 print('validation',q.round(2),np.round(errors,2),np.median(np.delete(errors,train)))
 out['cameras']['EXT_PULLBACK']=q.round(7).tolist()
 out['validation']={k[0]:dict(role='pose' if i in train else 'withheld',image=check[i].astype(int).tolist(),residual_3840px=round(float(errors[i]),2)) for i,k in enumerate(POINTS)}
 (ROOT/'reports'/'camera_fit.json').write_text(json.dumps(out,indent=2)+'\n')
