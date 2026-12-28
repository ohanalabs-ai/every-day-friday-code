"""Validate the portable review without starting an app, accessing a network or executing JavaScript."""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parents[1]
def require(test,message):
    if not test: raise ValueError(message)
def js(file,key):
    data=(root/file).read_text()
    prefix="window."+key+"="
    require(data.startswith(prefix) and data.strip().endswith(';'),file)
    return json.loads(data[len(prefix):].strip()[:-1])
def verify(file,digest):
    path=(root/file).resolve()
    require(path.is_relative_to(root),file)
    require(hashlib.sha256(path.read_bytes()).hexdigest()==digest,file)
shots=js('screens.js','shots')
require(Counter(s['product'] for s in shots)=={'Alma':26,'Friday':48,'Compozy':34},"screenshot inventory")
require(len(set(s['sha'] for s in shots))==108,"duplicate index")
for shot in shots:
    for file in [shot['path']]+shot['aliases']:verify(file,shot['sha'])
print('PASS 108 screenshot digests and',sum(len(s['aliases']) for s in shots),'duplicate captures')
gallery=js('catalog/gallery.js','gallery')
require(Counter(g['type'] for g in gallery)=={'mod':1941,'layout':966},"gallery")
require(all(sum(g['points'])==g['score'] and 0<=g['score']<=100 for g in gallery),'screening')
require(sum(bool(g['review']) for g in gallery)==45,'recipes')
for file,kind in [('all-layouts','layout'),('all-mods','mod'),('ranking',None)]:
    with (root/'catalog'/(file+'.csv')).open(newline='') as src:
        rows=list(csv.DictReader(src))
    require([r['url'] for r in rows]==[g['url'] for g in gallery if kind is None or g['type']==kind],file)
layouts=js('studio/layouts.js','presets')
require(len(layouts)==10 and sum(len(l['files']) for l in layouts)==12,"layout variants")
for item in layouts:
    require(any(g['review']==item['recipe'] and g['repo']==item['repo'] for g in gallery),item['name'])
    if item['preview']:
        verify(item['preview'],item['digest'])
        require((root/'studio'/(item['id']+'-LICENSE.txt')).exists(),item['id'])
for name in ('main','terminals','planeo','boutique','office-full','orrery','darkroom'):
    require((root/'herdr/screens'/(name+'.png')).read_bytes().startswith(b'\x89PNG'),name)
print('PASS 2,907 listings, 3 CSV exports, 45 recipe records, 12 variants, 7 native captures')
index=js('intelligence/index.js','diagrams')
require(index==json.loads((root/'intelligence/index.json').read_text()),'diagram index')
require([item['id'] for item in index]==['desk','pr','impact','bug','handoff'],'diagrams')
for item in index:
    name=item['id']
    verify('intelligence/src/'+name+'.json',item['source'])
    verify('intelligence/views/'+name+'.html',item['html'])
    for e in item['evidence']:verify(e['file'],e['sha256'])
print('PASS five Archify diagram input, output and source evidence digests')
