from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
p=Path('results');d=pd.read_csv(p/'runs.csv');s=pd.read_csv(p/'pareto.csv');h=pd.read_csv(p/'convergence.csv')
for metric in ['energy','turnaround','miss_rate','edp']:
    fig,ax=plt.subplots(figsize=(10,5));d.groupby(['workload','algorithm'])[metric].mean().unstack().plot.bar(ax=ax);ax.set_ylabel(metric);ax.set_title('Mean across both loads and five seeds');fig.tight_layout();fig.savefig(p/f'{metric}.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots();q=s[(s.workload=='mixed')&(s.load==1.5)&(s.seed==0)];im=ax.scatter(q.energy,q.turnaround,c=q.miss_rate);fig.colorbar(im,label='Deadline miss fraction');ax.set(xlabel='Energy (J)',ylabel='Mean turnaround (s)',title='Approximate Pareto front: mixed, load 1.5, seed 0');fig.tight_layout();fig.savefig(p/'pareto.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots();h.groupby('generation').min_energy.mean().plot(ax=ax);ax.set(ylabel='Mean best energy (J)',title='Convergence across experiments');fig.tight_layout();fig.savefig(p/'convergence.png',dpi=180);plt.close(fig)
