# independent SI check for video 8 (viscosity ladder): 2.7 cm steel ball, 8 cm jar, entry 1.9 m/s, 6.4 cm of travel to the floor
import numpy as np
r=0.0135; L=0.08*0.805; rs=7850; g=9.81; lam=2*r/0.0784
KW=(1-0.75857*lam**5)/(1-2.1050*lam+2.0865*lam**3-1.7068*lam**5+0.72603*lam**6)
def run(rho,mu,v0=1.9,dt=1e-6,T=5):
    z=0;v=v0;t=0
    while z<L and t<T:
        Re=max(rho*v*2*r/mu,1e-9); Cd=24/Re*KW*(1+.15*Re**.687)+.42/(1+42500*Re**-1.16)
        F=(rs-rho)*g*4/3*np.pi*r**3-0.5*rho*Cd*np.pi*r*r*v*v; m=(rs+.5*rho)*4/3*np.pi*r**3; v+=F/m*dt; z+=v*dt; t+=dt
    return t
# air: free fall
ta=(-1.9+np.sqrt(1.9**2+2*g*L))/g
print('air  %.3f s'%ta)
print('water %.3f s'%run(998,1.0016e-3))
print('glycerine %.3f s'%run(1261,1.49))
print('honey %.3f s'%run(1419.8,14.095))
for mu in (2.7e7,2.3e8):
    vt=2/9*(rs-1100)*g*r*r/(mu*KW); t=L/vt; print('pitch mu %.1e: v %.2e m/s, %.0f days (%.1f months), x water %.1e'%(mu,vt,t/86400,t/86400/30.44,mu/1.0016e-3))
print('KW',KW)
