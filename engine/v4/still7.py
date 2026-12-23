import v7 as v,sys,time
n=sys.argv[1]; f=int(sys.argv[2]); out=sys.argv[3]; px,py,pz,tz=[float(x) for x in sys.argv[4:8]]
v.ball={k:v.ball.get(k,[3.0]) for k in v.JX}
v.setup(360,640,10); x=v.JX[n]
v.B[n].location.z=v.ball[n][min(f,len(v.ball[n])-1)]; v.put(n,f)
v.look((x+px,py,pz),(x,0,tz),40,1.8,(x,-.12,tz)); t=time.time(); v.shoot(out); print('sec',time.time()-t)
