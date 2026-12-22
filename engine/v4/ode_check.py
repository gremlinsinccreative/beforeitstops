# Independent SI check: 2.72 cm steel ball entering honey at 1.9 m/s, jar 7.84 cm wide, liquid 7.84 cm deep.
import math
d=0.0272; r=d/2; D=0.0784; lam=d/D; rs=7850; g=9.81; depth=0.0784; v0=1.9
K=(1-0.75857*lam**5)/(1-2.1050*lam+2.0865*lam**3-1.7068*lam**5+0.72603*lam**6)  # Haberman-Sayre wall factor
V=4/3*math.pi*r**3
print('lambda',round(lam,3),'K',round(K,2))
for T,mu,rho in ((40,1.3467,1406.9),(30,3.8726,1413.4),(20,14.095,1419.8)):
    m=rs*V; ma=m+0.5*rho*V; v=v0; x=0; t=0; dt=1e-6
    while x<depth-0.0 - 0.0:  # ball bottom travel until it hits the floor (centre travels depth - d)
        if x>=depth: break
        Re=rho*v*d/mu; F=3*math.pi*mu*d*v*(1+0.15*Re**0.687)*K
        a=((rs-rho)*V*g-F)/ma; v+=a*dt; x+=v*dt; t+=dt
    vt_st=2/9*(rs-rho)*g*r*r/mu/K
    print(T,'C mu',mu,'Pa s -> time to floor %.3f s, speed at floor %.3f m/s, terminal(stokes+wall) %.3f m/s'%(t,v,vt_st))
# Same model with the sim's start: ball released 0.5 units (4 cm) above contact at 1.92 m/s, drag/buoyancy scaled by the submerged volume fraction
print('--- with entry from 4 cm above at 1.92 m/s and partial submersion')
for T,mu,rho in ((40,1.3467,1406.9),(30,3.8726,1413.4),(20,14.095,1419.8)):
    z=0.04+0.0; v=1.92; t=0; dt=1e-6; tin=None  # z = height of ball bottom above surface
    while True:
        h=-z; sub=0 if h<=0 else 1 if h>=d else (h*h*(3*r-h))/(4*r**3)
        if tin is None and z<=0: tin=t
        if -z>=depth: break
        Re=rho*abs(v)*d/mu; F=3*math.pi*mu*d*v*(1+0.15*Re**0.687)*K*sub
        a=((rs-rho*sub)*V*g-F)/(rs*V+0.5*rho*V*sub); v+=a*dt; z-=v*dt; t+=dt
    print(T,'C: surface to floor %.3f s'%(t-tin))
