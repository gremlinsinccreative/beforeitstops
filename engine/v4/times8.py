import os
SL=dict(st=4,gl=1,ab=2)
def times(n):
    b=[float(x) for x in open(f'out/{n}_ball.txt')]
    e=next(i for i,v in enumerate(b) if v-.17<=1.05)      # ball touches the surface
    m=min(b); k=next(i for i,v in enumerate(b) if v<m+0.002)  # ball on the floor
    return e,k,(k-e)/24/SL[n]
if __name__=='__main__':
    for n in SL:
        if os.path.exists(f'out/{n}_ball.txt'):
            try: print(n,times(n))
            except StopIteration: print(n,'not yet')
