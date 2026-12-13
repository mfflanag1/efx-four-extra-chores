"""Proposition Q. Bits encode cheap observers and indices start at zero."""
import networkx as nx
from construct import match,require,valid
from fractions import Fraction

def variable(n,x,ratio,trace=None):
    r=Fraction(ratio)
    x=list(x)
    s=len(x)-2*n
    u=len(x)-x.count(0)-n
    require(2<=s<=n and s<=u<=2*s and r>=1,'range')
    require(all(0<=z<1<<n for z in x),'mask')
    # Check every agent's minimum surplus via one constrained cut.
    g=nx.DiGraph()
    for i in range(n):
        g.add_edge('a',i,capacity=1)
        for j,z in enumerate(x):
            if z>>i&1:g.add_edge(i,n+j)
    for j in range(len(x)):g.add_edge(n+j,'b',capacity=1)
    for i in range(n):
        g['a'][i]['capacity']=10*n
        f=nx.minimum_cut_value(g,'a','b')-n
        require(0<=f<=2,'surplus',i,f)
        g['a'][i]['capacity']=1
    repeat=[z|(z<<n) for z in x]+[((1<<n)-1)<<n]*(n-s)
    rows=match(n*2,repeat,[1]*(n*2))
    require(rows,'second matching')
    board=rows[:n]
    used={p[0] for p in board}
    U=[j for j,z in enumerate(x) if z and j not in used]
    flow=nx.DiGraph()
    flow.add_edge('a','start',capacity=s,weight=0)
    for j in U:flow.add_edge(n+j,'b',capacity=1,weight=0)
    for i in range(n):
        choices=[j for j in U if x[j]>>i&1]
        flow.add_edge('start',i,capacity=1,weight=int(len(choices)<2))
        for j in choices:flow.add_edge(i,n+j,capacity=1,weight=0)
    out=nx.max_flow_min_cost(flow,'a','b')
    pairs=[]
    for i in range(n):
        for j,z in out[i].items():
            if z:
                pairs.append(i)
                board[i].append(j-n)
                U.remove(j-n)
    require(len(pairs)==s,'size')
    def forbid(i,j):
        a,b=board[i]
        return x[a]&x[b]&x[j]
    for pos,j in enumerate(U):
        if all(forbid(i,j) for i in pairs):
            require(x[j]>>pairs[0]&1,'swap')
            board[pairs[0]][1],U[pos]=j,board[pairs[0]][1]
            if trace is not None:trace.append('swap')
            break
    allowed=[sum(1<<j for j,k in enumerate(U) if not forbid(i,k)) for i in pairs]
    fill=match(len(U),allowed,[1]*len(U))
    require(fill is not None,'fillers')
    for j,(a,) in zip(U,fill,strict=True):board[pairs[a]].append(j)
    empty=iter(j for j,z in enumerate(x) if not z)
    for i in range(n):
        if len(board[i])<2+int(i in pairs):board[i].append(next(empty))
    require(valid(n,x,r,board),'EFX')
    return board
