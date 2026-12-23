# splash height above the still surface (fill 1.05 jar units, 1 unit = 8 cm), per frame: 99.8th percentile of particle height (robust top of the jet/crown)
import numpy as np,sys,os
def tops(n):
    r=[];f=0
    while os.path.exists(f'out/{n}_{f:04d}.bin'):
        b=open(f'out/{n}_{f:04d}.bin','rb').read(); k=np.frombuffer(b,'<i4',1)[0]; p=np.frombuffer(b,'<f4',k*3,8).reshape(-1,3)
        r.append(max(0.,float(np.percentile(p[:,2],99.8))-1.05)*8); f+=1
    return np.array(r)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=tops(n); print(n,len(t),'peak cm %.1f at fr %d'%(t.max(),t.argmax()), 'maxz', ' '.join('%.0f'%x for x in t[::5]))
def tip(n,q=99.99):
    r=[];f=0
    while os.path.exists(f'out/{n}_{f:04d}.bin'):
        b=open(f'out/{n}_{f:04d}.bin','rb').read(); k=np.frombuffer(b,'<i4',1)[0]; p=np.frombuffer(b,'<f4',k*3,8).reshape(-1,3)
        r.append(max(0.,float(np.percentile(p[:,2],q))-1.05)*8); f+=1
    return np.array(r)
