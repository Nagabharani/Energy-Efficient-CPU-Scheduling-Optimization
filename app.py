import streamlit as st
import pandas as pd
import plotly.express as px
from scheduler import Job,Config,workload,simulate
from optimize import optimize,compromise
from benchmark import BASELINES
from timeline import telemetry
from pathlib import Path
st.set_page_config(page_title='Energy Efficient CPU Scheduling',layout='wide')
st.title('Energy Efficient CPU Scheduling')
st.caption('Synthetic workloads and simulated power — not hardware measurements')
with st.sidebar:
    cores=st.slider('CPU cores',1,16,4); n=st.slider('Jobs',4,100,24); seed=st.number_input('Random seed',0,999999,42); kind=st.selectbox('Workload',['mixed','short','long']); load=st.slider('Arrival rate',.1,3.,1.); pop=st.slider('Population',12,100,32); gens=st.slider('Generations',5,100,25); quantum=st.slider('RR quantum',.5,10.,2.); idle=st.slider('Idle power per core (W)',0.,15.,4.); static=st.slider('Static active power (W)',1.,30.,10.); dynamic=st.slider('Dynamic power at full frequency (W)',10.,100.,40.)
    upload=st.file_uploader('Optional workload CSV',type='csv')
    run=st.button('Run experiment',type='primary')
if run or 'experiment' not in st.session_state:
    try:
        jobs=workload(n,seed,kind,load) if upload is None else [Job(str(r.pid),float(r.arrival),float(r.burst),float(r.deadline)) for r in pd.read_csv(upload).itertuples()]
        cfg=Config(cores=cores,quantum=quantum,idle_power=idle,static_power=static,dynamic_power=dynamic)
        with st.spinner('Running evolutionary search...'):
            front,h=optimize(jobs,cfg,pop,gens,seed); base={a:simulate(jobs,cfg,a) for a in BASELINES}
        st.session_state.experiment=(jobs,cfg,front,h,base)
    except Exception as e: st.error(str(e));st.stop()
jobs,cfg,front,h,base=st.session_state.experiment
st.caption(f'Last executed experiment: {len(jobs)} jobs, {cfg.cores} cores. Click Run experiment to apply sidebar changes.')
a,b,c=st.columns(3); weights=(a.slider('Energy preference',0,10,5),b.slider('Latency preference',0,10,5),c.slider('Deadline preference',0,10,5))
g,_=compromise(front,weights); results={**base,'NSGA-II':simulate(jobs,cfg,'NSGA-II',g)}
df=pd.DataFrame([dict(algorithm=a,**v[0]) for a,v in results.items()]); m=results['NSGA-II'][0]; a,b,c=st.columns(3);a.metric('Estimated energy',f"{m['energy']:.2f} J",f"{(m['energy']/base['FCFS'][0]['energy']-1)*100:.1f}% vs FCFS",delta_color='inverse');b.metric('Mean turnaround',f"{m['turnaround']:.2f} s");c.metric('Deadline misses',f"{m['miss_rate']:.1%}")
tabs=st.tabs(['Comparison','Pareto frontier','Gantt schedule','Convergence','Raw data','Time-series analytics','Research benchmarks'])
with tabs[0]:
    st.dataframe(df); st.caption('Algorithm totals are tabulated; time-series comparisons appear in Time-series analytics.')
with tabs[1]:
    p=pd.DataFrame([dict(energy=o[0],turnaround=o[1],miss_rate=o[2]) for _,o in front]);st.plotly_chart(px.scatter(p,x='energy',y='turnaround',color='miss_rate',hover_data=['miss_rate']),use_container_width=True);st.dataframe(p);st.download_button('Export Pareto CSV',p.to_csv(index=False),'pareto.csv')
with tabs[2]:
    alg=st.selectbox('Schedule',list(results));s=pd.DataFrame(results[alg][2]);s['duration']=s.end-s.start;s['core']=s.core.astype(str);fig=px.bar(s,x='duration',y='core',base='start',color='pid',orientation='h',hover_data=['frequency','energy','start','end']);fig.update_layout(barmode='overlay',xaxis_title='Simulation time (s)');st.plotly_chart(fig,use_container_width=True);st.dataframe(pd.DataFrame(results[alg][1]))
with tabs[3]:
    hist=pd.DataFrame(h);objective=st.selectbox('Objective',['min_energy','min_turnaround','min_miss_rate']);st.line_chart(hist,x='generation',y=objective)
with tabs[4]:
    st.dataframe(pd.DataFrame([vars(j) for j in jobs]));st.download_button('Export metrics CSV',df.to_csv(index=False),'metrics.csv');st.download_button('Export metrics JSON',df.to_json(orient='records',indent=2),'metrics.json');st.download_button('Export workload',pd.DataFrame([vars(j) for j in jobs]).to_csv(index=False),'workload.csv')

with tabs[5]:
    st.subheader('Energy and performance over simulation time')
    selected=st.multiselect('Algorithms to compare',list(results),default=['FCFS','NSGA-II'])
    style=st.radio('Graph style',['Area','Line'],horizontal=True)
    if selected:
        traces=pd.concat([telemetry(results[a],cfg).assign(algorithm=a) for a in selected],ignore_index=True)
        for metric,label in [('energy','Cumulative energy (J)'),('power','Instantaneous power (W)'),('utilization','CPU utilization (%)'),('frequency','Mean active-core normalized frequency'),('completed','Completed processes')]:
            fig=px.line(traces,x='time',y=metric,color='algorithm',line_shape='linear' if metric=='energy' else 'hv',labels={'time':'Simulation time (s)',metric:label},title=label)
            if style=='Area' and metric in ('energy','power','utilization'):
                fig.update_traces(fill='tozeroy',opacity=.55)
            st.plotly_chart(fig,use_container_width=True)
        st.caption('Area traces overlap, not stack. Each algorithm ends at its own makespan. Frequency is zero when all cores are idle.')
        st.download_button('Export time-series CSV',traces.to_csv(index=False),'telemetry.csv')
with tabs[6]:
    st.subheader('Saved reproducible benchmark results')
    path=Path(__file__).parent/'results'/'summary.csv'
    if path.exists():
        summary=pd.read_csv(path)
        workload_name=st.selectbox('Benchmark workload',sorted(summary.workload.unique()))
        benchmark_metric=st.selectbox('Benchmark metric',sorted(summary.metric.unique()))
        q=summary[(summary.workload==workload_name)&(summary.metric==benchmark_metric)].sort_values('load').copy()
        q['upper']=q.ci95_high-q['mean'];q['lower']=q['mean']-q.ci95_low
        st.plotly_chart(px.line(q,x='load',y='mean',color='algorithm',markers=True,error_y='upper',error_y_minus='lower',title='Mean and 95% confidence intervals'),use_container_width=True)
        st.caption('Saved pilot experiments; independent of current sidebar settings. Lines connect tested arrival rates.')
