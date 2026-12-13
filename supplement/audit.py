"""Direct exact comparisons for the reference examples. Does not import the allocator."""
from fractions import Fraction
from collections import Counter
import json
from itertools import combinations
def need(condition,data):
    if not condition:raise ValueError(data)

def verify(i,n,x,bounded,parts):
    s=len(x)-2*n
    u=sum(map(bool,x))-n
    if bounded:
        f={}
        for a in range(1,1<<n):
            b=a.bit_count()
            f[a]=sum(bool(v&a) for v in x)-b
            need(f[a]>0 and sum(0<v and v&a==v for v in x)<=2*b+(-1 if b<=3 else 1),(i,a))
            totals['agent subsets']+=1
        if n in (5,6) and s==4 and u==6:
            totals['Proposition O core']+=1
            if all(any(f[a]<3*((a>>p&1)+(a>>q&1)) for a in f) for p,q in combinations(range(n),2)):
                totals['core without two quadruples']+=1
    end=Fraction(1,2 if bounded else 1)
    for lo,hi,board,trace in parts:
        a,b=Fraction(lo),Fraction(hi)
        need(0<=a<b==end,(i,a,b,end))
        end=a
        need(len(board)==n and sorted(j for row in board for j in row)==list(range(len(x))),i)
        for t in (a,b):
            for owner,pile in enumerate(board):
                def price(j):return t.numerator if x[j]&(1<<owner) else t.denominator
                for j in pile:
                    cost=sum(price(k) for k in pile if k!=j)
                    if bounded:
                        need(cost<=t.numerator+t.denominator,(i,owner,j))
                        totals['deletion bounds']+=1
                    for other,row in enumerate(board):
                        if owner==other:continue
                        need(cost<=sum(price(k) for k in row),(i,owner,j,other))
                        totals['EFX comparisons']+=1
        totals['intervals']+=1
        for event in trace:
            names[event if type(event)==str else event[0]]+=1
    need(end==0,i)

totals,names=Counter(),Counter()
if __name__=='__main__':
    for i,line in enumerate(open('examples.jsonl')):
        kind,n,x,bounded,parts=json.loads(line)
        verify(i,n,x,bounded,parts)
        totals['examples']+=1
        totals['bounded' if bounded else 'general']+=1
    for table in [totals,names]:print(dict(sorted(table.items())))
    print('PASS')
