import numpy as np,sys
from scipy.ndimage import gaussian_filter,zoom
from skimage.measure import marching_cubes
def load(name,fr,N):
    top=dict(water=.80,honey=.86,merc=.93).get(name,.8)
    b=open(f'out/{name}_{fr:04d}.bin','rb').read(); n=np.frombuffer(b,'<i4',1)[0]; cx=np.frombuffer(b,'<f4',1,4)[0]
    p=np.frombuffer(b,'<f4',n*3,8).reshape(-1,3).copy(); p[:,:2]-=cx
    h=1/N/1.6; lo=np.array([-.66,-.66,0.]); S=(np.array([1.32,1.32,2.5])/h).astype(int)
    q=(p-lo)/h-.5; i=np.floor(q).astype(int); f=q-i; g=np.zeros(S.prod()+1,np.float32)
    for a in (0,1):
        for c in (0,1):
            for d in (0,1):
                j=np.clip(i+[a,c,d],0,S-1); w=np.abs(1-a-f[:,0])*np.abs(1-c-f[:,1])*np.abs(1-d-f[:,2]); g[:-1]+=np.bincount(j[:,0]*S[1]*S[2]+j[:,1]*S[2]+j[:,2],w,S.prod())
    g=g[:-1].reshape(S)/(8/1.6**3); g=np.minimum(g,1.0); X=(np.arange(S[0])+.5)*h+lo[0]; Z=(np.arange(S[2])+.5)*h; r2=np.hypot(X[:,None],X[None,:]); g[(r2<.5)[:,:,None]&(Z<.098)[None,None,:]]=1; g[((r2>.452)&(r2<.5))[:,:,None]&((Z<top))[None,None,:]]=1; g1=gaussian_filter(g,1.15)
    v,t,_,_=marching_cubes(np.pad(g1,1),.42); v=(v-1+.5)*h+lo
    r=np.hypot(v[:,0],v[:,1]); m=(r>.476)&(v[:,2]<1.5); k=np.where(m,.5035/np.maximum(r,1e-6),1); v[:,:2]*=k[:,None]
    v[:,2]=np.where((v[:,2]<.095),.058,v[:,2]); r=np.hypot(v[:,0],v[:,1]); q=(v[:,2]<.06)&(r>.466); v[:,:2]*=np.where(q,.466/np.maximum(r,1e-6),1)[:,None]; return v,t[:,::-1]
