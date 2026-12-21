"""Offline only. Run python compare.py --demo OR python compare.py run.csv
SI units. CSV: t_s,wheel_mps,ref_mps (optional),valid (optional: 0 or 1).
Reference must be independent, time-aligned ground speed, not the wheel itself.
"""
import csv, math, random, argparse
from pathlib import Path

def demo(clean):
    rng = random.Random(16207)
    for i in range(1201):
        t=i/100
        truth=max(0.0,min((t-1)*2,4.0,(10-t)*2))
        obs=truth+rng.gauss(0,0.12)
        if not clean:
            if i in (150,245,440,790,903): obs+=4
            if 530<=i<550: obs+=1.5
        yield dict(t_s=t,wheel_mps=obs,ref_mps=truth,valid=int(not 670<=i<675))

def run(data, dest, a):
    names=['raw','ema','kf','robust']
    states={k:None for k in names[2:]}
    last=last_ok=None
    errs={n:[] for n in names}
    ema=None
    usable=0
    count=0
    with dest.open('x',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f)
        out.writerow(['t_s','ref_mps','valid']+names)
        for row in data:
            count+=1
            t=float(row['t_s'])
            if not math.isfinite(t) or (last is not None and t<=last):
                raise ValueError('timestamps must be finite and strictly increasing')
            last=t
            ref=row.get('ref_mps','')
            if ref not in (None,''):
                ref=float(ref)
                if not math.isfinite(ref): raise ValueError('invalid reference')
            else: ref=None
            if str(row.get('valid','1'))!='1' or row['wheel_mps'] in (None,''):
                out.writerow([t,ref,0]+['']*4)
                continue
            z=float(row['wheel_mps'])
            if not math.isfinite(z): raise ValueError('invalid wheel speed')
            usable+=1
            dt=None if last_ok is None else t-last_ok
            last_ok=t
            R=a.sigma**2
            reset=dt is None or dt>a.reset
            ema=z if reset else ema+(1-math.exp(-dt/a.tau))*(z-ema)
            for key in states:
                if reset:
                    states[key]=(z,R)
                    continue
                x,p=states[key]
                p+=a.q*dt
                e=z-x
                # Scalar random walk. IMQ-like robust weight with fixed scale.
                r=R if key=='kf' else R*(1+(e/a.c)**2)
                gain=p/(p+r)
                states[key]=(x+gain*e,(1-gain)*p)
            values=[z,ema,states['kf'][0],states['robust'][0]]
            out.writerow([t,ref,1]+values)
            if ref is not None:
                for key,v in zip(names,values): errs[key].append(abs(v-ref))
    if not usable: raise ValueError('no valid measurements')
    print(dest, 'valid',usable,'/',count,'paired',len(errs['raw']))
    if not errs['raw']: print('No reference: no accuracy ranking.'); return
    print('method   MAE   RMSE   P95abs   MaxAbs (m/s)')
    for k,es in errs.items():
        n=len(es)
        print('%-7s %.4f %.4f %.4f %.4f'%(k,sum(es)/n,math.sqrt(sum(x*x for x in es)/n),sorted(es)[math.ceil(.95*n)-1],max(es)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csvfile',nargs='?',type=Path)
    p.add_argument('--demo',action='store_true')
    for name,value in [('sigma',.12),('tau',.06),('q',.18),('c',.55),('reset',.25)]:
        p.add_argument('--'+name,type=float,default=value)
    a=p.parse_args()
    if any(not math.isfinite(x) or x<=0 for x in (a.sigma,a.tau,a.q,a.c,a.reset)):
        p.error('parameters must be positive and finite')
    if a.demo==bool(a.csvfile): p.error('choose --demo or a CSV')
    if a.demo:
        for clean in (True,False):
            run(demo(clean),Path('clean.csv' if clean else 'spikes.csv'),a)
    else:
        with a.csvfile.open(encoding='utf-8-sig',newline='') as src:
            run(csv.DictReader(src),a.csvfile.with_suffix('.compared.csv'),a)
