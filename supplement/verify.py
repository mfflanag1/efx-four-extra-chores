"""Check allocations, reduction coverage and every exceptional lift using integers."""
from pathlib import Path
from itertools import combinations_with_replacement as multisets, product, combinations
from collections import Counter
from functools import cache
import sys

def require(condition, data):
    if not condition: raise ValueError(data)

counts=Counter()
bands=[0,2,3,4,5,6,7,8]
def costs(band):
    return [(1,band or 2), (1,band+1) if band not in (0,8) else (0,1)]

def audit(k, masks, piles, band, projection):
    require(len(piles)==k and min(piles)>0 and sum(piles)==(1<<len(masks))-1
            and sum(p.bit_count() for p in piles)==len(masks), (masks,piles))
    sets=[[j for j in range(len(masks)) if p>>j&1] for p in piles]
    for i,own in enumerate(sets):
        for low,high in costs(band):
            price=[low if z>>i&1 else high for z in masks]
            totals=[sum(price[j] for j in pile) for pile in sets]
            limit=min(totals)
            if projection:limit=min(limit,2*high)
            for j in own:
                require(totals[i]-price[j]<=limit,(band,i,j,masks,piles))
            counts['directed tests']+=len(own)*(k-1+int(projection))

def read():
    data={}
    with open('projection.cert') as stream:
        for b in bands:
            require(next(stream).strip()==f'# {b}',b)
            for k in [2,3]:
                for v in range(2*k+5):
                    for x in multisets(range(1,1<<k),v):
                        for s in range(max(0,v-2*k),5):
                            a,c,l,*row=map(int,next(stream).split())
                            require((a,c,l,tuple(row[:v]))==(k,s,v,x),row)
                            piles=row[v:]
                            if piles:
                                audit(k,x+(0,)*(2*k+s-v),piles,b,True)
                                data[b,k,s,x]=min(p.bit_count() for p in piles)
                                counts['witnesses']+=1
        require(not stream.read().strip(),'extra')
    return data

@cache
def internals(e):
    return [x for x in multisets(range(1,8),6+e)
            if all(sum(z&t==z for z in x)<2*t.bit_count() for t in range(1,7))]

def cover(data):
    def ok(b,k,s,x,m=2):
        return max(data.get((a,k,s,x),0) for a in [0,b])>=m
    exceptions=set()
    for k in (2,3):
        for s in range(1,5):
            for v in range(2*k+s+1):
                for x in multisets(range(1,1<<k),v):
                    for b in bands[1:]:
                        if s<=k:
                            require(ok(b,k,s,x,1),(b,k,s,x))
                            counts["small"]+=1
                            continue
                        if v<=2*k+s-2:
                            require(any(ok(b,k,s-t,x,1+(t>0)) for t in range(3)),(b,k,s,x))
                            counts['overload']+=1
                        for c in range(5-k,4):
                            for e in range(2):
                                if v>2*k+s-e or v+c+e<=k+s:continue
                                counts['ordinary']+=1
                                if ok(b,k,s,x,1) or (e and ok(b,k,s-1,x)):continue
                                def can_take(j):
                                    y=x[:j]+x[j+1:]
                                    return ok(b,k,s-1,y) or (e and ok(b,k,s-2,y))
                                forced=[z for j,z in enumerate(x) if can_take(j)]
                                if any(sum(z&t==z for z in forced) > 2*t.bit_count()+(-1 if t.bit_count()<c else 1)
                                       for t in range(1,1<<k)):continue
                                require((k,c)==(2,3),(b,k,s,x,c,e,forced))
                                choices=[[0] if can_take(j) else [w for w in range(8) if w.bit_count()+z.bit_count()<=3] for j,z in enumerate(x)]
                                for y in product(*choices):
                                    if any(x[j]==x[j+1] and y[j]>y[j+1] for j in range(v-1)):continue
                                    if any(y[i] and y[j] and (y[i]|y[j]).bit_count()>=2 and
                                           ok(b,k,s-2,x[:i]+x[i+1:j]+x[j+1:]) for i,j in combinations(range(v),2)):continue
                                    external=tuple(8*z+w for z,w in zip(x,y))
                                    if any(sum(z&t==z for z in external)>2*t.bit_count()-1 for t in range(1,32) if t.bit_count()<=2):continue
                                    for a in internals(e):
                                        exceptions.add((a+external+(0,)*(4+s-e-v)))
    return sorted(exceptions)

def main():
    data=read()
    lifts=cover(data)
    print(len(lifts),'exceptional profiles')
    if '--emit' in sys.argv:
        for x in lifts:print(len(x),*x)
        return
    with open('lifts.cert') as stream:
        for x in lifts:
            p=list(map(int,next(stream).split()))
            require(x==tuple(p[:len(x)]),x)
            audit(5,x,p[len(x):],0,False)
        require(not stream.read().strip(),'extra lifts')
    print(dict(counts))
    print('PASS')
if __name__=='__main__':main()
