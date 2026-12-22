import pandas as pd, numpy as np
R='/home/claude/ext/hfrepo/data'
orig=pd.read_csv(f'{R}/processed/voacap/fixed_frequency_results_34776.csv')
def best(df):
    d=df.sort_values(['rel','snrxx_dbhz','snr_dbhz','frequency_mhz'],ascending=[False,False,False,True])
    return d.groupby(['run','utc']).head(1)
cls=lambda d: pd.cut(d,[0,50,100,150,200,250,300,400],labels=['0–50','50–100','100–150','150–200','200–250','250–300','300–360'])
res={}
ob=best(orig); res['orig_gp80']=ob
for s in ['vm80','hd80','hd80m','hdvm80','vm400','vm1000']:
    d=pd.read_csv(f'{s}_fixed.csv')
    res[s+'_9f']=best(d[d.frequency_mhz>2.5])
    res[s+'_10f']=best(d)
rows=[]
for k,b in res.items():
    b=b.copy(); b['cls']=cls(b.path_km)
    r=dict(scen=k,mean_rel=b.rel.mean()*100,max_rel=b.rel.max()*100,pct90=(b.rel>=0.9).mean()*100,pct50=(b.rel>=0.5).mean()*100,zero=(b.rel==0).mean()*100)
    for c,v in b.groupby('cls',observed=True).rel.mean().items(): r[c]=v*100
    rows.append(r)
t=pd.DataFrame(rows).set_index('scen').round(1); print(t.to_string())
t.to_csv('scenario_summary.csv')
# fixed freq best mean
for s in ['vm80','hd80','hd80m','hdvm80','vm400','vm1000']:
    d=pd.read_csv(f'{s}_fixed.csv'); m=d.groupby('frequency_mhz').rel.mean()*100
    print(s,'best fixed',m.idxmax(),round(m.max(),2),'| 2.19 MHz',round(m.loc[2.19],2))
