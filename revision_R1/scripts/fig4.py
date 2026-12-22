import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':8.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#555'})
B,O,A,Y,M='#257de0','#f47230','#00b894','#f2a600','#ee7fac'
fig,(a1,a2)=plt.subplots(1,2,figsize=(7.4,3.5),gridspec_kw={'wspace':0.28})
x=pd.read_csv('gw_p372_by_slot.csv')
x3=x[x.frequency_mhz==3.0].groupby('geometry_id').agg(d=('path_km','first'),sea=('cn0_sea_90','min'),mix=('cn0_mixed_medium_90','min'))
a1.axhline(45,color='#444',lw=1,ls=':'); a1.text(25,46.5,'45 dB-Hz',fontsize=7.5,color='#444')
a1.scatter(x3.d,x3.sea,s=16,color=B,edgecolor='white',lw=0.6,label='Homogeneous sea')
a1.scatter(x3.d,x3.mix,s=16,color=O,edgecolor='white',lw=0.6,marker='s',label='Mixed path (Millington)')
a1.set_xlabel('Port–vessel path length (km)'); a1.set_ylabel('Ground-wave C/N$_0$ exceeded 90% of time (dB-Hz)')
a1.grid(axis='y',color='#e5e5e5',lw=0.6); a1.legend(fontsize=7,frameon=False,loc='lower left'); a1.set_title('(a) Ground-wave, 3.00 MHz, worst slot',fontsize=8.5,loc='left')
t=pd.read_csv('figs/table_sw_sensitivity.csv',index_col=0)
mids=np.arange(len(t)); sty=[(B,'o'),(O,'s'),(A,'^'),(Y,'D'),(M,'P')]
short=['TXGP/RXGP, 80 W (original)','Vertical proxy, 80 W','Vertical proxy, 1 kW','NVIS coast + vertical ship, 80 W','NVIS both ends, 80 W']
for (c,m),col,nm in zip(sty,t.columns,short):
    a2.plot(mids,t[col].values,color=c,marker=m,lw=1.8,ms=5,mec='white',mew=0.6,label=nm)
a2.set_xticks(mids); a2.set_xticklabels(['0–50','50–100','100–150','150–200','200–250','250–300','300–360'],rotation=35,fontsize=7.5)
a2.set_ylim(0,100); a2.set_xlabel('Path length class (km)'); a2.set_ylabel('Mean REL of best frequency (%)')
a2.grid(axis='y',color='#e5e5e5',lw=0.6); a2.legend(fontsize=6.8,frameon=False,loc='upper center',bbox_to_anchor=(0.45,-0.33),ncol=2); a2.set_title('(b) Sky-wave sensitivity to antenna and power',fontsize=8.5,loc='left')
fig.savefig('figs/Figure_4_two_panel.png',dpi=300,bbox_inches='tight')
