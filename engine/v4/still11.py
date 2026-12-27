import v11 as v,sys
v.setup(270,480,6)
z=dict(air=.6,wa=.8,gy=.8,ho=.8,pi=1.2)
for n in v.JX: v.B[n].location.z=z[n]
for n in v.JX: v.put(n,0)
for n,x in v.JX.items():
    v.look((x+.6,-2.7,1.6),(x,0,.95),40,1.5,(x,-.12,.95)); v.shoot(f'st_{n}.png')
