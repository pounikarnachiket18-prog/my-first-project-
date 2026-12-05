src=open('brief.py').read()
over='''
body{color:#222}
h1{color:#222 !important} h2{color:#222 !important}
.nm{background:#FFF176 !important;font-weight:600;border-radius:2px}
.dt,.en{background:none !important;font-weight:600;padding:0}
.lbl{color:#333 !important}
.legend{border:1px solid #ccc !important;border-radius:4px;background:#fff}
.card{border:1px solid #D6D6D6 !important;border-radius:4px;background:#fff}
.ct{background:#F6F6F6 !important;color:#111}
.wk{background:none !important;color:#888 !important;font-weight:normal;font-size:7.5pt}
.st{background:#F6F6F6 !important;border-left:3px solid #C8C8C8 !important;font-weight:normal;color:#444}
.tier{background:#455A64 !important;font-size:12.5pt;padding:8px 12px;border-radius:4px}
td{border:1px solid #ccc !important} td:first-child{background:#F6F6F6 !important}
'''
src=src.replace("css2=css+'''","css2=css+'''"+over.replace("'''",""),1)
# move overrides to the end of the stylesheet so they win
src=src.replace("H=[f'<!DOCTYPE","css2=css2+'''"+over+"'''\nH=[f'<!DOCTYPE",1)
old_leg=src[src.index('<div class="legend">'):src.index('<b>How to retain it:</b>')]
src=src.replace(old_leg,'<div class="legend"><span class="nm">Yellow</span> = numbers and amounts to memorise &nbsp;·&nbsp; <b>Bold</b> = names, places, dates, themes &nbsp;·&nbsp; 📌 = static topic to revise with it<br>\n',1)
src=src.replace("open('brief.html','w')","open('simple.html','w')")
src=src.replace("  return pts","  pts=[p for p in pts if p.strip() not in ('Applicable','')]\n  return pts",1)
exec(src)
