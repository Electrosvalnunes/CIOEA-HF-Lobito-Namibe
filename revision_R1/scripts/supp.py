import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
d=Document()
st=d.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(10.5)
for s in d.sections: s.left_margin=s.right_margin=Cm(2.2); s.top_margin=s.bottom_margin=Cm(2.2)
def p(t,b=False,i=False,al=None,sz=None,sp=6):
    q=d.add_paragraph(); r=q.add_run(t); r.bold=b; r.italic=i
    if sz: r.font.size=Pt(sz)
    q.paragraph_format.space_after=Pt(sp)
    q.alignment=WD_ALIGN_PARAGRAPH.CENTER if al=='c' else WD_ALIGN_PARAGRAPH.JUSTIFY
def table(cols,rows,sz=8.5):
    t=d.add_table(rows=1,cols=len(cols)); t.style='Table Grid'
    for c,h in zip(t.rows[0].cells,cols):
        c.text=''; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(sz)
    for row in rows:
        cs=t.add_row().cells
        for c,v in zip(cs,row):
            c.text=''; r=c.paragraphs[0].add_run(str(v)); r.font.size=Pt(sz)
    d.add_paragraph()
p('Supplementary Material',b=True,al='c',sz=14)
p('Predictive Analysis of HF Propagation for Maritime Communications along Angola’s Southern Coast: Link Reliability at the Ports of Lobito and Namibe',i=True,al='c',sp=14)
p('S1. Internal consistency check of the VOACAP configuration',b=True,sz=12)
p('Before the definitive batch, the VOACAP set-up was compared with an earlier exploratory run of the same Lobito–Namibe port-to-port circuit (12.34°S 13.55°E to 15.20°S 12.12°E; July; SSN = 60; Method 30; man-made noise −153 dBW/Hz at 3 MHz; REQ.SNR = 38 dB-Hz; 80 W; hourly, 10 frequencies from 3 to 14 MHz). That run used a vertical antenna file named V14GD, which is not part of the standard VOACAPL distribution. The SWWHIP model was tested first and rejected because it produced an SNR offset of about +24 dB. The TXGP/RXGP configuration was then compared with the archived run over the 240 common hour–frequency points: the correlations were 0.984 (SNR), 0.973 (REL) and 0.988 (S DBW), the mean absolute errors were 3.23 dB, 4.53 percentage points and 3.26 dB, and the automatically selected frequency matched in all 24 hours. Because both results come from VOACAP, this is only an internal consistency check and not an experimental validation; for this reason it has been moved from the main text to this supplement. The input and output files are included in the repository (folder validation/).')
p('S2. Land length of each port–vessel path',b=True,sz=12)
p('Great-circle paths sampled at 4,000 points and classified with a 1 km land mask (GLOBE); segments shorter than 1.5 km merged with their neighbours. Paths with more than 100 km of land (n = 26) are labelled “land-shadowed”.')
lf=pd.read_csv('land_fraction_90.csv').sort_values('geometry_id')
rows=[[r.geometry_id,'Vessel → Lobito' if r.port=='Porto_Lobito' else 'Namibe → vessel',int(r.pos),int(r.off),f'{r.path_km:.1f}',f'{r.land_km:.1f}',f'{100*r.land_frac:.0f}','yes' if r.land_km>100 else 'no'] for r in lf.itertuples()]
table(['Geometry','Set','Route position (%)','Offshore (NM)','Path (km)','Land (km)','Land (%)','Land-shadowed'],rows,sz=7.5)
p('S3. Sky-wave sensitivity results',b=True,sz=12)
p('Mean REL of the best frequency (%) by path-length class, 90 maritime geometries, nine HF frequencies.')
t=pd.read_csv('figs/table_sw_sensitivity.csv',index_col=0)
table(['Class (km)']+list(t.columns),[[i]+[f'{v:.1f}' for v in r] for i,r in t.iterrows()],sz=7.5)
sc=pd.read_csv('voa/scenario_summary.csv')
lab={'orig_gp80':'Original TXGP/RXGP, 80 W','vm80_9f':'Vertical proxy, 80 W','vm80_10f':'Vertical proxy, 80 W (+2.19 MHz)','hd80m_9f':'NVIS both ends, 80 W','hdvm80_9f':'NVIS coast + vertical ship, 80 W','hdvm80_10f':'NVIS coast + vertical ship, 80 W (+2.19 MHz)','vm400_9f':'Vertical proxy, 400 W','vm1000_9f':'Vertical proxy, 1 kW','vm1000_10f':'Vertical proxy, 1 kW (+2.19 MHz)'}
sc=sc[sc.scen.isin(lab)]
table(['Configuration','Mean best REL (%)','Slots REL ≥ 90% (%)','Slots REL ≥ 50% (%)','Slots REL = 0 (%)'],[[lab[r.scen],f'{r.mean_rel:.1f}',f'{r.pct90:.1f}',f'{r.pct50:.1f}',f'{r.zero:.1f}'] for r in sc.itertuples()],sz=8)
p('Additional checks (vertical proxy, 80 W): REQ.SNR = 38 dB-Hz → mean best REL 41.5%; REQ.SNR = 52 dB-Hz → 7.4%. Observed monthly SSN for June–October 2026 (94.4, 78.1, 76.0, 60.3, 45.7; WDC-SILSO) versus the predicted scenario for the same months: 22.4% versus 22.1%. Isotropic antennas: VOACAP REL 73.1% versus ITU-R P.533 basic circuit reliability 76.7% (slot-level Spearman ρ = 0.65); by distance class, 69.8–74.7% (VOACAP) and 75.6–77.3% (P.533).')
p('S4. Ground-wave sensitivity',b=True,sz=12)
p('Terminal heights of 3 m and 30 m changed the received power by less than 0.15 dB relative to 10 m at 2.19–4.12 MHz. With city-level man-made noise, the minimum C/N₀ exceeded 90% of the time on sea paths at 3.00 MHz decreased from 47.3 to 46.7 dB-Hz (margin 1.7 dB), and the sea-path availability remained 100% at 2.19–6.23 MHz. With medium-dry, intermediate and wet land, the 90% availability was 95.7%, 97.1% and 98.3% for the 64 sea-dominated paths and 0.0%, 0.0% and 4.5% for the 26 land-shadowed paths.')
d.save('Supplementary_Material_R1.docx')
