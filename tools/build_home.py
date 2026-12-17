"""Build the home rotation from Lightroom exports tagged Web.

Usage: python3 tools/build_home.py <2400 px folder> <5000 px folder>
Copies Web-tagged exports into images/home and images/full and rewrites WORKS in index.html.
"""
import glob, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from caption import caption, xmp_text
from PIL import Image

small, large = sys.argv[1], sys.argv[2]
for d in ('images/home', 'images/full'):
    for f in glob.glob(d + '/*.jpg'): os.remove(f)
works = []
for f in sorted(glob.glob(os.path.join(small, '*.jpg'))):
    x = Image.open(f).info.get('xmp', b'')
    x = x.decode('utf-8', 'replace') if isinstance(x, bytes) else x
    m = re.search(r'<dc:subject>(.*?)</dc:subject>', x, re.S)
    kws = re.findall(r'<rdf:li>(.*?)</rdf:li>', m.group(1)) if m else []
    if 'Web' not in kws and not os.environ.get('ALL'):
        print('skip, not tagged Web:', os.path.basename(f)); continue
    name = os.path.basename(f)
    shutil.copy(f, 'images/home/' + name)
    full = os.path.join(large, name)
    if os.path.exists(full): shutil.copy(full, 'images/full/' + name)
    c = caption(f); aid = re.search(r'Art ID: ([^<"]*)', x)
    works.append({'src': 'images/home/' + name,
                  'full': ('images/full/' if os.path.exists(full) else 'images/home/') + name,
                  'title': c['title'], 'year': c['year'], 'medium': c['medium'], 'size': c['size'],
                  'id': aid.group(1).strip() if aid else name})
for f in glob.glob('images/home/*') + glob.glob('images/full/*'): os.chmod(f, 0o644)
t = open('index.html').read()
s = t.index('var WORKS = ['); e = t.index('];', s) + 2
t = t[:s] + 'var WORKS = ' + json.dumps(works, ensure_ascii=False) + ';' + t[e:]
open('index.html', 'w').write(t)
for w in works: print(w['id'], '|', w['title'], '|', w['medium'])
