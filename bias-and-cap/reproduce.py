"""Run with Python 3.10+ and NumPy >=1.20. No network access required."""
from pathlib import Path
import csv
import numpy as np
D = Path(__file__).resolve().parent

def save(name, keys, rows):
    with (D/name).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(keys.split())
        w.writerows(rows)

def experiment(seeds, low):
    # Match Math.imul and Box-Muller in the HTML, including the draw at t=0.
    state = np.array(seeds, dtype=np.int64)
    def u():
        nonlocal state
        state = (1664525*state + 1013904223) % 2**32
        return (state + 0.5)/2**32
    t = np.arange(81)
    bottom = 57.5 if low else 77.5
    B = np.clip(np.where(t<=50, 120-2.5*(t-20), bottom+2.5*(t-50)), bottom, 120)
    I = 120.
    y = np.empty((len(state),81))
    for k in t:
        I += (1-np.exp(-1/8))*(B[k]-I)
        y[:,k] = I + 3*np.sqrt(-2*np.log(u()))*np.cos(2*np.pi*u())
    # Rows contain t=20,...,65. At t=20 use y[14:21].
    W = np.lib.stride_tricks.sliding_window_view(y,7,axis=1)[:,14:60,:]
    m = (W@np.arange(-3,4))/28
    return B,y,W.mean(axis=2)+3*m,m

def estimate(model,bias,cap):
    _,_,fit,m = model
    # Constant offsets commute with the regression intercept; slope unchanged.
    return fit+bias+np.clip(6*m,-cap,cap)

def alarm(z):
    low = z < 70
    fire = low[:,2:] & low[:,1:-1] & low[:,:-2]
    return np.where(fire.any(axis=1), 22+fire.argmax(axis=1), -1)

def main():
    seeds=np.arange(1,201)
    model=experiment(seeds,False)
    with (D/'bias_original.csv').open(encoding='utf-8-sig') as f:
        golden={(int(r[0]),int(r[1])):int(r[-1] or -1) for r in list(csv.reader(f))[1:]}
    assert len(golden)==1000
    for b in [0,-2,-4,-6,-8]:
        times=alarm(estimate(model,b,18))
        assert all(golden[b,s]==t for s,t in zip(seeds,times))
        print('Bias:',b,'false alerts:',(times>=0).sum())
    base,shift=[estimate(model,b,18) for b in (0,-4)]
    k=np.flatnonzero((alarm(base)<0)&(alarm(shift)>=0))[0]
    print('First bias example',k+1,alarm(shift)[k])
    save('bias_trace.csv','seed minute reference estimated estimated_minus4',
        ((k+1,t,model[0][t],base[k,t-20],shift[k,t-20]) for t in range(20,66)))
    seeds=np.arange(10001,20001)
    neg,pos=experiment(seeds,False),experiment(seeds,True)
    original=np.loadtxt(D/'paired_original.csv',delimiter=',',dtype=int,skiprows=1)
    assert np.array_equal(seeds,original[:,0])
    summary=[]; paired=[]; hist=[]; result={}
    for b in [0,-4]:
        for C in [6,9,12,15,18,21,24]:
            fp=alarm(estimate(neg,b,C))>=0
            t=alarm(estimate(pos,b,C))
            lag=t-41
            valid=(lag>=-5)&(lag<=15)
            delays=lag[valid]
            result[b,C]=fp,lag
            q=np.percentile(delays,[25,50,75,90],method='nearest') if np.lib.NumpyVersion(np.__version__)>='1.22.0' else np.percentile(delays,[25,50,75,90],interpolation='nearest')
            summary.append([b,C,len(fp),fp.sum(),round(fp.mean()*100,2),valid.sum(),((t>=0)&(lag < -5)).sum(),((t<0)|(lag>15)).sum(),np.median(delays),*q[[0,2,3]],(delays>=5).sum()])
            print(summary[-1])
            if C in [12,18]:
                col=1+(4 if b else 0)+(2 if C==12 else 0)
                assert valid.all() and np.array_equal(lag,original[:,col]) and np.array_equal(fp,original[:,col+1])
                hist.extend([[b,C,i,(lag==i).sum()] for i in range(-5,16)])
        a,x=result[b,18]; c,y=result[b,12]
        diff=y-x
        paired.append([b,((~a)&(~c)).sum(),(a&c).sum(),(a&~c).sum(),(~a&c).sum(),(diff<0).sum(),(diff==0).sum(),(diff>0).sum(),np.median(diff)])
        print('Paired',paired[-1])
        print('delay changes',np.unique(diff,return_counts=True))
    save('summary.csv','bias_mg_dl cap_mg_dl N false_count false_pct valid_count early_count late_or_missed median_min q25_min q75_min q90_min delayed_ge5',summary)
    save('paired_counts.csv','bias neither both only18 only12 earlier12 same later12 median_paired_change',paired)
    save('delay_hist.csv','bias cap delay_min count',hist)
    a,_=result[0,18]; c,_=result[0,12]
    i=np.flatnonzero(a&~c)[0]
    A=estimate(neg,0,18); B=estimate(neg,0,12)
    print('First cap example',seeds[i],alarm(A)[i],alarm(B)[i])
    save('cap_trace.csv','seed minute reference raw fit_end slope uncapped_correction est18 est12',
        ((seeds[i],t,neg[0][t],neg[1][i,t],neg[2][i,t-20],neg[3][i,t-20],6*neg[3][i,t-20],A[i,t-20],B[i,t-20]) for t in range(20,66)))
    print('Matched all 1,000 bias trials and all 80,000 paired outcomes.')
if __name__=='__main__':
    main()
