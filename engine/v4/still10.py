import v10 as v,sys
v.setup(324,576,8)
for n in v.JX: v.B[n].location.z=1.05
for n in v.JX: v.put(n,0)
for n,x in v.JX.items():
    v.look((x+.6,-2.7,1.6),(x,0,.95),40,1.5,(x,-.12,.95)); v.shoot(f'/tmp/claude-0/st_{n}.png')
