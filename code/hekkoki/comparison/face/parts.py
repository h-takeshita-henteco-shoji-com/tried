import sys,numpy as np
from pathlib import Path
from PIL import Image
from scipy.spatial import cKDTree
import fit_head as f, fit_photo as P
from fit_head import MARK
from head import *
from scipy.spatial.transform import Rotation as Ro
F,A=Path(sys.argv[1]),Path(sys.argv[2]); p=MEAN[MARK]
pu=MEAN[g.vertex_group_mask('pupils')]; e=np.array([abs(pu[:,0]).mean(),pu[:,1].mean(),pu[:,2].mean()]); print('瞳',e.round(3))
ball=cKDTree(MEAN[g.vertex_group_mask('eye_exteriors')]); lid=(ball.query(p)[0]<.0022)&f.ON_SKIN
lip=(g.vertex_group_mask('upper_lip')|g.vertex_group_mask('lower_lip'))[MARK]
dx,dz=abs(p[:,0])-e[0],p[:,2]-e[2]; front=p[:,1]<-.05
R={'まぶたの縁':lid,'涙袋(目の下4〜14mm)':front&(abs(dx)<.016)&(dz<-.004-.003)&(dz>-.017)&~lid,'眉のあたり':front&(abs(dx)<.022)&(dz>.012)&(dz<.028),'おでこ':front&(abs(p[:,0])<.06)&(dz>=.028),'鼻':front&(abs(p[:,0])<.02)&(dz<-.005)&(p[:,2]>.262),'唇':lip,'頬・あご':front&(dz<-.02)&~lip&(abs(p[:,0])>.022)}
O=P.observe(F/'yome',['front','side']); H=P.fit(P.observe(F/'yome',['front','side']),2070)
def gap(V,view,pose):
    r=Ro.from_rotvec(pose[:3]).as_matrix(); x=(V-V[MARK].mean(0))@r.T+[0,1,0]; s=x[MARK,0]/x[MARK,1]-1j*x[MARK,2]/x[MARK,1]; o=O[view]; t=o['uv'][:,0]+1j*o['uv'][:,1]; u=o['ok']&~lip; sc,tc=s[u].mean(),t[u].mean(); k=np.vdot(s[u]-sc,t[u]-tc)/np.vdot(s[u]-sc,s[u]-sc); return np.abs((s-sc)*k+tc-t)/2.07
print('嫁 正面: 部位, 特徴点の数, 使った数, 標準mm, 反復修正mm'); a,b=gap(MEAN,'front',H['pose']['front']),gap(shape(H['z']),'front',H['pose']['front'])
for n,m in R.items():
    u=m&O['front']['ok']; print(n,int((m&f.ON_SKIN).sum()),int(u.sum()),*( [a[u].mean().round(2),b[u].mean().round(2)] if u.any() else ['-','-']))
# 段階1 立体
pts=np.load(F/'scores.points.npy').astype(float); c=np.array([0,-.1243,1.381]); ez=c[2]+.02
q=dict(目のまわり=(abs(abs(pts[:,0])-.029)<.024)&(abs(pts[:,2]-ez)<.016),涙袋=(abs(abs(pts[:,0])-.029)<.016)&(pts[:,2]<ez-.007)&(pts[:,2]>ez-.017),おでこ=(pts[:,2]>ez+.024),唇=(abs(pts[:,0])<.026)&(pts[:,2]<ez-.058)&(pts[:,2]>ez-.079)&(pts[:,1]<c[1]+.02),鼻=(abs(pts[:,0])<.018)&(pts[:,2]<ez-.01)&(pts[:,2]>ez-.055)&(pts[:,1]<c[1]+.02))
d0=f.distance(pts,MEAN); d1=f.distance(pts,shape(np.load(A/'fit/fix-front_side-from-standard/shape.npy')))
print('段階1 立体の誤差: 部位, 点の割合%, 標準, 反復修正'); 
for n,m in q.items(): print(n,round(100*m.mean(),1),d0[m].mean().round(2),d1[m].mean().round(2))
# 目と唇の寸法
from gnm.prediction.models import catalog
from gnm.prediction.predictors import landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_numpy
m=landmarks.LandmarkModel.from_remote(version=gnm_numpy.GNMMajorVersion.V4,variant=gnm_numpy.GNMVariant.HEAD,preset=catalog.LandmarkModelPreset.VIT_LARGE); det=iterative_detector.IterativeDetector(model=m)
L=lid&(p[:,0]>0); Q=lid&(p[:,0]<0)
print('寸法(目の間隔を100とした比): 目の幅, 目の開き, 口の幅, 唇の厚み, 上唇, 下唇')
for n,x in (('見本',F/'yome/hair/front.png'),('標準',F/'ang/GNM標準/front_2_-3.png'),('反復修正',F/'ang/GNM正面と横/front_2_-6.png'),('LLM',F/'ang/MPFB5回目/front_2_3.png')):
    im=np.asarray(Image.open(x).convert('RGB')); xy=np.asarray(m.predict_from_image(im,roi=m.roi_from_box(det.predict_from_image(im)[0])).image_coordinates[0],float)
    s=np.linalg.norm(xy[L].mean(0)-xy[Q].mean(0))/100; w=np.mean([np.ptp(xy[k,0]) for k in (L,Q)]); h=np.mean([np.ptp(xy[k][abs(xy[k,0]-xy[k,0].mean())<w*.25,1]) for k in (L,Q)])
    mid=lip&(abs(p[:,0])<.006); U=g.vertex_group_mask('upper_lip')[MARK]&(abs(p[:,0])<.006); D=g.vertex_group_mask('lower_lip')[MARK]&(abs(p[:,0])<.006)
    print(n,*[round(float(v/s),1) for v in (w,h,np.ptp(xy[lip,0]),np.ptp(xy[mid,1]),np.ptp(xy[U,1]),np.ptp(xy[D,1]))])
