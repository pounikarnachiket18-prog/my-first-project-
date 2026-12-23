"""Pack the CC0 MakeHuman data (npm: ara3d-data, assets/) into assets/human/. usage: human_prep.py ASSETS_DIR"""
import sys,json,struct,gzip,shutil,os,numpy as np
A=sys.argv[1].rstrip('/')+'/'; O=os.path.dirname(os.path.abspath(__file__))+'/../assets/human/'; TY={'Uint32Array':np.uint32,'Uint16Array':np.uint16,'Uint8Array':np.uint8,'Float32Array':np.float32}
def rd(n):
    b=gzip.decompress(open(A+n+'.pack','rb').read()); L=struct.unpack('<I',b[4:8])[0]; j=json.loads(b[8:8+L]); o=(8+L+3)//4*4
    return j['meta'],{a['name']:np.frombuffer(b,TY[a['type']],a['length'],o+a['offset']) for a in j['arrays']}
M,B=rd('base'); T,D=rd('targets'); P=B['positions'].reshape(-1,3).astype(np.float64)
def tgt(n,w,X):
    a,l,s=T['targets'][n]; q=slice(a,a+l); i=D['idx'][q]
    for k,c in enumerate('xyz'): X[i,k]+=w*s*(D[c+'lo'][q].astype(np.int32)+256*D[c+'hi'][q].astype(np.int8).astype(np.int32))
body={}
for name,mix in dict(a=(('caucasian',.55),('asian',.25),('african',.2)),b=(('caucasian',.35),('asian',.35),('african',.3))).items():
    X=P.copy()
    for r,w in mix: tgt(f'macrodetails/{r}-male-young',w*.62,X); tgt(f'macrodetails/{r}-male-old',w*.38,X)
    u=[k for k in T['targets'] if k.startswith('macrodetails/universal-male-young-')]
    tgt('macrodetails/universal-male-young-averagemuscle-averageweight',.25,X); tgt('macrodetails/universal-male-young-maxmuscle-averageweight',.75,X); body[name]=X.astype(np.float32)
bn=[b['name'] for b in M['bones']]; heads=np.array([[body[k][M['joints'][b['name']+'____head']].mean(0) for b in M['bones']] for k in('a','b')],np.float32)
np.savez_compressed(O+'base.npz',a=body['a'],b=body['b'],bones=bn,heads=heads,**{k:v for k,v in B.items() if k!='positions'})
for n in('outfit_male_casualsuit01','outfit_male_casualsuit03','outfit_male_casualsuit04','outfit_male_casualsuit06','outfit_male_worksuit01','shoes_shoes02','shoes_shoes04','hair_short02','hair_short03','hair_short04','eyes_high-poly','eyebrows_eyebrow001','eyebrows_eyebrow006'):
    m,d=rd('proxies/'+n); t=m.get('material',{}); np.savez_compressed(O+n+'.npz',scale=np.array(m['scale'],np.float64),diffuse=t.get('diffuse') or '',normal=t.get('normal') or '',**d); print(n,t.get('diffuse'),t.get('normal'),t.get('alpha'))
    for q in(t.get('diffuse'),t.get('normal')):
        if q and os.path.exists(A+'textures/'+q): shutil.copy(A+'textures/'+q,O)
for q in('skin_young_asian_male.jpg','skin_middleage_caucasian_male.jpg','eyes_darkbrown.png'): shutil.copy(A+'textures/'+q,O)
shutil.copy(A+'LICENSE.txt',O+'LICENSE.txt')
