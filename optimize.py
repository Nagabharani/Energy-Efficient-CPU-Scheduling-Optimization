"""NSGA-II: elitist sorting, crowding, tournament, crossover and mutation."""
import random
from scheduler import simulate
OBJECTIVES=('energy','turnaround','miss_rate')
def dominates(a,b): return all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b))
def fronts(pop):
    count=[0]*len(pop); edges=[[] for _ in pop]; out=[]
    for i,a in enumerate(pop):
        for j in range(i+1,len(pop)):
            b=pop[j]
            if dominates(a[1],b[1]): edges[i].append(j); count[j]+=1
            elif dominates(b[1],a[1]): edges[j].append(i); count[i]+=1
    current=[i for i,c in enumerate(count) if c==0]
    while current:
        out.append(current); nxt=[]
        for i in current:
            for j in edges[i]:
                count[j]-=1
                if count[j]==0:nxt.append(j)
        current=nxt
    return out

def crowd(pop,front):
    d={i:0. for i in front}
    for k in range(3):
        s=sorted(front,key=lambda i:pop[i][1][k]); lo=pop[s[0]][1][k]; hi=pop[s[-1]][1][k]
        if hi==lo: continue
        d[s[0]]=d[s[-1]]=float('inf')
        for a,b,c in zip(s,s[1:],s[2:]): d[b]+=(pop[c][1][k]-pop[a][1][k])/(hi-lo)
    return d

def optimize(jobs,cfg,population=40,generations=40,seed=42):
    if population<4 or generations<1: raise ValueError('Population >= 4 and generations >= 1 required')
    r=random.Random(seed); n=len(jobs); k=len(cfg.frequencies); cache={}
    def evaluate(g):
        if g not in cache:
            m=simulate(jobs,cfg,'NSGA-II',g)[0]; cache[g]=tuple(m[x] for x in OBJECTIVES)
        return g,cache[g]
    def random_g():return tuple(r.random() for _ in jobs),tuple(r.randrange(k) for _ in jobs)
    seeds=[(tuple(j.deadline for j in jobs),(f,)*n) for f in range(k)]
    pop=[evaluate(g) for g in (seeds+[random_g() for _ in range(population)])[:population]]; history=[]
    for gen in range(generations):
        rank={}; distance={}
        for level,front in enumerate(fronts(pop)):
            rank.update({i:level for i in front}); distance.update(crowd(pop,front))
        def parent():
            a,b=r.sample(range(len(pop)),2); return pop[min((a,b),key=lambda i:(rank[i],-distance[i]))][0]
        children=[]
        for _ in range(population):
            a,b=parent(),parent(); p=[]; f=[]
            for i in range(n):
                p.append(r.random() if r.random()<1/n else r.choice((a[0][i],b[0][i])))
                f.append(r.randrange(k) if r.random()<1/n else r.choice((a[1][i],b[1][i])))
            children.append(evaluate((tuple(p),tuple(f))))
        pool=pop+children; pop=[]
        for front in fronts(pool):
            d=crowd(pool,front); pop.extend(pool[i] for i in sorted(front,key=lambda i:-d[i])[:population-len(pop)])
            if len(pop)==population:break
        history.append(dict(generation=gen+1,**{f'min_{x}':min(p[1][i] for p in pop) for i,x in enumerate(OBJECTIVES)},evaluations=len(cache)))
    pareto=[]; seen=set()
    for i in fronts(pop)[0]:
        g,o=pop[i]
        if o not in seen:pareto.append((g,o));seen.add(o)
    return sorted(pareto,key=lambda x:x[1]),history

def compromise(front,weights=(1,1,1)):
    lo=[min(p[1][i] for p in front) for i in range(3)]; hi=[max(p[1][i] for p in front) for i in range(3)]
    return min(front,key=lambda p:sum(weights[i]*((p[1][i]-lo[i])/(hi[i]-lo[i]) if hi[i]>lo[i] else 0) for i in range(3)))
