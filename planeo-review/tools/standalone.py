"""Inline all trusted local scripts, styles and unique screenshots for offline distribution."""
import base64
from html import escape
import json
from pathlib import Path
import re
import sys
base=Path(__file__).resolve().parents[1]
html=(base/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="app.css">','<style>'+(base/'app.css').read_text()+'</style>')
data=json.loads((base/'screens.js').read_text().removeprefix('window.shots=').rstrip(';\n'))
images=['data:image/png;base64,'+base64.b64encode((base/r['path']).read_bytes()).decode('ascii') for r in data]
notices=sorted((base/'studio').glob('*-LICENSE.txt'))+sorted((base/'intelligence/notices').glob('*'))
credits=''.join('<h3>'+escape(str(f.relative_to(base)))+'</h3><pre style="white-space:pre-wrap;overflow-wrap:anywhere">'+escape(f.read_text())+'</pre>' for f in notices)
html=html.replace('</footer>','</footer><details class="wrap"><summary>Third-party notices and preview credits</summary>'+credits+'</details>')
def inline(match):
    name=match[1]
    js=(base/name).read_text()
    if name=='screens.js':
        js+='window.embedded='+json.dumps(images)+';\n'
    if name=='intelligence/index.js':
        docs={p.stem:p.read_text() for p in (base/'intelligence/views').glob('*.html')}
        js+='window.docs='+json.dumps(docs).replace('<',chr(92)+'u003c')+';\n'
    if name=='studio/layouts.js':
        native={p.stem:'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode('ascii') for p in (base/'herdr/screens').glob('*.png')}
        js+='window.nativeExamples='+json.dumps(native)+';\n'
        previews={p.stem:'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode('ascii') for p in (base/'studio').glob('*.png')}
        js+='window.presetImages='+json.dumps(previews)+';\n'
    assert '</script' not in js.lower()
    return '<script>'+js+'</script>'
html=re.sub(r'<script src="([^"]+)"></script>',inline,html)
Path(sys.argv[1]).write_text(html)
