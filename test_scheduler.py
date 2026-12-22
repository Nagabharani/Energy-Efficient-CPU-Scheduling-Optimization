import unittest
from scheduler import *
from optimize import *
class Tests(unittest.TestCase):
    def test_single(self):
        m,r,s=simulate([Job('A',0,2,3)],Config(cores=1));self.assertAlmostEqual(m['energy'],100);self.assertEqual(r[0]['completion'],2)
    def test_idle(self):
        m,_,_=simulate([Job('A',2,2,9)],Config(cores=2));self.assertAlmostEqual(m['energy'],124)
    def test_invariants(self):
        jobs=workload(20);cfg=Config()
        for a in ['FCFS','SJF','EDF','RR','DVFS-EDF']:
            m,r,s=simulate(jobs,cfg,a)
            for j in jobs:
                self.assertAlmostEqual(sum((x['end']-x['start'])*x['frequency'] for x in s if x['pid']==j.pid),j.burst)
            for c in range(cfg.cores):
                z=[x for x in s if x['core']==c];self.assertTrue(all(a['end']<=b['start']+1e-8 for a,b in zip(z,z[1:])))
            self.assertTrue(0<=m['utilization']<=1+1e-8)
    def test_pareto(self):
        jobs=workload(10);a,h=optimize(jobs,Config(),12,5,2);b,_=optimize(jobs,Config(),12,5,2);self.assertEqual(a,b);self.assertFalse(any(dominates(x[1],y[1]) for x in a for y in a))
    def test_sort(self):
        self.assertEqual(fronts([(None,(1,1,1)),(None,(2,2,2)),(None,(0,3,1))]),[[0,2],[1]])
if __name__=='__main__':unittest.main()
