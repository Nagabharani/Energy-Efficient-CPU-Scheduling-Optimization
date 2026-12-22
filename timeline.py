"""Exact piecewise-constant telemetry from simulated execution segments."""
import pandas as pd

def telemetry(result, cfg):
    metrics, jobs, segments = result
    events = {0., metrics['makespan']}
    for s in segments: events.update((s['start'],s['end']))
    times=sorted(events); rows=[]; energy=0.; previous=0.; power=0.
    for t in times:
        energy+=(t-previous)*power
        active=[s for s in segments if s['start']<=t<s['end']]
        power=sum(cfg.static_power+cfg.dynamic_power*s['frequency']**3 for s in active)+(cfg.cores-len(active))*cfg.idle_power
        if t==times[-1]: power=0.
        rows.append(dict(time=t,energy=energy,power=power,utilization=100*len(active)/cfg.cores,frequency=sum(s['frequency'] for s in active)/len(active) if active else 0.,completed=sum(j['completion']<=t for j in jobs)))
        previous=t
    return pd.DataFrame(rows)
