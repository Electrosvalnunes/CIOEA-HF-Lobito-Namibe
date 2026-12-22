import numpy as np, pandas as pd
from ITS.Propagation.LFMF import LFMF, Polarization
from global_land_mask import globe
H=10.0; P=80.0; NS=301.0
SEA=(70.0,5.0)
LANDS={'dry':(15.0,0.001),'medium':(22.0,0.003),'wet':(30.0,0.01)}
FREQS=[2.1875,3.00,4.12,6.23,8.29,12.35,16.53,18.83,22.16,25.11]
def E(d,f,med):
    if d<=0.01: d=0.01
    r=LFMF(H,H,f,P,NS,d,med[0],med[1],Polarization.Vertical); return float(r.E__dBuVm)
def gc(lat1,lon1,lat2,lon2,n=4000):
    p1=np.radians([lat1,lon1]);p2=np.radians([lat2,lon2])
    v1=np.array([np.cos(p1[0])*np.cos(p1[1]),np.cos(p1[0])*np.sin(p1[1]),np.sin(p1[0])])
    v2=np.array([np.cos(p2[0])*np.cos(p2[1]),np.cos(p2[0])*np.sin(p2[1]),np.sin(p2[0])])
    om=np.arccos(np.clip(v1@v2,-1,1)); t=np.linspace(0,1,n)
    pts=(np.sin((1-t)*om)[:,None]*v1+np.sin(t*om)[:,None]*v2)/np.sin(om)
    return np.degrees(np.arcsin(pts[:,2])),np.degrees(np.arctan2(pts[:,1],pts[:,0]))
def segments(r,minkm=1.5):
    la,lo=gc(r.tx_lat,r.tx_lon,r.rx_lat,r.rx_lon); land=globe.is_land(la,lo).astype(int)
    n=len(land); step=r.path_km/(n-1)
    # runs
    runs=[];s=0
    for i in range(1,n+1):
        if i==n or land[i]!=land[s]: runs.append([land[s],(i-s)*step]); s=i
    # absorb short runs into previous/next
    changed=True
    while changed and len(runs)>1:
        changed=False
        for i,(t,l) in enumerate(runs):
            if l<minkm:
                j=i-1 if i>0 else i+1
                runs[j][1]+=l; runs.pop(i); changed=True; break
        # merge equal neighbours
        k=0
        while k<len(runs)-1:
            if runs[k][0]==runs[k+1][0]: runs[k][1]+=runs[k+1][1]; runs.pop(k+1)
            else: k+=1
    tot=sum(l for _,l in runs); runs=[(t,l*r.path_km/tot) for t,l in runs]
    return runs
def mill(runs,f,land):
    meds=[land if t else SEA for t,_ in runs]; L=[l for _,l in runs]
    def one(meds,L):
        e=E(L[0],f,meds[0]); acc=L[0]
        for k in range(1,len(L)):
            e+= -E(acc,f,meds[k]) + E(acc+L[k],f,meds[k]); acc+=L[k]
        return e
    return 0.5*(one(meds,L)+one(meds[::-1],L[::-1]))
if __name__=='__main__':
    g=pd.read_csv('/home/claude/ext/hfrepo/data/manifests/p368_marine_geometry_manifest_90.csv')
    out=[]
    for _,r in g.iterrows():
        runs=segments(r)
        land_km=sum(l for t,l in runs if t)
        for f in FREQS:
            es=E(r.path_km,f,SEA)
            row=dict(geometry_id=r.geometry_id,path_km=r.path_km,frequency_mhz=f,land_km=land_km,n_seg=len(runs),E_sea=es)
            for nm,med in LANDS.items():
                row[f'E_mixed_{nm}']=mill(runs,f,med) if land_km>0 else es
            out.append(row)
    df=pd.DataFrame(out)
    # P_rx (dBm) = E + 4.77 - 20log10(f_Hz) + 42.8  (LFMF convention)
    for c in [c for c in df.columns if c.startswith('E_')]:
        df['P'+c[1:]]=df[c]+4.77-20*np.log10(df.frequency_mhz*1e6)+42.8
    df.to_csv('gw_millington_90x10.csv',index=False)
    print(df.groupby('frequency_mhz')[['P_sea','P_mixed_dry','P_mixed_medium','P_mixed_wet']].min().round(1))
