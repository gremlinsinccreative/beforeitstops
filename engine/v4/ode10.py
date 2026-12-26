# independent SI check for video 7 (bowling balls in water): ball centre ODE, real units, no grid.
import math
L=.635; R=8.5*.0254/2; V=4/3*math.pi*R**3; A=math.pi*R*R; g=9.81; rw=998; nu=1.0e-6
surf=1.05*L; floor=.075*L+R   # centre height at floor contact (jar floor + gap), metres
def run(lb,T=4.0,dt=1e-4):
    m=lb*.45359237; rs=m/V; z=surf+R+.10*L; v=-1.0*L; t=0; out=dict(rho=rs); zmin=z; tf=None
    while t<T:
        h=surf-(z-R); sub=0 if h<=0 else 1 if h>=2*R else h*h*(3*R-h)/(4*R**3)
        Re=abs(v)*2*R/nu+1e-9; Cd=24/Re*(1+.15*Re**.687)+.42/(1+42500*Re**-1.16)
        me=m+.5*rw*V*sub; F=-m*g+rw*V*sub*g-.5*rw*Cd*A*v*abs(v)*sub
        v+=F/me*dt; z+=v*dt; t+=dt
        if z<=floor: z=floor; v=0; tf=tf or t
        if z<zmin: zmin=z; out['t_low']=round(t,3)
        if tf is None and sub>=1 and v>0 and 'resurf' not in out and z-R>=surf-2*R: pass
        if v>0 and z+R>=surf and 'resurf' not in out and zmin<surf-R: out['resurf']=round(t,3)
    out.update(floor_t=tf and round(tf,3),lowest_bottom_cm_below_surface=round((surf-(zmin-R))*100,1),depth_cm=round((surf-.07*L)*100,1)); return out
for lb in (8,11,16): print(lb,'lb',run(lb))
