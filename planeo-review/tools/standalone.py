"""Inline all trusted local scripts, styles and unique screenshots for offline distribution."""
import base64
import json
from pathlib import Path
import re
import sys
base=Path(__file__).resolve().parents[1]
html=(base/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="app.css">','<style>'+(base/'app.css').read_text()+'</style>')
data=json.loads((base/'screens.js').read_text().removeprefix('window.shots=').rstrip(';\n'))
images=['data:image/png;base64,'+base64.b64encode((base/r['path']).read_bytes()).decode('ascii') for r in data]
def inline(match):
    name=match[1]
    js=(base/name).read_text()
    if name=='screens.js':
        js+='window.embedded='+json.dumps(images)+';\n'
    assert '</script' not in js.lower()
    return '<script>'+js+'</script>'
html=re.sub(r'<script src="([^"]+)"></script>',inline,html)
Path(sys.argv[1]).write_text(html)
