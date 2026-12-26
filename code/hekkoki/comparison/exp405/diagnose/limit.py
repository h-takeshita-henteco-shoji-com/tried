"""近づける上限を調べる診断。見本の全方向と立体を使うので、手法の成績には数えない。

python limit.py 髪なしの見本.npz 5方向の輪郭.npz 出力先 outline|surface
"""
import sys, numpy as np, body, fit
from body import *
O=sys.argv[3]+"/"
def norm(p):
    v=np.load(p)["v"].astype(float); v=v-[(v[:,0].min()+v[:,0].max())/2,0,v[:,2].min()]; return v/v[:,2].max()
base=body.vertices
F=['thumb','index','middle','ring','pinky']
def big(p):
    r=np.zeros((g.num_joints,3),np.float32); a=np.zeros(g.identity_dim,np.float32); get=lambda k:p.get(k,0.)
    for name,s in [('right',-1),('left',1)]:
        J=lambda n:JOINTS.index(name+'_'+n)
        r[J('arm')]=[-get('arm_fwd'),s*get('arm_tw'),-s*get('arm_out')]
        r[J('elbow')]=[-get('elbow_fwd'),s*get('elbow_tw'),-s*get('elbow_out')]
        r[J('hand')]=[get('w0'),s*get('w1'),s*get('w2')]
        r[J('leg')]=[-get('leg_fwd'),s*get('leg_tw'),-s*get('leg_out')]
        r[J('knee')]=[get('knee_back'),0,0]; r[J('foot')]=[-get('foot_up'),s*get('foot_tw'),0]
        for f in F:
            r[J(f'hand_{f}_1')]=[get(f+'0'),s*get(f+'1'),s*get(f+'2')]
            r[J(f'hand_{f}_2')]=[get(f+'3'),s*get(f+'4'),s*get(f+'5')]
    for n in ['spine_1','spine_2','spine_3','neck','head']: r[JOINTS.index(n)]=[get(n+'_x') + get({'spine_1':'spine_fwd','neck':'neck_fwd','head':'head_fwd'}.get(n,'_')),0,0]
    for k,x in p.items():
        if k[:5] in('body_','hand_','face_'): a[NAMES.index(k)]=x
        elif k[:5]=='skel_':
            for n in [k,'skel_right_'+k[5:],'skel_left_'+k[5:]]:
                if n in NAMES: a[NAMES.index(n)]=x
    v=g(identity=a,rotations=g.world_aligned_to_bone_aligned_rotations(np.deg2rad(r)))
    v=np.asarray(v[:,[0,2,1]]*[1,-1,1],float); v[:,2]-=v[:,2].min(); return v/v[:,2].max()
assert np.abs(big({'arm_out':8,'arm_fwd':9,'neck_fwd':-5,'body_003':1})-base({'arm_out':8,'arm_fwd':9,'neck_fwd':-5,'body_003':1})).max()<1e-6
fit.vertices=big
B=dict(FULL)
for k in ['arm_tw','elbow_tw','leg_tw','foot_tw','w0','w1','w2','spine_2_x','spine_3_x']+[f+str(i) for f in F for i in range(6)]: B[k]=(0,5,-45,45)
for i in range(20,100): B[f'body_{i:03d}']=(0,1,-3,3)
for i in range(8): B[f'hand_{i:03d}']=(0,1,-3,3)
for i in range(30): B[f'face_{i:03d}']=(0,1,-3,3)
SETS['big']=B
t=dict(np.load(sys.argv[2])); T=norm(sys.argv[1])
print(len(FULL),len(B),flush=True)

from scipy.spatial import cKDTree
def dense(v,f,gap=.0025):
    f=np.asarray(f); f=f if f.shape[1]==3 else np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]])
    c=v[f]; L=np.linalg.norm(c-np.roll(c,1,1),axis=2).max(1); n=np.ceil(L/gap).astype(int).clip(1); out=[]
    for k in np.unique(n):
        i,j=np.meshgrid(np.arange(k),np.arange(k)); m=i+j<k; a=(i[m]+1/3)/k; b=(j[m]+1/3)/k
        out.append(np.einsum('kp,fpd->fkd',np.stack([1-a-b,a,b],1),c[n==k]).reshape(-1,3))
    return np.concatenate(out)
ref=np.load(sys.argv[1]); TD=dense(T,ref['f']); tt=cKDTree(TD)
skin=np.asarray(g.vertex_group_indices('skin_exterior')) if callable(g.vertex_group_indices) else None
q=np.asarray(g.quads); keep=np.isin(q,skin).all(1)
def dist(v):
    best=9e9
    for s in np.arange(-.05,.0501,.005):
        w=v+[0,s,0]; e=tt.query(w[skin][::20])[0].mean()
        if e<best: best,o=e,s
    D=dense(v+[0,o,0],q[keep]); a=tt.query(D[::5])[0]; b=cKDTree(D).query(TD[::5])[0]
    return [round(x*1500,1) for x in ((a.mean()+b.mean())/2,a.mean(),b.mean())]
if sys.argv[4]=='outline':
    for kind in ('full','big'):
        x=fit.fit(t,kind,{},1e-3,max_rounds=14)['rounds'][-1]; v=big(x['params']); print(kind,x['used_iou'],dist(v),flush=True)
        np.savez(O+kind+'-0.001.npz',v=v,f=g.quads)
    sys.exit()
def icp(kind,prior,z0=None,rounds=25):
    spec=SETS[kind]; K=list(spec); zero=np.array([spec[k][0] for k in K],float); un=np.array([spec[k][1] for k in K]); lo=(np.array([spec[k][2] for k in K])-zero)/un; hi=(np.array([spec[k][3] for k in K])-zero)/un
    P=lambda z:{k:zero[i]+z[i]*un[i] for i,k in enumerate(K)}
    z=np.zeros(len(K)) if z0 is None else z0; off=np.zeros(3); idx=skin[::6]
    sub=TD[::40]
    for n in range(rounds):
        v=big(P(z)); w=v+off
        J=np.stack([(big(P(z+np.eye(len(z))[i]*.25))-v)/.25 for i in range(len(z))],2)  # V,3,P
        i1=idx; t1=TD[tt.query(w[i1])[1]]
        i2=skin[cKDTree(w[skin]).query(sub)[1]]
        ii=np.concatenate([i1,i2]); r=np.concatenate([w[i1]-t1,w[i2]-sub]); d=np.linalg.norm(r,axis=1); wt=1/np.maximum(d,.01)
        JJ=np.concatenate([J[ii].reshape(-1,len(z)),np.tile(np.eye(3),(len(ii),1))],1); W=np.repeat(wt,3)
        M=(JJ*W[:,None]).T@JJ/len(ii); b=(JJ*W[:,None]).T@r.ravel()/len(ii)
        R=np.diag(np.r_[np.full(len(z),prior),np.zeros(3)]); 
        s=-np.linalg.solve(M+R+1e-9*np.eye(len(M)),b+np.r_[prior*z,0,0,0]); z=np.clip(z+np.clip(s[:-3],-1.5,1.5),lo,hi); off=off+s[-3:]
    return P(z)
for kind,prior in [('full',1e-5),('full',1e-6),('big',1e-5),('big',1e-6)]:
    p=icp(kind,prior); v=big(p); v0=v-[(v[:,0].min()+v[:,0].max())/2,0,0]; S=sampler(v)
    print(kind,prior,'mm(avg, to-ref, from-ref)',dist(v0),{a:round(iou(silhouette(v,S,a),t[a]),1) for a in t},'sat',sum(min(p[k]-SETS[kind][k][2],SETS[kind][k][3]-p[k])<1e-6 for k in p),flush=True)
    np.savez(O+'icp-%s-%g.npz'%(kind,prior),v=v,f=g.quads)
