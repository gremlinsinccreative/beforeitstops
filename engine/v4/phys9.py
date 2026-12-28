# Quicksand buoyancy check for video 9: how deep does a standing person float in quicksand?
# Body = MakeHuman CC0 base ('man'), volume below height z by vertical-ray parity on a 5 mm grid.
import numpy as np
H=dict(np.load('/home/claude/beforeitstops/engine/v7/human/base_cc0.npz'))
V=H['V']+H['T_man']; P=np.c_[V[:,0],-V[:,2],V[:,1]]*.1
F=H['F_body']; tri=[]
for f in F:
    f=f[f>=0]; 
    for k in range(1,len(f)-1): tri.append((f[0],f[k],f[k+1]))
T=P[np.array(tri)]; P0=P[np.unique(np.array(tri))]; zmin=P0[:,2].min(); T[...,2]-=zmin; top=P0[:,2].max()-zmin
h=.005; xs=np.arange(P0[:,0].min(),P0[:,0].max(),h)+h/2; ys=np.arange(P0[:,1].min(),P0[:,1].max(),h)+h/2
zb=np.arange(0,top+h,h); vol=np.zeros(len(zb))
hits={}
for t in T:
    a,b,c=t; x0,x1=t[:,0].min(),t[:,0].max(); y0,y1=t[:,1].min(),t[:,1].max()
    ix=np.where((xs>=x0)&(xs<=x1))[0]; iy=np.where((ys>=y0)&(ys<=y1))[0]
    if not len(ix) or not len(iy): continue
    X,Y=np.meshgrid(xs[ix],ys[iy],indexing='ij'); 
    d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(d)<1e-12: continue
    l1=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; l2=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; l3=1-l1-l2
    m=(l1>=0)&(l2>=0)&(l3>=0); Z=l1*a[2]+l2*b[2]+l3*c[2]
    for i,j,z in zip(*np.where(m),Z[m]): hits.setdefault((ix[i],iy[j]),[]).append(z)
col=np.zeros(len(zb)); 
for k,z in hits.items():
    z=np.sort(np.array(z)); 
    if len(z)%2: z=z[:-1]
    for a_,b_ in z.reshape(-1,2): col+=np.clip(np.minimum(zb,b_)-a_,0,None)*h*h
Vt=col[-1]; print('height %.3f m, volume %.1f L (MakeHuman base mesh)'%(top,Vt*1000))
for rb,rs,lab in ((1.0,2.0,'NatGeo: body ~1, quicksand ~2 g/ml'),(0.985,2.0,'lungs full'),(1.06,2.0,'denser body')):
    fr=rb/rs; z=np.interp(fr*Vt,col,zb); print(lab,'fraction under %.2f -> sinks to %.2f m (%.0f%% of height)'%(fr,z,z/top*100))
