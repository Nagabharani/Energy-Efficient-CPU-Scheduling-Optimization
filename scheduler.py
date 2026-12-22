"""Deterministic discrete-event homogeneous multicore CPU simulator."""
from dataclasses import dataclass
import random, math
from collections import deque
@dataclass(frozen=True)
class Job:
    pid: str
    arrival: float
    burst: float
    deadline: float
@dataclass(frozen=True)
class Config:
    cores: int = 4
    frequencies: tuple = (0.6, 0.8, 1.0)
    idle_power: float = 4.0
    static_power: float = 10.0
    dynamic_power: float = 40.0
    quantum: float = 2.0

def workload(n=24, seed=42, kind='mixed', load=1.0):
    r=random.Random(seed); t=0; jobs=[]
    for i in range(n):
        t+=r.expovariate(load)
        b={'short':lambda:r.uniform(1,4),'long':lambda:r.uniform(8,20),'mixed':lambda:r.uniform(1,5) if r.random()<.7 else r.uniform(10,25)}[kind]()
        jobs.append(Job(f'P{i+1}',round(t,4),round(b,4),round(t+b*r.uniform(1.3,3.5),4)))
    return jobs

def simulate(jobs, cfg=Config(), policy='FCFS', genome=None):
    if not jobs or cfg.cores<1 or cfg.quantum<=0 or any(not all(math.isfinite(v) for v in (j.burst,j.arrival,j.deadline)) or j.burst<=0 or j.arrival<0 or j.deadline<j.arrival for j in jobs): raise ValueError('Invalid workload or configuration')
    if len({j.pid for j in jobs})!=len(jobs): raise ValueError('Duplicate process IDs')
    n=len(jobs); order=sorted(range(n),key=lambda i:(jobs[i].arrival,i)); cursor=0; ready=deque(); running={}; rem=[j.burst for j in jobs]; first=[None]*n; finish=[0.]*n; service=[0.]*n; segments=[]; t=0.; done=0; active_energy=0.; busy=0.
    while done<n:
        while cursor<n and jobs[order[cursor]].arrival<=t+1e-9:
            ready.append(order[cursor]); cursor+=1
        for c in sorted(list(running)):
            i,end,f=running[c]
            if end<=t+1e-9:
                del running[c]
                if rem[i]<=1e-8: finish[i]=t; done+=1
                else: ready.append(i)
        for c in range(cfg.cores):
            if c in running or not ready: continue
            key={'FCFS':lambda i:(jobs[i].arrival,i),'SJF':lambda i:(jobs[i].burst,i),'EDF':lambda i:(jobs[i].deadline,i),'NSGA-II':lambda i:(genome[0][i],i),'DVFS-EDF':lambda i:(jobs[i].deadline,i)}
            if policy=='RR': i=ready.popleft()
            else: i=min(ready,key=key[policy]); ready.remove(i)
            f=cfg.frequencies[genome[1][i]] if policy=='NSGA-II' else (min(cfg.frequencies) if policy=='DVFS-EDF' else 1.)
            duration=rem[i]/f
            if policy=='RR': duration=min(duration,cfg.quantum)
            if first[i] is None: first[i]=t
            rem[i]=max(0.,rem[i]-duration*f); service[i]+=duration; busy+=duration
            e=duration*(cfg.static_power+cfg.dynamic_power*f**3); active_energy+=e
            segments.append(dict(pid=jobs[i].pid,core=c,start=t,end=t+duration,frequency=f,energy=e)); running[c]=(i,t+duration,f)
        if done==n: break
        events=[v[1] for v in running.values()]
        if cursor<n: events.append(jobs[order[cursor]].arrival)
        t=min(events)
    rows=[dict(pid=j.pid,arrival=j.arrival,burst=j.burst,deadline=j.deadline,completion=finish[i],turnaround=finish[i]-j.arrival,waiting=max(0.,finish[i]-j.arrival-service[i]),response=first[i]-j.arrival,tardiness=max(0.,finish[i]-j.deadline)) for i,j in enumerate(jobs)]
    energy=active_energy+max(0.,cfg.cores*t-busy)*cfg.idle_power
    metrics=dict(energy=energy,turnaround=sum(x['turnaround'] for x in rows)/n,waiting=sum(x['waiting'] for x in rows)/n,response=sum(x['response'] for x in rows)/n,miss_rate=sum(x['tardiness']>1e-8 for x in rows)/n,tardiness=sum(x['tardiness'] for x in rows)/n,makespan=t,utilization=busy/(cfg.cores*t),throughput=n/t,edp=energy*t)
    return metrics,rows,segments
