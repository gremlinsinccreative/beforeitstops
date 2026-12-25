# independent SI check: 2.72 cm ice ball dropped into 7.84 cm of liquid in an 8 cm jar
import math,sys
def run(rhos,rho,mu,v0,dt=1e-5,T=4):
    r=.0136; V=4/3*math.pi*r**3; A=math.pi*r*r; g=9.81; depth=.0784; z=0.0 # z = depth of ball bottom below surface (+ down)
    v=v0; t=0; zmax=0; hit=None; out=[]
    lam=r/.0392; KW=(1-0.75857*lam**5)/(1-2.1050*lam+2.0865*lam**3-1.7068*lam**5+0.72603*lam**6)
    while t<T:
        h=min(max(z,0),2*r); sub=(h*h*(3*r-h))/(4*r**3)
        Re=abs(v)*2*r*rho/mu+1e-9
        Cd=24/Re*KW*(1+.15*Re**.687)+0.42/(1+42500*Re**-1.16)
        Fd=-0.5*rho*Cd*A*v*abs(v)*sub
        m=(rhos+.5*rho*sub)*V
        a=(rhos*V*g-rho*V*sub*g+Fd)/m
        v+=a*dt; z+=v*dt; t+=dt
        if z>depth: z=depth; hit=hit or t; v=-v*.12 if abs(v)>.05 else 0
        zmax=max(zmax,z); out.append((t,z,v))
    return zmax,hit,z,out
for name,rho,mu in (('water',998,1.0e-3),('ethanol',789,1.2e-3),('deadsea',1240,3.0e-3)):
    for v0 in (0.4,0.6,0.8,1.0):
        zm,hit,zf,_=run(917,rho,mu,v0)
        print(name,v0,'max bottom depth cm %.2f'%(zm*100),'floor at %s'%(None if hit is None else round(hit,3)),'final bottom depth cm %.2f'%(zf*100+0))
print('---timeline v0=0.6')
for name,rho,mu in (('water',998,1.0e-3),('ethanol',789,1.2e-3),('deadsea',1240,3.0e-3)):
    zm,hit,zf,out=run(917,rho,mu,0.6,T=5)
    s=[f'{t:.2f}:{z*100:.1f}' for t,z,v in out[::10000]]
    print(name,' '.join(s))
