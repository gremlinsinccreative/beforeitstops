import v7 as v4,sys,os,time,math,json
import bpy
from mathutils import Vector
# shots: name, length, first sim frame
SH=[('d010',90,-30),('pan1',11,0),('d050',66,-3),('pan2',11,0),('d250',112,-3)]
X=v4.JX; T=[];
def es(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def eo(t): t=max(0,min(1,t)); return 1-(1-t)**3
def lerp(a,b,t): return tuple(p*(1-t)+q*t for p,q in zip(a,b))
CAM=dict(d010=((.95,-2.75,1.95),(.20,-2.35,1.55),(0,0,1.0),(0,0,1.08)),d050=((-.95,-2.7,1.75),(.35,-2.45,1.6),(0,0,1.0),(0,0,1.15)),d250=((.75,-2.95,1.75),(.35,-4.5,2.55),(0,0,1.05),(0,0,2.15)))
def cam(n,t):
    a,b,c,d=CAM[n]; e=es(min(1,t*1.6)) if n=='d250' else es(t); p=lerp(a,b,e); q=lerp(c,d,e); x=X[n]; return (p[0]+x,p[1],p[2]),(q[0]+x,q[1],q[2])
HIT={}
for _n in X:
    _b=v4.ball[_n]; HIT[_n]=next(i for i,z in enumerate(_b) if z-.17<=1.05)
F=[]
def sim(n,s0,i): return s0+i
for k,(n,L,s0) in enumerate(SH):
    for i in range(L):
        if n.startswith('pan'):
            A,B=SH[k-1][0],SH[k+1][0]; t=es((i+1)/(L+1)); (p,q),(u,w)=cam(A,1),cam(B,0); P=lerp(p,u,t); Q=lerp(q,w,t); st={A:SH[k-1][2]+SH[k-1][1]-1,B:SH[k+1][2]}; st[A]=sim(A,SH[k-1][2],SH[k-1][1]-1)
        else:
            P,Q=cam(n,i/(L-1)); st={n:sim(n,s0,i)}
            hit=HIT[n]; d=sim(n,s0,i)-hit
            if 0<=d<14: a=(.012 if n=='d010' else .02 if n=='d050' else .04)*math.exp(-d/4); P=(P[0]+a*math.sin(d*2.4),P[1],P[2]+a*math.cos(d*2.9))
        F.append((n,P,Q,st))
N=len(F)
def bz(n,f):
    b=v4.ball[n]; return b[min(f,len(b)-1)] if f>=0 else b[0]-(b[0]-b[1])*(-1)*(-f)
if __name__=='__main__':
    a,b,step,w,h,spp=[int(x) for x in sys.argv[1:7]]; out=sys.argv[7]; os.makedirs(out,exist_ok=True); lim=float(sys.argv[8]) if len(sys.argv)>8 else 1e9
    v4.setup(w,h,spp); S=v4.S; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.45
    order=[s[0] for s in SH if s[0] in X]
    def state(n,i):
        if n in F[i][3]: return F[i][3][n]
        first=next(j for j,f in enumerate(F) if n in f[3]); return (SH[[s[0] for s in SH].index(n)][2]) if i<first else 10**4
    for i in range(N):
        n,P,Q,st=F[i]; v4.look(P,Q,40,1.5,(Q[0],-.12,Q[2]))
        for o,p in ((v4.camo,'location'),(v4.camo,'rotation_euler')): o.keyframe_insert(p,frame=i)
        v4.cam.dof.keyframe_insert('focus_distance',frame=i)
        for m in X: v4.B[m].location.z=bz(m,state(m,i)); v4.B[m].keyframe_insert('location',index=2,frame=i)
    t0=time.time(); c=0
    for i in range(a,min(b,N),step):
        f=f'{out}/{i:04d}.png'
        if os.path.exists(f): continue
        if time.time()-t0>lim: break
        S.frame_set(i)
        for m in X: v4.put(m,state(m,i))
        v4.tint(F[i][2][0]); v4.shoot(f); c+=1
    print('DONE',c,'sec/frame',round((time.time()-t0)/max(c,1),1),'have',len(os.listdir(out)),'of',N)
