import pandas as pd, subprocess, os, io
man=pd.read_csv('/home/claude/ext/hfrepo/data/manifests/voacap_manifest_644.csv')
g90=pd.read_csv('/home/claude/ext/hfrepo/data/manifests/p368_marine_geometry_manifest_90.csv')
k=['tx_lat','tx_lon','rx_lat','rx_lon']
for d in (man,g90):
    for c in k: d[c]=d[c].round(3)
man=man.merge(g90[k+['geometry_id']],on=k,how='left')   # port-port rows get NaN id
env=dict(os.environ,LD_LIBRARY_PATH='/home/claude/ext/iturhf/P533/Linux:/home/claude/ext/iturhf/P372/Linux')
EXE='/home/claude/ext/iturhf/ITURHFProp/Linux/ITURHFProp'
tpl=open('tcity.in').read()
rows=[]
for r in man.itertuples():
    t=tpl
    rep={'Path.L_tx.lat -15.20':f'Path.L_tx.lat {r.tx_lat}','Path.L_tx.lng 12.13':f'Path.L_tx.lng {r.tx_lon}',
         'Path.L_rx.lat -12.58':f'Path.L_rx.lat {r.rx_lat}','Path.L_rx.lng 13.17':f'Path.L_rx.lng {r.rx_lon}',
         'Path.month 6':f'Path.month {r.month}','Path.SSN 89':f'Path.SSN {round(r.ssn)}'}
    for a,b in rep.items(): t=t.replace(a,b)
    t=t.replace('LL.lat -12.58',f'LL.lat {r.rx_lat}').replace('LR.lat -12.58',f'LR.lat {r.rx_lat}').replace('UL.lat -12.58',f'UL.lat {r.rx_lat}').replace('UR.lat -12.58',f'UR.lat {r.rx_lat}')
    t=t.replace('LL.lng 13.17',f'LL.lng {r.rx_lon}').replace('LR.lng 13.17',f'LR.lng {r.rx_lon}').replace('UL.lng 13.17',f'UL.lng {r.rx_lon}').replace('UR.lng 13.17',f'UR.lng {r.rx_lon}')
    open('cur.in','w').write(t)
    subprocess.run([EXE,'cur.in','cur.out'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    txt=open('cur.out').read(); s=txt.index('Calculated Parameters ****************************')
    body=txt[s:].split('\n',2)[2].split('**************************End')[0]
    df=pd.read_csv(io.StringIO(body),header=None,names=['month','hour','frequency_mhz','D','E','Pr','FaA','FaM','FaG','DuT','DlT','FamT','SNR','BCR','OCR'],skipinitialspace=True)
    df['run']=r.run; df['geometry_id']=r.geometry_id; df['path_km']=r.path_km
    rows.append(df)
out=pd.concat(rows); out['utc']=out.hour%24
out.to_csv('p533_city.csv',index=False); print(len(out))
