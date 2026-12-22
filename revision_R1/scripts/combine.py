import pandas as pd, numpy as np
R='/home/claude/ext/hfrepo/data'
v=pd.read_csv(f'{R}/processed/voacap/fixed_frequency_results_34776.csv')
man=pd.read_csv(f'{R}/manifests/p368_marine_geometry_manifest_90.csv')
mg=pd.read_csv('gw_millington_90x10.csv')
k=['tx_lat','tx_lon','rx_lat','rx_lon']
for d in (v,man):
    for c in k: d[c]=d[c].round(3)
v['frequency_mhz']=v['frequency_mhz'].round(2)
vv=v.merge(man[k+['geometry_id']],on=k)   # only maritime geometries
# noise table per geometry, month, utc, freq; extrapolate MF 2.1875
N=vv.pivot_table(index=['geometry_id','month','utc'],columns='frequency_mhz',values='ndbw')
N[2.19]=N[3.0]+(N[4.12]-N[3.0])*np.log(2.1875/3)/np.log(4.12/3)
N=N.stack().rename('ndbw').reset_index()
mg['frequency_mhz']=mg['frequency_mhz'].round(2)
x=N.merge(mg,on=['geometry_id','frequency_mhz'])
for s in ['sea','mixed_dry','mixed_medium','mixed_wet']:
    x[f'cn0_{s}']=x[f'P_{s}']-30-x['ndbw']
x.to_csv('gw_cn0_mixed_by_slot.csv',index=False)
print('rows',len(x))
tab=x.groupby('frequency_mhz')[[c for c in x.columns if c.startswith('cn0_')]].apply(lambda d:(d>=45).mean()*100).round(1)
print('% slots C/N0>=45 dB-Hz (all 90 geometries):'); print(tab.to_string())
# per slot best ground-wave over freqs
best=x.groupby(['geometry_id','month','utc'])[[c for c in x.columns if c.startswith('cn0_')]].max().reset_index()
# sky-wave best REL per slot
sw=vv.groupby(['geometry_id','month','utc'])['rel'].max().rename('best_rel').reset_index()
b=best.merge(sw,on=['geometry_id','month','utc']).merge(man[['geometry_id','path_km']],on='geometry_id')
lf=pd.read_csv('land_fraction_90.csv')[['geometry_id','land_km']]
b=b.merge(lf,on='geometry_id')
b.to_csv('slot_gw_sw_best.csv',index=False)
for s in ['sea','mixed_medium','mixed_dry','mixed_wet']:
    for thr in (45,55):
        gw=b[f'cn0_{s}']>=thr; swok=b.best_rel>=0.5
        print(s,thr,'GW ok %.1f | SW REL>=50%% %.1f | só GW %.1f | só SW %.1f | ambos %.1f | nenhum %.1f'%(gw.mean()*100,swok.mean()*100,(gw&~swok).mean()*100,(~gw&swok).mean()*100,(gw&swok).mean()*100,(~gw&~swok).mean()*100))
