# events from the sim's ball track (jar units; surface 1.05, floor contact ~0.245, ball radius 0.17)
SL=dict(b16=2,b11=2,b08=2)
def track(n): return [float(x) for x in open(f'out/{n}_ball.txt')]
def events(n):
    b=track(n); e=next(i for i,v in enumerate(b) if v-.17<=1.05)          # touches the surface
    m=min(b); k=next((i for i,v in enumerate(b) if v<.26),None)              # on the floor (None = never)
    lo=b.index(m)                                                            # deepest point
    up=next((i for i in range(lo,len(b)) if b[i]>.86),None)                  # back up at the surface (centre within 0.19 of it)
    return dict(e=e,k=k,lo=lo,up=up,deep_cm=(1.05-(m-.17))*63.5)
if __name__=='__main__':
    for n in SL:
        try:
            d=events(n); b=track(n); print(n,d,'final centre %.3f, top above surface cm %.2f'%(b[-1],(b[-1]+.17-1.05)*63.5))
        except Exception as ex: print(n,ex)
