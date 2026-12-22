import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from global_land_mask import globe
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#555','axes.labelcolor':'#222','xtick.color':'#444','ytick.color':'#444'})
B,O,A,Y,M='#257de0','#f47230','#00b894','#f2a600','#ee7fac'
man=pd.read_csv('/home/claude/ext/hfrepo/data/manifests/p368_marine_geometry_manifest_90.csv')
lf=pd.read_csv('land_fraction_90.csv')[['geometry_id','land_km']]; man=man.merge(lf,on='geometry_id')
# ---------- Figure 1: map
lon=np.linspace(11.2,14.0,700); lat=np.linspace(-15.6,-12.0,900); LO,LA=np.meshgrid(lon,lat)
land=globe.is_land(LA,LO)
fig,ax=plt.subplots(figsize=(7.6,7.0))
ax.contourf(LO,LA,land,levels=[0.5,1.5],colors=['#e6e2d8'])
ax.contour(LO,LA,land,levels=[0.5],colors=['#8a8378'],linewidths=0.8)
for _,r in man.iterrows():
    toL=r.rx_label=='Porto_Lobito'; c=B if toL else O
    ls='--' if r.land_km>136 else '-'
    ax.plot([r.tx_lon,r.rx_lon],[r.tx_lat,r.rx_lat],color=c,lw=0.7 if ls=='-' else 0.9,ls=ls,alpha=0.75,zorder=2)
vp=man.assign(vlat=np.where(man.tx_label=='Embarcacao',man.tx_lat,man.rx_lat),vlon=np.where(man.tx_label=='Embarcacao',man.tx_lon,man.rx_lon)).drop_duplicates(['vlat','vlon'])
mk={2:'o',5:'s',12:'^',20:'D',40:'P'}
for off,g in vp.groupby('offshore_nm'):
    ax.scatter(g.vlon,g.vlat,marker=mk[int(off)],s=22,facecolor='white',edgecolor='#222',lw=0.8,zorder=4,label=f'{int(off)} NM offshore')
for nm,la_,lo_ in [('Port of Lobito',-12.35,13.55),('Port of Namibe',-15.20,12.13)]:
    ax.scatter(lo_,la_,marker='*',s=140,color='#111',zorder=5); ax.annotate(nm,(lo_,la_),xytext=(6,4),textcoords='offset points',fontsize=9,weight='bold')
for nm,la_,lo_,dx,dy in [('Benguela',-12.58,13.40,6,-4),('Baía Farta',-12.61,13.20,-2,-13),('Lucira',-13.86,12.52,6,-4)]:
    ax.scatter(lo_,la_,s=8,color='#555',zorder=5); ax.annotate(nm,(lo_,la_),xytext=(dx,dy),textcoords='offset points',fontsize=8,color='#444',style='italic',bbox=dict(boxstyle='round,pad=0.1',fc='#e6e2d8',ec='none',alpha=0.8))
from matplotlib.lines import Line2D
h,l=ax.get_legend_handles_labels()
h+= [Line2D([],[],color=B,lw=1.2),Line2D([],[],color=O,lw=1.2),Line2D([],[],color='#666',lw=1.0,ls='--')]
l+= ['Vessel → Port of Lobito (45 paths)','Port of Namibe → vessel (45 paths)','Path crossing > 136 km of land']
ax.legend(h,l,loc='lower left',bbox_to_anchor=(1.01,0.0),fontsize=7.5,frameon=False)
ax.set_xlim(11.2,14.0); ax.set_ylim(-15.6,-12.0); ax.set_aspect(1/np.cos(np.radians(13.8)))
ax.set_xlabel('Longitude (°E)'); ax.set_ylabel('Latitude (°)'); ax.set_yticks(np.arange(-15.5,-11.9,0.5)); ax.set_yticklabels([f'{abs(v):.1f}°S' for v in np.arange(-15.5,-11.9,0.5)])
ax.text(11.25,-12.08,'Atlantic Ocean',fontsize=9,color='#3a6ea5',style='italic'); ax.text(13.3,-14.6,'ANGOLA',fontsize=10,color='#6b655c',weight='bold')
fig.savefig('figs/Figure_1_map.png',dpi=300,bbox_inches='tight'); plt.close(fig)
# ---------- Figure: ground-wave C/N0 at 90% vs distance (3 MHz, worst slot per geometry)
x=pd.read_csv('gw_p372_by_slot.csv')
x3=x[x.frequency_mhz==3.0].groupby('geometry_id').agg(d=('path_km','first'),sea=('cn0_sea_90','min'),mix=('cn0_mixed_medium_90','min'),land=('land_km','first'))
fig,ax=plt.subplots(figsize=(6.3,3.6))
ax.axhline(45,color='#444',lw=1,ls=':'); ax.text(22,46.2,'Required 45 dB-Hz',ha='left',fontsize=8,color='#444')
ax.scatter(x3.d,x3.sea,s=26,color=B,edgecolor='white',lw=0.8,label='Homogeneous smooth sea (original baseline)',zorder=3)
ax.scatter(x3.d,x3.mix,s=26,color=O,edgecolor='white',lw=0.8,marker='s',label='Mixed land–sea path (Millington, medium ground)',zorder=3)
ax.set_xlabel('Port–vessel path length (km)'); ax.set_ylabel('C/N$_0$ exceeded 90% of the time (dB-Hz)')
ax.grid(axis='y',color='#e5e5e5',lw=0.6); ax.legend(fontsize=7.5,frameon=False,loc='lower left')
fig.savefig('figs/Figure_GW_CN0.png',dpi=300,bbox_inches='tight'); plt.close(fig)
# ---------- Figure: sky-wave antenna/power sensitivity
R='/home/claude/ext/hfrepo/data'
def best(df):
    d=df.sort_values(['rel','snrxx_dbhz','snr_dbhz','frequency_mhz'],ascending=[False,False,False,True]); return d.groupby(['run','utc']).head(1)
bins=[0,50,100,150,200,250,300,400]; mids=[25,75,125,175,225,275,330]
sc=[('Original TXGP/RXGP, 80 W',pd.read_csv(f'{R}/processed/voacap/fixed_frequency_results_34776.csv'),B,'o'),
    ('Vertical monopole proxy, 80 W',pd.read_csv('voa/vm80_fixed.csv').query('frequency_mhz>2.5'),O,'s'),
    ('Vertical monopole proxy, 1 kW',pd.read_csv('voa/vm1000_fixed.csv').query('frequency_mhz>2.5'),A,'^'),
    ('NVIS dipole (coast) + monopole (ship), 80 W',pd.read_csv('voa/hdvm80_fixed.csv').query('frequency_mhz>2.5'),Y,'D'),
    ('NVIS dipole at both ends, 80 W',pd.read_csv('voa/hd80m_fixed.csv').query('frequency_mhz>2.5'),M,'P')]
fig,ax=plt.subplots(figsize=(6.3,3.8)); tab={}
for nm,d,c,m in sc:
    b=best(d); y=b.groupby(pd.cut(b.path_km,bins),observed=True).rel.mean()*100; tab[nm]=y.values
    ax.plot(mids,y.values,color=c,lw=2,marker=m,ms=6,mec='white',mew=0.8,label=nm)
ax.set_xlabel('Path length class (km)'); ax.set_ylabel('Mean REL of best frequency (%)'); ax.set_ylim(0,100)
ax.set_xticks(mids); ax.set_xticklabels(['0–50','50–100','100–150','150–200','200–250','250–300','300–360'],fontsize=8)
ax.grid(axis='y',color='#e5e5e5',lw=0.6); ax.legend(fontsize=7.5,frameon=False,loc='center left',bbox_to_anchor=(1.0,0.5))
fig.savefig('figs/Figure_SW_sensitivity.png',dpi=300,bbox_inches='tight'); plt.close(fig)
pd.DataFrame(tab,index=['0–50','50–100','100–150','150–200','200–250','250–300','300–360']).round(1).to_csv('figs/table_sw_sensitivity.csv')
print('ok')
