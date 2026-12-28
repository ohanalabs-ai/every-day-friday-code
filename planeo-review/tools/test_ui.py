"""Optional Chromium QA with playwright and a temporary, empty browser profile."""
import os
from pathlib import Path
import sys, tempfile
from playwright.sync_api import sync_playwright
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'index.html'
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path(tempfile.mkdtemp())
out.mkdir(exist_ok=True)
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(src.parent)))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as api:
    browser=api.chromium.launch(headless=True,executable_path=os.getenv('CHROME'))
    p=browser.new_page(viewport={'width':1440,'height':1060})
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.on("dialog",lambda d:d.accept())
    p.goto(f"http://127.0.0.1:{server.server_port}/{src.name}")
    p.set_default_timeout(6000)
    def go(a):
        p.locator('[data-act="'+a+'"]').first.click()
    def snap(n):
        p.evaluate('Promise.all([...document.images].slice(0,9).map(i=>{i.loading="eager";return i.decode()}))')
        p.screenshot(path=out/(n+'.png'))
    snap('01-overview')
    go('go:1')
    snap('02-matrix')
    assert p.locator('tbody tr').count()==20
    go('go:2')
    assert p.locator('article').count()==108
    go('compare')
    snap('03-compare')
    go('zoom:0')
    p.keyboard.press('ArrowRight')
    go('close')
    p.locator('#filter').select_option('Friday')
    assert p.locator('article').count()==48
    go('go:3')
    snap('04-gallery')
    p.fill('#query','skillshare')
    p.locator('[data-act^="pin:"]').first.click()
    go('pins')
    assert p.locator('article').count()==1
    go('clear')
    p.select_option('#sub','Integration notes')
    assert '20 entries' in p.locator('#results').inner_text()
    go('pg:1')
    assert p.locator('article').count()==2
    go('go:4')
    snap('05-interview')
    go('weight:3')
    go('rating:0:3')
    go('rating:1:2')
    go('rating:2:1')
    p.fill('#note','<script>invalid()</script>')
    p.reload()
    go('go:4')
    assert p.locator('#note').input_value()=='<script>invalid()</script>'
    with p.expect_download() as info:go('export')
    ballot=info.value.path()
    go('switch')
    assert not p.locator('#note').input_value()
    go('go:5')
    p.locator('#file').set_input_files(str(ballot))
    p.wait_for_function("document.getElementById('notice').textContent.includes('Imported')")
    assert 'Waiting' in p.locator('.highlight').inner_text()
    p.evaluate("""() => {
      for(let b of ballots) b.votes.forEach((v,i)=>{v.w=i?2:3;v.r=[3,2,1]})
      ballots[1].votes[0].r[0]=-1;draw()
    }""")
    assert 'Friday leads' in p.locator('.highlight').inner_text()
    p.evaluate('ballots[1].votes[0].r=[0,0,0];draw()')
    assert 'No candidate' in p.locator('.highlight').inner_text()
    p.evaluate('ballots[1].votes[0].r=[3,2,1];draw()')
    assert 'Alma leads' in p.locator('.highlight').inner_text()
    with p.expect_download() as info:go('report')
    assert info.value.suggested_filename=='Planeo-decision.json'
    p.evaluate('ballots=[blank(),blank()];save();draw();document.getElementById("notice").textContent=""')
    snap('06-decision')
    go('go:0')
    p.reload()
    p.set_viewport_size({'width':390,'height':844})
    for i in range(8):
        go('go:'+str(i))
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),i
        if i in [0,4]:snap('mobile-'+str(i))
    p.set_viewport_size({'width':1260,'height':800})
    p.evaluate("""async()=>{for(let i=0;i<shots.length;i++){
     let el=new Image();el.src=source(i);await el.decode()
    }}""")
    p.goto(p.url.split('#')[0]+'#layouts')
    go('go:6')
    assert p.locator('article').count()==10
    go('fit:goal:0')
    go('fit:motion:0')
    go('fit:density:2')
    p.set_viewport_size({'width':1320,'height':1400})
    snap('07-layouts')
    assert p.locator('[data-act^="native:"]').count()==7
    p.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))")
    go('native:planeo')
    assert 'native test' in p.locator('#zoom').inner_text()
    go('close')
    go('selectLayout:afterhours:afterhours-folders')
    assert 'afterhours-folders' in p.locator('.cli').inner_text()
    with p.expect_download() as info:go('saveFit')
    import json
    assert json.loads(info.value.path().read_text())['chosen']['layout']=='afterhours-folders'
    p.reload()
    assert 'afterhours-folders' in p.locator('.cli').inner_text()
    go('allLayouts')
    assert '966 entries' in p.locator('#results').inner_text()
    assert p.evaluate('gallery.filter(g=>g.review).length')==45
    assert p.evaluate('gallery.filter(g=>g.preview && g.type==="layout").length')==915
    p.locator('[data-act^="nominate:"]').first.click()
    assert 'extra gallery nomination' in p.locator('#main').inner_text().lower()
    with p.expect_download() as info:go('saveFit')
    report=json.loads(info.value.path().read_text())
    assert report['galleryNomination']['requiresReview'] and report['chosen']['layout']=='afterhours-folders'
    go('unnominate')
    assert p.evaluate("layoutReport().galleryNomination===null")
    go('go:7')
    for j in range(5):
        go('diagram:'+str(j))
        frame=p.frame_locator('#diagramFrame')
        frame.locator('svg').first.wait_for(state='attached')
        p.wait_for_timeout(350)
        assert frame.locator('svg').count()>0
        p.screenshot(path=out/f'08-diagram-{j}.png')
    assert not errors,errors
    print('PASS | 8 desktop and mobile pages | 108 images decoded | compare, shortlist, 2 voters, storage, transfer, veto, report | 10 layout profiles, 966 nominations eligible | 7 native Herdr captures | 5 diagrams')
    browser.close()
