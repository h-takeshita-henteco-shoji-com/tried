"""python loopback.py : 描いたさよの映像から表情を読み取り、元の時刻表の動きと比べる(#279)。GNM環境で、comparison のフォルダから実行する。

読み取りは gnm-v4-lite(https://huggingface.co/sayakaaiart/gnm-v4-lite)。E/loop に、表現ごとの npz を置いておく。
"""

import sys,json,os,numpy as np
sys.path[:0]=["exp405"]
import body
E=os.path.expanduser("~/Library/Caches/tried/279/")
g=body.g; size=1.5/np.ptp(np.asarray(g()[:,1])); B=np.asarray(g.expression_basis,float)[:,:,[0,2,1]]*[1,-1,1]*size*1000
S=np.load(E+"express.npz"); P=json.loads(str(S["marks"])); K=np.load(E+"w/tracks.npz"); clips={c["name"]:c["first"] for c in json.load(open(E+"w/clips.json"))}
names=[k for k in S.files if k not in("warm","marks")]
M=dict(眉の内側上下=("brow_inL",2),上まぶた上下=("lid_upL",2),頬上下=("cheekL",2),口角横=("cornerL",0),口角上下=("cornerL",2),下唇上下=("low",2))
for n in ("喜び","驚き","怒り","悲しみ","遠慮なく笑う","いきむ"):
    f0=clips[n]; d=np.load(E+f"loop/{n}.npz"); c=d["expression.coefficients"].astype(float); fr=d["frame"]; c=c-c[:10].mean(0)
    out=[]
    for m,(p,a) in M.items():
        true=sum(K["face_"+k][f0+fr]*S[k][P[p],a]*1000 for k in names if "face_"+k in K.files)
        true=true-true[:10].mean(); got=c@B[:,P[p],a]
        r=np.corrcoef(true,got)[0,1] if np.ptp(true)>.5 else np.nan; s=(true@got)/(true@true) if np.ptp(true)>.5 else np.nan
        out.append(f"{m} 元{true[np.abs(true).argmax()]:+.1f} 写{got[np.abs(true).argmax()]:+.1f}mm 相関{r:.2f} 割合{s:.2f}")
    print(n,*out,sep="\n   ")
