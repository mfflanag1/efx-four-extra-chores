"""Second coverage test. Use high-item counts, a different domain traversal and explicit lifts."""
from collections import defaultdict, Counter
from itertools import combinations_with_replacement as multisets, product, combinations
from functools import cache

def insist(q,*data):
    if not q:raise RuntimeError(data)
stats=Counter()
def test(x,parts,r,limited):
    owner={}
    for i,row in enumerate(parts):
        insist(row>0,x,row)
        while row:
            j=row.bit_length()-1
            row-=1<<j
            insist(j not in owner,x,j)
            owner[j]=i
    insist(sorted(owner)==list(range(len(x))),x)
    n=len(parts)
    cnt=[p.bit_count() for p in parts]
    for i in range(n):
        high=[0]*n
        for j,v in enumerate(x):
            if v&(1<<i)==0:high[owner[j]]+=1
        # The worst deletion removes a low item when possible.
        # Compare linear functions of the excess high price r-1.
        worst=min(cnt[i]-1,high[i])
        for j in range(n+int(limited)):
            a,b=(cnt[j],high[j]) if j<n else (2,2)
            diff=a-cnt[i]+1
            slope=b-worst
            insist(diff+slope*(max(2,r)-1)>=0,x,r,i,j)
            insist((slope>=0 if r in (0,8) else diff+slope*r>=0),x,r,i,j)
    return min(cnt)

def projections():
    d=defaultdict(dict)
    for line in open('projection.cert'):
        if line[0]=='#':
            r=int(line.split()[1])
            continue
        k,s,v,*a=map(int,line.split())
        if len(a)==v:continue
        x=tuple(a[:v])
        insist(len(a)==v+k and len(x)<=2*k+s and all(0<t<1<<k for t in x),a)
        length=test(x+(0,)*(2*k+s-v),a[v:],r,True)
        d[k,s,x][r]=length
        stats['projections']+=1
    return d

@cache
def subsets(c):
    return list(range(1,1<<c))
def fits(x,c):
    for t in subsets(c):
        a=t.bit_count()
        if a>=3:continue
        if sum((v|t)==t for v in x)>=2*a:return False
    return True
@cache
def inside(c,e):
    return [p for p in multisets(range(1,1<<c),2*c+e) if fits(p,c)]

def second():
    checked=set()
    for line in open('lifts.cert'):
        z=tuple(map(int,line.split()))
        test(z[:-5],z[-5:],0,False)
        checked.add(tuple(sorted(z[:-5])))
    stats['full profiles']=len(checked)
    data=projections()
    reached=set()
    for k in (3,2):
        for s in (4,3,2,1):
            for all_masks in multisets(range(1<<k),2*k+s):
                x=tuple(t for t in all_masks if t)
                base=data[k,s,x]
                for r in range(2,9):
                    if r in base or 0 in base:continue
                    stats['missed direct']+=1
                    insist(k<s,k,s,x,r)
                    def extra(*idx,internal=0):
                        y=tuple(z for j,z in enumerate(x) if j not in idx)
                        rec=data[k,s-len(idx)-internal,y]
                        return max(rec.get(0,0),rec.get(r,0))>=2
                    if all_masks[1]==0:
                        insist(extra(internal=1) or extra(internal=2),x,k,s,r)
                    for c,e in product(range(2,4),range(2)):
                        if c+k<5 or (e and all_masks[0]!=0):continue
                        if all_masks.count(0)>=k+c+e:continue
                        if e and extra(internal=1):continue
                        # Try all extensions. Impose private and pair caps while growing
                        # the lift, up to identical occurrences. Discard a branch if
                        # a shared item could finish it or if its forced columns alone
                        # violate the large-group bound.
                        n=c+k
                        options=[]
                        for j,v in enumerate(x):
                            shared=not (extra(j) or (e and extra(j,internal=1)))
                            options.append([mask for mask in range(1<<n) if
                                 mask>>c==v and mask.bit_count()<=n-2 and
                                 (shared or mask==(v<<c))])
                        fixed=[pool[0] for pool in options if len(pool)==1]
                        if any(sum((z|t)==t for z in fixed)>2*t.bit_count()+(-1 if t.bit_count()<c else 1)
                               for t in subsets(n)):continue
                        insist((k,c)==(2,3),k,c,s,r,x)
                        def walk(p):
                            j=len(p)
                            if j==len(options):
                                yield p
                                return
                            for z in options[j]:
                                if p and p[-1]>z:continue
                                if any(extra(i,j) and any((p[i]>>a)&1 and (z>>b)&1 and a!=b
                                      for a,b in product(range(c),repeat=2)) for i in range(j)):continue
                                q=p+(z,)
                                if fits(q,n):yield from walk(q)
                        for p in walk(()):
                            for a in inside(c,e):
                                z=tuple(sorted((0,)*(all_masks.count(0)-e)+a+p))
                                insist(z in checked,z,r,k,s,c,e)
                                reached.add(z)
                                stats['full tests across intervals']+=1
    insist(reached==checked,len(reached),len(checked))
    print(dict(stats))
    print('PASS')

if __name__=='__main__':second()
