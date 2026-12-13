"""Deterministic examples and exact price intervals. Write JSON lines to stdout."""
import json,random
from fractions import Fraction as Q
from collections import Counter
import construct as c
rng=random.Random(13122026)

def interval(n,x,board,bounded):
    # price of an expensive item is one, the cheap price is in [0,1].
    start,stop=Q(0),Q(1,2) if bounded else Q(1)
    for i,pile in enumerate(board):
        def coeff(p):
            a=sum(x[j]>>i&1 for j in p)
            return len(p)-a,a
        levels=[coeff(p) for p in board]
        if bounded:levels.append((1,1))
        for j in pile:
            a,b=coeff([t for t in pile if t!=j])
            for d,e in levels:
                if b>e:stop=min(stop,Q(d-a,b-e))
                elif b<e:start=max(start,Q(d-a,b-e))
                elif d<a:raise ValueError('price')
    return start,stop

def sample(tag,n,x,bounded=False):
    # Move from the right endpoint to the next affine crossing.
    last=Q(1,2) if bounded else Q(1)
    parts=[]
    while last>0:
        # All crossings are fractions with denominator at most m.
        low=last-Q(1,2*(len(x)+2)**2)
        trace=[]
        if bounded:board=c.bounded(n,x,1/low,trace)
        else:board=c.allocate(n,x,1/low,trace=trace)
        a,b=interval(n,x,board,bounded)
        if not a<last<=b:raise ValueError((n,x,last,a,b))
        parts.append([str(a),str(last),board,trace])
        last=a
    print(json.dumps([tag,n,x,bounded,parts],separators=(',',':')))

def eligible(n,x,s,u):
    for T in range(1,1<<n):
        b=T.bit_count()
        if sum(bool(v&T) for v in x)<=b:return False
        if sum(bool(v) and v&~T==0 for v in x)>2*b+(-1 if b<=3 else 1):return False
    return True

def main():
    for line in open("hard.jsonl"):
        n,s,u,x=json.loads(line)
        sample("stress",n,x,True)
    for n in range(4,11):
        for m in range(2*n+1):
            sample('short',n,[rng.randrange(1<<n) for _ in range(m)])
        for s in range(1,5):
            for _ in range(18):
                m=2*n+s
                x=[rng.choice([0,rng.randrange(1<<n),1<<rng.randrange(n)]) for j in range(m)]
                sample('mixed',n,x)
    for n in range(4,9):
        for s in range(1,5):
            for u in range(s+1,min(n+1,2*s+1)+1):
                for j in range(12 if s<4 or u!=6 or n>=7 else 140):
                    while True:
                        x=[sum(1<<i for i in rng.sample(range(n),rng.randint(1,n-1))) for _ in range(n+u)]
                        x+=[0]*(n+s-u)
                        if eligible(n,x,s,u):break
                    sample('strict',n,x,True)
                    if j%4==0 and n>=5:
                        sample('deficient',n+2,x+[(1<<n)|1,0,0,0])
                        sample('equality',n+1,x+[(1<<n)|1,0])
    for s in range(1,5):
        n=8
        for k in (1,2,3):
            csize=n-k
            core=[(1<<csize)-1]*(2*csize+2)
            for v in range(2*k+s-1):
                for shared in (0,1):
                    x=core+[((1<<k)-1)<<csize|shared]*v+[0]*(2*k+s-2-v)
                    sample('overload',n,x)
    for k in [5,6]:
        for s,u in [(3,5),(4,7)]:
            x=[3]*3+[((1<<k)-1)<<2]*(k+u-1)+[0]*(k+2+s-u)
            sample('isolated',k+2,x,True)
    with open('lifts.cert') as stream:
        for i,line in enumerate(stream):
            if i%500==0:sample('finite',5,list(map(int,line.split()))[:-5])
if __name__=='__main__':main()
