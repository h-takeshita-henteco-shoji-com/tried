"""python move_collar.py 動作のフォルダ : 襟が胸に対して何mm動いたかを、場面ごとに測る。着物は、フォルダの tied.npz を読む。値は左右(着る人の左が正)、前後(後ろが正)、上下。"""
import sys,numpy as np,json
w=sys.argv[1]; d=np.load(w+'/tied.npz'); T=np.load(w+'/turn.npz')['chest']; at=json.load(open(w+'/frames.json'))
r=d['rest']; x=d['x']; t=-r[:,2]; body=d['tag']!='sleeve'
back=body&(r[:,1]>0)&(t<.002)&(abs(r[:,0])<=.057)
print('首の後ろの襟の点',back.sum())
def loc(f,m): return (x[f][m].astype(float)-T[f][:,3])@T[f][:,:3]
for k,f in at['scenes'].items():
    a,b=loc(at['start'],back).mean(0),loc(f,back).mean(0)
    s=[]
    for side in (-1,1):
        m=(d['tag']=='collar')&(r[:,1]<=0)&(d['outer'] if side>0 else ~d['outer'])&(t>.1)&(t<.45)
        s.append(((loc(f,m)-loc(at['start'],m)).mean(0)*1000).round(1).tolist())
    print(k,'襟の後ろの移動mm(左右,前後,上下)',((b-a)*1000).round(1),'前襟 右',s[0],'左',s[1])
