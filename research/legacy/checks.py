import pandas as pd
from replay import trades,features,read
from pathlib import Path
import sys
d=pd.date_range('2020-01-01',periods=8)
x=pd.DataFrame({'open':[100,100,90,100,100,100,100,100],'low':[98,99,85,99,99,99,99,99],'close':[100]*8},index=d)
a=pd.Series(2,index=d)
s=pd.Series(True,index=d)
t=list(trades(x,a,~s,s,3))
assert len(t)==2 and t[0][4]==90 and t[1][0]==d[3] and t[1][2]==d[6]
x.loc[d[1],'low']=95
assert next(trades(x,a,~s,s,3))[4]==96
assert not list(trades(x,a,~s,s,8))
p=Path(sys.argv[1])
b=read(p/'SPY').close
for name in ['NVDA','ORCL','AMZN','GOOGL']:
    x=read(p/name)
    allsignals=features(x,b)[-1]
    for cut in [3011,4213,4597]:
        partial=features(x.iloc[:cut],b.iloc[:cut])[-1]
        for k in partial: assert allsignals[k].iloc[:cut].equals(partial[k])
print('Gap, same-day stop, re-entry, horizon and signal prefix checks passed.')
