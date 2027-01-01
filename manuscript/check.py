"""Finite examples for standard-example substitutions. Run with python3 check.py."""
if not __debug__:
    raise RuntimeError("Run Python with assertions enabled.")

from itertools import product, combinations

def chart(n,i,j):
    d=[x for x in range(n) if x not in (i,j)]
    e=[x+n for x in d]
    u=d+[j,i+n,i]+e+[j+n]
    v=d+[i,j+n,j]+e[::-1]+[i+n]
    return [(u.index(x),v.index(x)) for x in range(2*n)]

def dominates(a,b):
    return a[0]<=b[0] and a[1]<=b[1]

def letter(n,x,y):
    return x==y or x<n<=y and x!=y-n

def leq(x,y):
    return next((letter(3,i,j) for i,j in zip(x,y) if i!=j),True)

count=0
for n in range(3,13):
    for i,j in combinations(range(n),2):
        c=chart(n,i,j)
        assert len(set(c))==2*n
        for x in [i,j]+list(range(n,2*n)):
            assert all(dominates(c[x],c[y])==letter(n,x,y) for y in range(2*n))
        count+=1
print('letter maps',count)
count=0
for n in range(3,8):
    for t in product(range(1,6),repeat=n):
        k=max(max(t),(sum(t)+1)//2)
        columns=[[] for _ in range(k)]
        for p,a in enumerate(x for x,v in enumerate(t) for _ in range(v)):
            columns[p%k].append(a)
        assert all(len(set(c))==len(c)<=2 for c in columns)
        count+=1
print('demand vectors',count)
maps=[{():(0,0)}]
for m in range(1,4):
    t=len(maps)
    k=(3*t+1)//2
    order=6**(m-1)
    columns=[{} for _ in range(k)]
    for p in range(3*t):
        columns[p%k][p//t]=p%t
    result=[]
    for h,assign in enumerate(columns):
        a,b=(list(assign)+[i for i in range(3) if i not in assign])[:2]
        f={}
        for x,(u,v) in enumerate(chart(3,a,b)):
            g=maps[assign.get(x,h%t)]
            for suffix,(s,r) in g.items():
                f[(x,)+suffix]=(u*order+s,v*order+r)
        assert len(f)==len(set(f.values()))==6**m
        result.append(f)
    maps=result
    words=list(product(range(6),repeat=m))
    tight=[{x for x in words if all(leq(x,y)==dominates(f[x],f[y]) for y in words)} for f in maps]
    assert set.union(*tight)==set(words)
    print(m,k,[len(s) for s in tight],len(words))
    assert all(len(s)==5**m for s in tight)


def rows(n, chosen, d):
    orders = []
    other = [n+j for j in range(n) if j not in chosen]
    for c,i in enumerate(chosen):
        row = [j for j in range(n) if j != i] + [n+i,i]
        row += other[::-1] if c == 1 else other
        row += [n+j for j in chosen if j != i]
        assert sorted(row) == list(range(2*n))
        orders.append(row)
    return orders + orders[:1]*(d-len(orders))


count = 0
for n in range(3,9):
    for d in range(2,n+2):
        for chosen in combinations(range(n),min(d,n)):
            orders = rows(n,chosen,d)
            tight = {x for x in range(2*n) if all(
                all(row.index(x)<=row.index(y) for row in orders)==letter(n,x,y)
                for y in range(2*n))}
            assert tight == set(chosen) | set(range(n,2*n))
            count += 1
print('rank constructions',count)


parts = [[[()], [()]], [[], []]]
for depth in range(1,4):
    new = []
    for color,chosen in enumerate([(0,1),(2,0)]):
        part = []
        for j,row in enumerate(rows(3,chosen,2)):
            order = []
            for x in reversed(row):
                if x>=3:
                    order.extend((x-3,)+s for s in parts[color][j])
                elif (x==2)==bool(color):
                    order.append((x+3,))
            part.append(order)
        a,b = [{x:i for i,x in enumerate(line)} for line in part]
        assert set(a)==set(b) and len(a)==len(part[0])==len(part[1])
        assert all((a[x]<=a[y] and b[x]<=b[y])==leq(x,y) for x in a for y in a)
        new.append(part)
    parts = new
    red,blue = (set(part[0]) for part in parts)
    universe = set(product(range(3),repeat=depth))
    for level in range(depth):
        universe.update(s+(b,) for s in product(range(3),repeat=level) for b in range(3,6))
    assert not red & blue and red | blue == universe
    print('depth, red, blue',depth,len(red),len(blue))


def lower_only_atlases():
    """Replace the lower letters and keep the upper letters as singletons."""
    maps = [{(): (0, 0)}]
    for m in range(1, 4):
        t = len(maps)
        k = (3*t + 1)//2
        columns = [{} for _ in range(k)]
        for pos in range(3*t):
            columns[pos % k][pos // t] = pos % t
        new = []
        for col in columns:
            selected = (list(col) + [i for i in range(3) if i not in col])[:2]
            lines = rows(3, selected, 2)
            ranks = []
            for j, row in enumerate(lines):
                order = []
                for x in row:
                    if x >= 3:
                        order.append((x,))
                    else:
                        block = maps[col.get(x, 0)]
                        for w in sorted(block, key=lambda w: block[w][j]):
                            order.append((x,) + w)
                ranks.append({w: i for i, w in enumerate(order)})
            new.append({w: (ranks[0][w], ranks[1][w]) for w in ranks[0]})
        maps = new
        words = set(product(range(3), repeat=m))
        for level in range(m):
            words.update(s+(b,) for s in product(range(3), repeat=level) for b in range(3,6))
        for f in maps:
            assert set(f) == words and len(set(f.values())) == len(words)
        for x in words:
            assert any(all(leq(x, y) == dominates(f[x], f[y]) for y in words)
                       for f in maps)
        print("lower substitution, depth, size, maps", m, len(words), len(maps))


def partition_test(n, q, k):
    """Try all upper colourings with k colours and q required per lower copy.

    A monochromatic triple upstairs requires a missing matching lower
    colour. If every lower copy uses all k colours this rules out the
    triple. Otherwise one can omit each upper colour in its matching copy.
    For a positive test also build and check a pair of realizing rows for
    the occupied letters of every colour.
    """
    if k < q:
        return False
    for upper in product(range(k), repeat=n):
        low = [set(([i for i in range(k) if i != u] + [u])[:q]) for u in upper]
        groups = []
        for color in range(k):
            a = {i for i in range(n) if color in low[i]}
            b = {i for i in range(n) if color == upper[i]}
            if len(a & b) > 2:
                break
            groups.append((a, b))
        if len(groups) != k:
            continue
        for a, b in groups:
            points = a | {n+i for i in b}
            if not (a & b):
                # Every occupied lower precedes every occupied upper.
                orders = [sorted(a, reverse=r) + sorted(points-a, reverse=r)
                          for r in (False, True)]
            else:
                assert q == k and len(b) <= 2
                chosen = (sorted(b) + sorted(set(range(n)) - b))[:2]
                orders = [[(x+n) % (2*n) for x in reversed(row)
                           if (x+n) % (2*n) in points] for row in rows(n, chosen, 2)]
            assert all(len(row) == len(points) and set(row) == points for row in orders)
            for x, y in product(points, repeat=2):
                assert all(row.index(x) <= row.index(y) for row in orders) == letter(n,x,y)
        return True
    return False


lower_only_atlases()
for n in range(3, 9):
    q = 1
    values = []
    for depth in range(1, 6):
        q = next(k for k in range(1, n+1) if partition_test(n, q, k))
        assert q == min(depth+1, (n+1)//2)
        values.append(q)
    print("lower substitution, n, partition thicknesses", n, values)
