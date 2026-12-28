"""python replay.py DIRECTORY_OF_YAHOO_CHART_JSON. Requires pandas and numpy."""
from pathlib import Path
import json, sys
import pandas as pd
import numpy as np

def read(p):
    if p.open("rb").read(5)==b"date,": return pd.read_csv(p,index_col=0,parse_dates=True,float_precision="round_trip")
    j=json.loads(p.read_text())['chart']['result'][0]
    assert j['meta']['dataGranularity']=='1d'
    x=pd.DataFrame(j['indicators']['quote'][0],index=pd.to_datetime(j['timestamp'],unit='s').normalize())
    x=x.loc[:'2026-12-22'].dropna()
    assert x.index.is_unique and x.index.is_monotonic_increasing and (x.low>0).all()
    return x
def ema(c,n): return c.ewm(span=n,adjust=False).mean()
def rma(c,n=14):
    x=c.dropna().copy()
    x.iloc[n-1]=x.iloc[:n].mean()
    return x.iloc[n-1:].ewm(alpha=1/n,adjust=False).mean().reindex(c.index)
def hist(c):
    m=ema(c,12)-ema(c,26)
    return m-ema(m,9)
def edge(s): return s & ~s.shift(fill_value=False)
def features(x,b):
    c,h,l=x.close,x.high,x.low
    a=rma(pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1))
    m=ema(c,12)-ema(c,26)
    f=hist(c)
    up=f.diff()>0
    rising=up & up.shift(fill_value=False)
    k=x.index.to_period('W-FRI')
    w=hist(c.groupby(k).last())
    def lag(i): return pd.Series(w.shift(i).reindex(k).values,index=x.index)
    week=lag(1)>lag(2)
    down=(lag(1)<lag(2)) & (lag(2)<lag(3))
    dd=1-c/h.rolling(252).max()
    bull=(b>ema(b,200)).reindex(c.index)
    risk=(a/c<=.04)&(bull|(c/c.shift(20)>=(b/b.shift(20)).reindex(c.index)))
    base=(dd>=.10)&rising&(c>h.shift())
    raw=base&week&risk
    # V8 Balanced signals only. Match score, confirmed pivots and five-bar alert cooldown.
    r=100-100/(1+rma(c.diff().clip(lower=0))/rma(-c.diff().clip(upper=0)))
    ob=(np.sign(c.diff())*x.volume).fillna(0).cumsum()
    piv=(m==m.rolling(6).min())&(m<m.shift(-1))&(m<m.shift(-2))
    div=pd.Series(False,index=c.index)
    ix=np.flatnonzero(piv)
    for i,j in zip(ix,ix[1:]):
        if 5<=j-i<=60 and m.iloc[i]<0 and m.iloc[j]>m.iloc[i] and l.iloc[j]<l.iloc[i]:
            div.iloc[j+2:j+18]=True
    score=20*(f>0)+15*rising+15*div+10*((r>40)&(r.diff()>0))+10*((ob>ema(ob,20))&(ob>ob.shift(3)))+10*(c>ema(c,20))+10*(c>ema(c,200))+10*bull
    v8=edge((score>=65)&(f>0)&up)|edge((score>=80)&(f>0)&up&(c>ema(c,20)))
    last=-10
    for i in np.flatnonzero(v8):
        if i-last<5 or i<50: v8.iloc[i]=False
        else: last=i
    return a,down,dd,bull,{'V10':edge(raw),'No risk':edge(base&week),'No weekly':edge(base&risk),'Plain MACD':edge(f>0),'V8 entries':v8}
def trades(x,a,down,s,n,fade=False):
    price=x.open.values
    lo=x.low.values
    cl=x.close.values
    last=-1
    for i in np.flatnonzero(s):
        if i<=last or i+n>=len(x):continue
        d=max(1,int(a.iloc[i]*200+.5))/100
        if d>=cl[i]:continue
        start=i+1
        stop=round(price[start],2)-d
        for j in range(start,min(start+n,len(x))):
            if round(lo[j],2)<=stop+1e-8:
                out=min(stop,price[j]);reason='stop';break
            if j==start+n-1 or (fade and down.iloc[j]):
                out=cl[j];reason='time' if j==start+n-1 else 'weekly';break
        else: break
        last=j
        yield x.index[i],x.index[start],x.index[j],price[start],out,reason,(out*.9995)/(price[start]*1.0005)-1
def main():
    path=Path(sys.argv[1])
    b=read(path/'SPY').close
    events=[]; fills=[]
    for p in sorted(path.iterdir()):
        if not p.name.isalpha() or not p.name.isupper() or p.name=='SPY':continue
        x=read(p)
        a,down,dd,bull,rules=features(x,b)
        for start,end in [('2015','2021'),('2022','2026')]:
            period=(x.index.year>=int(start))&(x.index.year<=int(end))
            z=x.loc[:end]
            for rule,signal in rules.items():
                s=signal&period
                for n,fade in ([(21,False),(63,False),(126,False),(252,False),(63,True)] if rule=='V10' else [(63,False)]):
                    for t in trades(z,a,down,s.iloc[:len(z)],n,fade):
                        fills.append((p.name,start,rule,n,fade,*t))
                for n in [21,63,126,252]:
                    ret=(z.close.shift(-n)*.9995)/(z.open.shift(-1)*1.0005)-1
                    bad=z.low.rolling(n).min().shift(-n)/z.open.shift(-1)<=.90
                    pool=period[:len(z)]&ret.notna()
                    group=(pd.cut(dd,[-1,.05,.1,.2,.3,.5,2],right=False,labels=False)*2+bull.astype(int)).iloc[:len(z)]
                    sums=ret[pool].groupby(group).agg(['sum','count'])
                    last=-1
                    for i in np.flatnonzero(s.iloc[:len(z)]&pool):
                        if i<last:continue
                        last=i+n
                        total,num=sums.loc[group.iloc[i]]
                        control=(total-ret.iloc[i])/(num-1) if num>1 else np.nan
                        events.append((p.name,start,rule,n,x.index[i],ret.iloc[i],bad.iloc[i],control))
    t=pd.DataFrame(fills,columns='symbol period rule days fade signal entry exit price out reason net'.split())
    assert (t.entry>t.signal).all() and (t.exit>=t.entry).all()
    assert (t.groupby(['symbol','period','rule','days','fade']).exit.shift().fillna(pd.Timestamp('1900'))<t.signal).all()
    t.to_csv('trades.csv',index=False)
    u=t.groupby(['period','rule','days','fade']).net.agg(['size','mean','median',lambda x:(x>0).mean(),lambda x:x[x>0].sum()/-x[x<0].sum()])
    u.columns=['closed','mean','median','win','profit_factor'];u.to_csv('execution.csv');print(u.round(4).tail(9))
    e=pd.DataFrame(events,columns='symbol period rule days signal net breach control'.split())
    e['excess']=e.net-e.control
    e.to_csv('events.csv',index=False)
    v=e.groupby(['period','rule','days']).agg(calls=('net','size'),mean=('net','mean'),positive=('net',lambda x:(x>0).mean()),breach=('breach','mean'),matched=('excess','count'),excess=('excess','mean'))
    v.to_csv('timing.csv');print(v.loc[('2022',slice(None),63),:].round(4))
if __name__=='__main__':main()
