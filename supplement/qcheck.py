"""Exercise variable s with private and shared items, checking the whole ray r >= 1."""
from variable import variable
import random
from collections import Counter
rng=random.Random(815)
stats=Counter()

def check(n,s,items):
    x=items+[0]*(2*n+s-len(items))
    rng.shuffle(x)
    trace=[]
    rows=variable(n,x,3,trace)
    if sorted(j for p in rows for j in p)!=list(range(len(x))):raise ValueError('partition')
    stats['swaps']+=len(trace)
    stats['instances']+=1
    stats['s>4']+=s>4
    stats['largest s']=max(s,stats['largest s'])
    for i,q in enumerate(rows):
        if len(q) not in (2,3) or (len(q)==3 and sum(x[j]>>i&1 for j in q)<2):raise ValueError('deletion')
        for p in rows:
            if all(x[j]>>i&1 for j in p):raise ValueError('observed')
            stats['pile tests']+=1

for n in range(4,23):
    for s in sorted(set([2,3,n//2,n-1,n])):
        if s<2:continue
        for u in sorted(set([s,2*s-1,2*s])):
            x=[1<<i for i in range(n)]+[1<<(i%s) for i in range(u)]
            check(n,s,x)
        if 2*s<=n:
            y=[3<<(2*i) for i in range(s) for _ in range(4)]
            check(n,s,y+[1<<i for i in range(2*s,n)])
        # Start with s private pairs and one column shared by all s.
        check(n,s,[1<<i for i in range(n)]+[1<<i for i in range(s)]+[(1<<s)-1])
print(dict(stats))
print('PASS')
