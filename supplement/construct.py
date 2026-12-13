"""Exact reference construction for m <= 2n+4. Requires NetworkX."""
from collections import deque
from fractions import Fraction
from itertools import combinations, product
import networkx as nx

def require(ok,*where):
    if not ok:
        raise ValueError(where)


def match(n,x,demand):
    """Slot matching by alternating paths. Unmatched chores are allowed."""
    slots=[i for i,k in enumerate(demand) for _ in range(k)]
    adj=[[j for j,v in enumerate(x) if v>>i&1] for i in range(n)]
    home=[-1]*len(slots)
    holder=[-1]*len(x)
    for s in range(len(slots)):
        todo=deque([s])
        prev={}
        while todo:
            u=todo.popleft()
            for j in adj[slots[u]]:
                if j in prev:
                    continue
                prev[j]=u
                if holder[j]<0:
                    while j>=0:
                        v=prev[j]
                        holder[j]=v
                        home[v],j=j,home[v]
                    todo.clear()
                    break
                todo.append(holder[j])
        if home[s]<0:
            return None
    out=[[] for _ in range(n)]
    for i,j in zip(slots,home):
        out[i].append(j)
    return out


def valid(n,x,r,piles):
    if not piles or len(piles)!=n:
        return False
    if sorted(j for p in piles for j in p)!=list(range(len(x))):
        return False
    for i,pile in enumerate(piles):
        value=[1 if v>>i&1 else r for v in x]
        costs=[sum(value[j] for j in p) for p in piles]
        if any(costs[i]-value[j]>min(costs) for j in pile):
            return False
    return True


def exchange(x,r,board,i,low):
    j=min(range(len(board)),key=lambda j:sum(
        1 if x[t]>>i&1 else r for t in board[j]))
    board[i],board[j]=board[j],board[i]
    board[i].append(low)


def small(n,x,r,minimum=1,ceiling=None):
    """Bounded base cases. Enumerate all nonempty piles, pruning failed comparisons."""
    require(n<=6,'unexpected fallback')
    price=[[1 if v>>i&1 else r for v in x] for i in range(n)]
    def cost(i,p):
        return sum(price[i][j] for j in p)
    def visit(left,board,bounds):
        i=len(board)
        if i==n:
            return board if not left else None
        sizes=[len(left)] if i==n-1 else sorted(range(1,len(left)-n+i+2),key=lambda s:abs(s-3))
        for k in sizes:
            for pile in combinations(left,k):
                pay=cost(i,pile)-min(price[i][j] for j in pile)
                if k<minimum or (ceiling is not None and pay>ceiling):continue
                if any(pay>cost(i,q) or bounds[b]>cost(b,pile) for b,q in enumerate(board)):
                    continue
                tail=[j for j in left if j not in pile]
                if any(cost(b,tail)<(n-1-i)*v for b,v in enumerate(bounds+[pay])):
                    continue
                found=visit(tail,board+[list(pile)],bounds+[pay])
                if found is not None:
                    return found
        return None
    return visit(list(range(len(x))),[],[])


def bits(z):
    while z:
        i=z&-z
        yield i.bit_length()-1
        z-=i


def excess(x,group):
    """Find an internal overload using two slots per member and one shared slot."""
    home={}
    for start,v in enumerate(x):
        if not v or v&~group:
            continue
        todo=deque([start])
        seen=set()
        parent={}
        while todo:
            j=todo.popleft()
            slots=[-1]+[2*i+b for i in bits(x[j]) for b in (0,1)]
            for k in slots:
                if k in seen:continue
                seen.add(k)
                if k in home:
                    todo.append(home[k])
                    parent[home[k]]=j,k
                else:
                    while True:
                        home[k]=j
                        if j==start:break
                        j,k=parent[j]
                    todo.clear()
                    break
        if start not in home.values():
            T=sum(1<<(k//2) for k in seen if k>=0 and k%2==0)
            require(sum(bool(a) and not a&~T for a in x)>=2*T.bit_count()+2,'overload')
            return T
    return 0


def minimal_excess(n,x):
    T=(1<<n)-1
    first=True
    while True:
        for i in bits(T):
            new=excess(x,T^(1<<i))
            if new:
                T=new
                first=False
                break
        else:
            return 0 if first else T


def detached(n,x):
    # A strict group of surplus one with no outside edge is connected.
    unseen=(1<<n)-1
    while unseen:
        t=unseen&-unseen
        while True:
            old=t
            for a in x:
                if a&t:t|=a
            if old==t:break
        unseen^=t
        b=t.bit_count()
        if n-b>=len(x)-2*n and x.count(0)>=b and sum(bool(t&a) for a in x)==b+1:
            return t
    return 0


def lift_detached(x,r,board,group,keep,zero,inside,trace):
    if any(len(board[i])==1 and board[i][0] in inside for i in keep):
        trace.append('singleton lift')
        held=[board[i][0] for i in group]
        for i,j in zip(group,zero,strict=True):board[i]=[j]
        for i,j in zip(group,held,strict=True):exchange(x,r,board,i,j)
    else:
        trace.append('pair lift')
        for i,j in zip(group,zero,strict=True):board[i].append(j)


def held(n,x,r,s):
    full=(1<<n)-1
    for P in combinations(range(n),s):
        mask=sum(1<<i for i in P)
        demand=[3 if i in P else 1 for i in range(n)]
        # Extra ordinary slots are separate rows and may take any item missing P.
        singles=list(bits(full^mask))
        y=[a|sum(1<<(n+b) for b,i in enumerate(singles)
                 if not a&mask or a>>i&1) for a in x]
        trial=match(n+len(singles),y,demand+[1]*len(singles))
        if not trial:continue
        board=[row[1:] for row in trial[:n]]
        for i,row in zip(singles,trial[n:],strict=True):board[i]=row[:]
        for i in sorted(singles,key=lambda i:not x[board[i][0]]>>i&1)+list(P):
            if len(board[i])==2 or x[board[i][0]]>>i&1:
                board[i].append(trial[i][0])
            else:
                exchange(x,r,board,i,trial[i][0])
        return board
    return None


def prescribed(n,x,r,s):
    for p in range(n):
        for A in combinations([i for i in range(n) if i!=p],s-2):
            trial=match(n,x,[4 if i==p else 3 if i in A else 1 for i in range(n)])
            if not trial:continue
            empty=iter(j for j,v in enumerate(x) if not v)
            board=[q[:] if len(q)>1 else [next(empty)] for q in trial]
            for i,q in enumerate(trial):
                if len(q)==1:
                    if r>3:exchange(x,r,board,i,q[0])
                    else:board[i].append(q[0])
            return board
    return None


def triples(n,x,s,trace):
    """Enumerate the triples, using general matching for the residual pairs."""
    m=len(x)
    allitems=(1<<m)-1
    options=[]
    for a,b,c in combinations(range(m),3):
        u,v,w=x[a],x[b],x[c]
        common=u&v&w
        if common.bit_count()>s:continue
        owners=(u&v)|(u&w)|(v&w)
        if owners:options.append((common,(1<<a)|(1<<b)|(1<<c),owners))
    # A non-pure observer must see a high item in every pile.
    must=sum(1<<i for i in range(n) if sum(a>>i&1 for a in x)>m-n)
    for size in range(must.bit_count(),s+1):
        for pure in combinations(range(n),size):
            P=sum(1<<i for i in pure)
            if must&~P:continue
            compatible=[(j,k) for j,k in combinations(range(m),2) if not x[j]&x[k]&~P]
            graph=nx.Graph()
            graph.add_nodes_from(range(m))
            graph.add_edges_from(compatible)
            if len(nx.max_weight_matching(graph,maxcardinality=True))<n-s:continue
            choices=[[] for _ in range(n)]
            for common,items,who in options:
                if common&~P:continue
                for i in bits(who&~P|common):
                    choices[i].append(items)
            if any(not choices[i] for i in pure):continue
            rest=sorted((i for i in range(n) if i not in pure and choices[i]),
                        key=lambda i:len(choices[i]))
            for others in combinations(rest,s-size):
                selected=sorted(pure+others,key=lambda i:len(choices[i]))
                if not match(n,x,[3 if i in pure else 2 if i in others else 0 for i in range(n)]):
                    continue
                board=[[] for _ in range(n)]
                failed=set()
                def visit(pos,left):
                    state=tuple(sorted(x[j] for j in bits(left)))
                    if state in failed:return False
                    failed.add(state)
                    if pos==s:
                        unused=list(bits(left))
                        if any(not any(left>>j&1 for j in graph[i]) for i in unused):
                            return False
                        pairs=nx.max_weight_matching(graph.subgraph(unused),maxcardinality=True)
                        if len(pairs)!=n-s:return False
                        targets=[i for i in range(n) if i not in selected]
                        for i,row in zip(targets,sorted(sorted(e) for e in pairs),strict=True):
                            board[i]=row
                        return True
                    i=selected[pos]
                    tried=set()
                    for z in choices[i]:
                        if not z&~left:
                            shape=tuple(sorted(x[j] for j in bits(z)))
                            if shape in tried:continue
                            tried.add(shape)
                            board[i]=list(bits(z))
                            if visit(pos+1,left^z):return True
                    return False
                if visit(0,allitems):
                    trace.append(('triples',size))
                    return board
    raise ValueError('assembly failed')


def sparse(n,x,r,s,u):
    for group in combinations(range(n),u-s):
        length=4 if u==6 else min(s+2,int(r)+2)
        rest=[i for i in range(n) if i not in group]
        for extras in combinations(rest,0 if u==6 else s+2-length):
            demand=[length if i in group else 1+int(i in extras) for i in range(n)]
            alloc=match(n,x,demand)
            if not alloc:
                continue
            empty=iter(j for j,v in enumerate(x) if not v)
            board=[p[:] if i in group else [next(empty)] for i,p in enumerate(alloc)]
            for i in rest:
                if r>(3 if u==6 else s+1):
                    exchange(x,r,board,i,alloc[i][0])
                else:
                    board[i].extend(alloc[i])
            return board
    return None


def short(n,x,r):
    board=[[] for _ in range(n)]
    if len(x)<=n:
        for j in range(len(x)):board[j].append(j)
        return board
    # Hold one cheap chore for each of up to m-n owners.
    held={}
    left=set(range(len(x)))
    for i in range(n):
        if len(held)==len(x)-n:break
        j=next((j for j in sorted(left) if x[j]>>i&1),None)
        if j is not None:
            held[i]=j
            left.remove(j)
    gap=len(left)-n
    order=iter(sorted(left))
    for i in range(n):
        board[i]=[next(order)]
        if i not in held and gap:
            board[i].append(next(order))
            gap-=1
    for i,j in held.items():exchange(x,r,board,i,j)
    return board


def minimizer(n,x):
    g=nx.DiGraph()
    g.add_nodes_from(['s','t'])
    for i in range(n):g.add_edge('s',i,capacity=n+2)
    for j,v in enumerate(x):
        g.add_edge(n+j,'t',capacity=n+1)
        for i in bits(v):g.add_edge(i,n+j)
    _,(src,_)=nx.minimum_cut(g,'s','t')
    return sum(1<<i for i in range(n) if i in src)


def project(x,agents,idx):
    return [sum(1<<i for i,q in enumerate(agents) if x[j]>>q&1) for j in idx]


def put(board,agents,idx,solution):
    for i,pile in zip(agents,solution,strict=True):
        board[i]=[idx[j] for j in pile]


def bounded(n,x,r,trace):
    frames=[]
    while True:
        s=len(x)-2*n
        u=len(x)-x.count(0)-n
        require(u>=s+1 and n>=s and not minimizer(n,x),'strict')
        T=detached(n,x) if (s==3 and u>=5) or (s==4 and u>=7) else 0
        if not T:break
        group=list(bits(T))
        keep=[i for i in range(n) if i not in group]
        inside=[j for j,v in enumerate(x) if v&T]
        zero=[j for j,v in enumerate(x) if not v][:len(group)]
        board=match(n,x,[int(i in group) for i in range(n)])
        taken=set(zero+[j for q in board for j in q])
        idx=[j for j in range(len(x)) if j not in taken]
        frames.append((n,x,board,group,keep,zero,inside,idx))
        n,x=len(keep),project(x,keep,idx)
    if u>=2*s:
        name,board='held',held(n,x,r,s)
    elif u==2*s-1:
        name,board='prescribed',prescribed(n,x,r,s)
    else:
        name,board='long',sparse(n,x,r,s,u)
    if board:trace.append((name,s,u))
    else:board=triples(n,x,s,trace)
    while True:
        require(valid(n,x,r,board),'bounded EFX')
        for i,q in enumerate(board):
            val=[1 if x[j]>>i&1 else r for j in q]
            require(sum(val)-min(val)<=r+1,'deletion')
        if not frames:return board
        n,x,parent,group,keep,zero,inside,idx=frames.pop()
        put(parent,keep,idx,board)
        lift_detached(x,r,parent,group,keep,zero,inside,trace)
        board=parent


def remove_step(n,x,r,T,trace):
    """Either return ('done', board) or ('step', board, agents, idx, next_n, next_x)."""
    group=list(bits(T))
    keep=[i for i in range(n) if i not in group]
    c,k=len(group),len(keep)
    s=len(x)-2*n
    inside=[j for j,v in enumerate(x) if v and not v&~T]
    outer=[j for j,v in enumerate(x) if v&T and v&~T]
    trace.append(('remove',c,k))
    if k==1 and s==4 and len(inside)==2*c+2 and not outer:
        board=[[] for _ in range(n)]
        rest=[j for j in range(len(x)) if j not in inside]
        rest.sort(key=lambda j:not x[j])
        board[keep[0]]=rest[:2]
        idx=inside+rest[2:]
        return ('step',board,group,idx,c,project(x,group,idx))
    # Try internal extras and then one or two shared extras at distinct owners.
    for shared_count in range(1 if k>=s else 3):
        for shared in combinations(outer,shared_count):
            for owners in product(*(bits(x[j]&T) for j in shared)):
                if len(set(owners))!=len(owners):continue
                for t in range(1 if k>=s else min(s-shared_count,3,len(inside)-2*c)+1):
                    for extra in combinations([i for i in group if i not in owners],t):
                        demand=[2*int(i in group)+int(i in extra) for i in range(n)]
                        found=match(n,[x[j] for j in inside],demand)
                        if not found:continue
                        board=[[inside[j] for j in q] for q in found]
                        for i,j in zip(owners,shared):board[i].append(j)
                        used={j for q in board for j in q}
                        idx=[j for j in range(len(x)) if j not in used]
                        y=project(x,keep,idx)
                        if k>=4:
                            return ('step',board,keep,idx,k,y)
                        tail=small(k,y,r,1+int(bool(shared or t)),2*r)
                        if tail:
                            put(board,keep,idx,tail)
                            return ('done',board)
                        break
    require(n<=6,'exception outside finite range')
    trace.append('finite search')
    return ('done',small(n,x,r))


def solve(n,x,r,trace):
    frames=[]
    while True:
        s=len(x)-2*n
        if s<=0:
            trace.append('short')
            board=short(n,x,r)
            break
        if r<=2:
            trace.append('picking')
            board=[[] for _ in range(n)]
            remaining=list(range(len(x)))
            for i in list(range(s))+list(range(n))*2:
                j=min(remaining,key=lambda a:not x[a]>>i&1)
                board[i].append(j)
                remaining.remove(j)
            break
        if n==4:
            trace.append('four')
            board=small(n,x,r)
            break
        if x.count(0)>=n:
            trace.append('round')
            zero=[j for j,v in enumerate(x) if not v][:n]
            idx=[j for j in range(len(x)) if j not in zero]
            tail=short(n,[x[j] for j in idx],r)
            board=[[idx[j] for j in q]+[z] for q,z in zip(tail,zero,strict=True)]
            break
        T=0
        for i in range(n):
            if x.count(1<<i)>=2:
                T=1<<i
                break
        if not T:
            T=minimal_excess(n,x)
        if not T:
            for c in (2,3):
                for group in combinations(range(n),c):
                    C=sum(1<<i for i in group)
                    if sum(bool(v) and not v&~C for v in x)>=2*c:
                        T=C
                        break
                if T:break
        if T:
            res=remove_step(n,x,r,T,trace)
            if res[0]=='done':
                board=res[1]
                break
            _,parent,agents,idx,n,x=res
            frames.append((parent,agents,idx))
            continue
        S=minimizer(n,x)
        if not S:
            board=bounded(n,x,r,trace)
            break
        group=list(bits(S))
        keep=[i for i in range(n) if i not in group]
        inside=[j for j,v in enumerate(x) if v&S]
        trace.append(('deficiency',len(group),len(group)-len(inside)))
        taken=match(len(inside),[sum(1<<a for a,j in enumerate(inside) if x[j]>>i&1) for i in group],[1]*len(inside))
        board=[[] for _ in range(n)]
        for j,q in zip(inside,taken,strict=True):board[group[q[0]]].append(j)
        empty=iter(j for j,v in enumerate(x) if not v)
        for i in group:
            while len(board[i])<2:board[i].append(next(empty))
        used={j for q in board for j in q}
        idx=[j for j in range(len(x)) if j not in used]
        put(board,keep,idx,bounded(len(keep),project(x,keep,idx),r,trace))
        break
    while frames:
        parent,agents,idx=frames.pop()
        put(parent,agents,idx,board)
        board=parent
    return board


def allocate(n,masks,ratio,*,trace=None):
    """Return piles of original zero-based chore indices, using exact prices."""
    require(type(n) is int and n>=4,'population')
    x=list(masks)
    require(len(x)<=2*n+4 and all(type(v) is int and 0<=v<1<<n for v in x),'masks')
    require(type(ratio) in (int,str,Fraction),'exact ratio')
    r=Fraction(ratio)
    require(r>=1,'price')
    board=solve(n,x,r,trace if trace is not None else [])
    require(valid(n,x,r,board),'EFX')
    return board
