import argparse,csv,json,statistics,platform,time
from scipy.stats import t as student_t
from pathlib import Path
from dataclasses import asdict
from scheduler import Config,workload,simulate
from optimize import optimize,compromise
BASELINES=['FCFS','SJF','EDF','RR','DVFS-EDF']
def write_csv(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(out='results',repeats=5,n=24,population=32,generations=25):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);rows=[];points=[];history=[];cfg=Config()
    for kind in ['short','mixed','long']:
        for load in [.5,1.5]:
            for seed in range(repeats):
                jobs=workload(n,seed,kind,load); context=dict(workload=kind,load=load,seed=seed)
                for alg in BASELINES:
                    start=time.perf_counter();m=simulate(jobs,cfg,alg)[0];rows.append(dict(**context,algorithm=alg,**m,runtime_s=time.perf_counter()-start))
                start=time.perf_counter();front,h=optimize(jobs,cfg,population,generations,seed);g,_=compromise(front);m=simulate(jobs,cfg,'NSGA-II',g)[0];rows.append(dict(**context,algorithm='NSGA-II',**m,runtime_s=time.perf_counter()-start))
                points.extend(dict(**context,energy=o[0],turnaround=o[1],miss_rate=o[2]) for _,o in front);history.extend(dict(**context,**x) for x in h)
    write_csv(out/'runs.csv',rows);write_csv(out/'pareto.csv',points);write_csv(out/'convergence.csv',history)
    summary=[]
    for kind in ['short','mixed','long']:
        for load in [.5,1.5]:
            for alg in BASELINES+['NSGA-II']:
                group=[r for r in rows if (r['workload'],r['load'],r['algorithm'])==(kind,load,alg)]
                for metric in ['energy','turnaround','miss_rate','edp','runtime_s']:
                    v=[r[metric] for r in group];sd=statistics.stdev(v) if len(v)>1 else 0; mean=statistics.mean(v); tcrit=student_t.ppf(.975,len(v)-1) if len(v)>1 else 0; half=tcrit*sd/len(v)**.5 if len(v)>1 else None
                    summary.append(dict(workload=kind,load=load,algorithm=alg,metric=metric,n=len(v),mean=mean,sd=sd,ci95_low=mean-half if half is not None else '',ci95_high=mean+half if half is not None else ''))
    write_csv(out/'summary.csv',summary)
    (out/'metadata.json').write_text(json.dumps(dict(config=asdict(cfg),repeats=repeats,jobs=n,population=population,generations=generations,python=platform.python_version(),seeds=list(range(repeats))),indent=2))
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results');p.add_argument('--repeats',type=int,default=5);p.add_argument('--jobs',type=int,default=24);p.add_argument('--population',type=int,default=32);p.add_argument('--generations',type=int,default=25);a=p.parse_args();run(a.out,a.repeats,a.jobs,a.population,a.generations)
