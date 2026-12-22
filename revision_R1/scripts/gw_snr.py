import pandas as pd, numpy as np
R='/home/claude/ext/hfrepo/data'
v=pd.read_csv(f'{R}/processed/voacap/fixed_frequency_results_34776.csv')
g=pd.read_csv(f'{R}/raw/P368_LFMF_marine_full_geometry_810cases.csv')
k=['tx_lat','tx_lon','rx_lat','rx_lon']
for d in (v,g):
    for c in k: d[c]=d[c].round(3)
    d['frequency_mhz']=d['frequency_mhz'].round(2)
m=g.merge(v[k+['frequency_mhz','month','utc','ndbw','snr_dbhz','sdbw','rel','path_km']].rename(columns={'path_km':'path_km_v'}),on=k+['frequency_mhz'],how='left')
print('rows',len(m),'unmatched',m['ndbw'].isna().sum(), 'expected',810*7*6)
m['prx_dbw']=m['P_rx_dbm']-30
m['cn0_voacapnoise']=m['prx_dbw']-m['ndbw']
m['cn0_fixed145']=m['prx_dbw']+145
m['margin']=m['cn0_voacapnoise']-45
m.to_csv('/home/claude/rev/gw_cn0_by_slot.csv',index=False)
print(m[['path_km','path_km_v']].sub(0).assign(d=lambda x:(x.path_km-x.path_km_v).abs())['d'].max())
# noise summary
print(v.groupby(['frequency_mhz','utc'])['ndbw'].agg(['min','median','max']).unstack('utc').round(0).to_string())
