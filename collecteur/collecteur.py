#!/usr/bin/env python3
"""Lit les flux marchands autorisés (CSV ou XML), garde l'offre la moins chère et écrit ../gpuvora-atelier/prices.js"""
import csv,io,json,os,sys,time,urllib.request,xml.etree.ElementTree as ET
os.chdir(os.path.dirname(os.path.abspath(__file__)))
cache={}
def rows(s):
    data=urllib.request.urlopen(s['url'],timeout=30).read().decode(s.get('encoding','utf-8-sig'))
    if s['format']=='xml': return [{e.tag:(e.text or '') for e in it} for it in ET.fromstring(data).iter(s['item_tag'])]
    return list(csv.DictReader(io.StringIO(data),delimiter=s.get('delimiter',';')))
def offers(s,cards):
    c=s['columns'];out=[]
    for r in rows(s):
        keys=cards.get(r.get(c['ean'],'').strip())
        if not keys: continue
        if r.get(c.get('stock',''),'1').strip().lower() in ('0','false','non'):
            out+=[(k,None) for k in keys];continue
        try: price=float(r[c['price']].split()[0].replace(',','.'))+float(r.get(c.get('shipping',''),'').replace(',','.') or 0)
        except (ValueError,KeyError,IndexError): continue
        url=r.get(c['link'],'')
        cond={'used':'Occasion','refurbished':'Reconditionné'}.get(r.get(c.get('condition',''),'').lower(),'Neuf')
        if price>0 and url.startswith('https://'):
            out+=[(k,{'price':round(price,2),'shop':s['name'],'url':url,'condition':cond}) for k in keys]
    return out
def reel():
    base='https://labonneconfig.fr/'
    req=urllib.request.Request(base+'indice-prix-gpu-cpu.csv',headers={'User-Agent':'GPUVORA'})
    rows_=[r for r in csv.DictReader(io.StringIO(urllib.request.urlopen(req,timeout=30).read().decode('utf-8-sig'))) if r['type']=='plancher' and r['famille']=='gpu']
    last=max(r['mois'] for r in rows_);series={}
    for r in rows_: series.setdefault(r['serie'],[]).append(r)
    out={}
    for key,l in series.items():
        e=l[-1]
        if e['mois']!=last or int(e['jours_de_releve'])<5 or not e['page'].startswith(base): continue
        name=e['libelle'].lower().replace(' 8 go','')
        name=name.replace(' 16 go',' 16 gb' if '5060 ti' in name else '')
        if key=='gpu:rx-9060-xt@8': continue
        out[name]={'mois':[x['mois'] for x in l],'v':[float(x['valeur']) for x in l],'min':float(e['plancher_min_du_mois_eur']),'date':e['date_plancher_min'],'url':e['page']}
    if not out: raise ValueError('aucun prix')
    today=time.strftime('%Y-%m-%d')
    jours=json.load(open('jours.json')) if os.path.exists('jours.json') else {}
    for k,v in out.items(): jours.setdefault(k,{})[today]=v['v'][-1]
    json.dump(jours,open('jours.json','w'))
    open('../gpuvora-atelier/reels.js.tmp','w',encoding='utf-8').write('window.GV_REEL='+json.dumps(out)+";\nwindow.GV_MAJ='"+today+"';window.GV_JOURS="+json.dumps(jours)+';')
    os.replace('../gpuvora-atelier/reels.js.tmp','../gpuvora-atelier/reels.js')
    print(len(out),'modèles mis à jour (LaBonneConfig)')
def cycle():
    try:
        if '--once' in sys.argv or time.time()-cache.get('_reel',0)>=86400: reel();cache['_reel']=time.time()
    except Exception as e: print('Indice ignoré :',type(e).__name__)
    cfg=json.load(open('sources.json',encoding='utf-8'));now=int(time.time())
    for s in cfg['sources']:
        old=cache.get(s['name'])
        if old and now-old[0]<s.get('every_seconds',3600): continue
        try: cache[s['name']]=(now,offers(s,cfg['cards']))
        except Exception as e:
            cache.pop(s['name'],None);print('Source ignorée :',s['name'],type(e).__name__)
    best,low,cond_best,oos={},{},{},set()
    for _,l in (v for k,v in cache.items() if k!="_reel"):
        for k,o in l:
            if o is None: oos.add(k);continue
            if k not in best or o['price']<best[k]['price']: best[k]=o
            per=cond_best.setdefault(k,{})
            if o['condition'] not in per or o['price']<per[o['condition']]['price']: per[o['condition']]=o
            j=(k,o['condition']);low[j]=min(low.get(j,o['price']),o['price'])
    best={k:dict(o,by=cond_best[k]) for k,o in best.items()}
    hist=json.load(open('historique.json')) if os.path.exists('historique.json') else {}
    for (k,cond),price in low.items():
        h=hist.setdefault(k,{}).setdefault(cond,[])
        if not h or h[-1][1]!=price or now-h[-1][0]>=86400: h.append([now,price])
    for path,text in (('historique.json',json.dumps(hist)),('../gpuvora-atelier/prices.js','window.GV_PRICES='+json.dumps({'updated':now,'offers':best,'rupture':sorted(oos-set(best)),'history':hist})+';')):
        open(path+'.tmp','w',encoding='utf-8').write(text);os.replace(path+'.tmp',path)
    print(time.strftime('%H:%M:%S'),len(best),'carte(s) avec un prix')
while True:
    cycle()
    if '--once' in sys.argv: break
    time.sleep(60)
