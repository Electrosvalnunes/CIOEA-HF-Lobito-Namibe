import sys, subprocess, os, pandas as pd, importlib.util
from pathlib import Path
sys.path.insert(0,'/home/claude/ext/hfrepo/voacap')
spec=importlib.util.spec_from_file_location('gen','/home/claude/ext/hfrepo/voacap/generate_inputs_from_manifest.py'); gen=importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
spec2=importlib.util.spec_from_file_location('par','/home/claude/rev/voa/par_patched.py'); par=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(par)
ROOT=Path.home()/'itshfbc'; RUN=ROOT/'run'
man=pd.read_csv('/home/claude/ext/hfrepo/data/manifests/voacap_manifest_644.csv')
SCEN={
 'vm80':  dict(tx='rev/vm_sea.ant', rx='rev/vm_sea.ant', kw=0.080, mf=True),
 'hd80':  dict(tx='rev/hd_nvis.ant',rx='rev/hd_nvis.ant',kw=0.080, mf=True),
 'hd80m': dict(tx='rev/hd_nvis_m.ant',rx='rev/hd_nvis_m.ant',kw=0.080, mf=True),
 'hdvm80': dict(tx='rev/hd_nvis_m.ant',rx='rev/vm_sea.ant',kw=0.080, mf=True),
 'iso80': dict(tx='default/isotrope',rx='default/isotrope',kw=0.080, mf=True),
 'vm80r38': dict(tx='rev/vm_sea.ant', rx='rev/vm_sea.ant', kw=0.080, mf=True, req=38),
 'vm80r52': dict(tx='rev/vm_sea.ant', rx='rev/vm_sea.ant', kw=0.080, mf=True, req=52),
 'vm400': dict(tx='rev/vm_sea.ant', rx='rev/vm_sea.ant', kw=0.400, mf=True),
 'vm1000':dict(tx='rev/vm_sea.ant', rx='rev/vm_sea.ant', kw=1.000, mf=True),
}
SCEN['vm80obs']=dict(tx='rev/vm_sea.ant', rx='rev/vm_sea.ant', kw=0.080, mf=True, obs=True)
OBS={6:94.4,7:78.1,8:76.0,9:60.3,10:45.7}
name=sys.argv[1]; s=SCEN[name]
if s.get('obs'): man=man[man.month.isin(OBS)].copy(); man['ssn']=man.month.map(OBS)
freqs=[2.19,3.00,4.12,6.23,8.29,12.35,16.53,18.83,22.16,25.11]
out=Path(f'/home/claude/rev/voa/{name}'); out.mkdir(exist_ok=True)
fixed=[]
env=dict(os.environ); env['PATH']='/home/claude/voa/bin:'+env['PATH']
for row in man.itertuples(index=False):
    r=row._replace(req_snr_dbhz=s.get('req',row.req_snr_dbhz),tx_antenna=s['tx'],rx_antenna=s['rx'],tx_power_kw=s['kw'],frequencies_mhz=';'.join(f'{f:.2f}' for f in freqs))
    txt=gen.render_input(r).replace(' 0.00 0.00\nMETHOD',' 0.00\nMETHOD')
    (RUN/f'{row.run}.dat').write_text(txt)
    subprocess.run(['voacapl',str(ROOT),f'{row.run}.dat',f'{row.run}.out'],cwd=RUN,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
    t=(RUN/f'{row.run}.out').read_text(errors='replace')
    assert 'END OF RUN' in t, row.run
    # parser expects 54 rows; patch check by calling with freqs and catching
    try:
        f_rows,_=par.parse_output(t,row.run,freqs)
    except ValueError as e:
        if 'expected 54' in str(e):
            # re-run parse ignoring count check
            src=par.parse_output.__code__
            raise
        raise
    fixed+=f_rows
    (RUN/f'{row.run}.dat').unlink(); (out/f'{row.run}.out').write_text(t); (RUN/f'{row.run}.out').unlink()
df=pd.DataFrame(fixed).merge(man[['run','month','route_position_pct','offshore_nm','link_direction','scenario','tx_lat','tx_lon','rx_lat','rx_lon','path_km']],on='run')
df.to_csv(f'/home/claude/rev/voa/{name}_fixed.csv',index=False); print(name,len(df))
