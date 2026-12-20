from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re,csv
root=Path(__file__).parent.resolve()
class Doc(HTMLParser):
 def __init__(self):super().__init__();self.h=0;self.t=0;self.desc=0;self.refs=[];self.ids=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='h1': self.h+=1
  if tag=='title': self.t+=1
  if tag=='meta' and a.get('name')=='description' and a.get('content'): self.desc+=1
  if a.get('id'):
   assert a['id'] not in self.ids
   self.ids.add(a['id'])
  if tag in {'a','link','img'}:self.refs.extend(a[k] for k in ('href','src') if k in a)
  if tag=='img':assert a.get('alt')
def local(file, ref):
 u=urlsplit(ref)
 return ((file.parent/u.path).resolve() if u.path else file),u.fragment
htmls=list((root/'site').rglob('*.html'))
docs={}
for f in htmls:
 d=Doc();d.feed(f.read_text());docs[f]=d
 assert (d.h,d.t,d.desc)==(1,1,1), f
count=0
for f,d in docs.items():
 for ref in d.refs:
  if re.match(r'^https://',ref):continue
  p,fragment=local(f,ref)
  assert root in p.parents and p.is_file(),(f,ref)
  if fragment and p in docs:assert fragment in docs[p].ids,(f,ref)
  count+=1
mds=list((root/'guides').glob('*/*.md'))
guides=[f for f in mds if f.name!='README.md']
assert len(guides)==50 and len(htmls)==138
for f in [root/'README.md',root/'MAINTAINERS.md',*mds]:
 for ref in re.findall(r'\]\(([^\s)]+)\)',f.read_text()):
  if ref.startswith('https://'):continue
  p,_=local(f,ref);assert p.is_file(),(f,ref)
assert len({f.read_text().splitlines()[0] for f in guides})==50
for f in (root/'worksheets').glob('*.csv'):
 with f.open() as h:
  rows=list(csv.reader(h));assert len(rows)>1 and {len(r) for r in rows}=={len(rows[0])}, f
print(f'Validated {len(guides)} distinct Markdown guides, {len(htmls)} HTML pages, {count} local HTML targets, Markdown links, accessible image alt text, and 3 worksheet CSVs.')

# Verify the public URL space independently of filesystem-relative links.
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
base = 'https://unitedsystemsagency.github.io/contractor-field-guide/'
site = root / 'site'
expected = {base + f.relative_to(site).as_posix().removesuffix('index.html'): f for f in htmls}
class Metadata(HTMLParser):
 def __init__(self):
  super().__init__()
  self.canonical = []
  self.description = []
 def handle_starttag(self, tag, attrs):
  a = dict(attrs)
  if tag == 'link' and a.get('rel') == 'canonical':
   self.canonical.append(a['href'])
  if tag == 'meta' and a.get('name') == 'description':
   self.description.append(a['content'])

descriptions, titles = set(), set()
seen, queue = set(), [site/'index.html']
while queue:
 f = queue.pop()
 if f in seen: continue
 seen.add(f)
 text = f.read_text()
 meta = Metadata()
 meta.feed(text)
 assert len(meta.canonical) == 1 and expected[meta.canonical[0]] == f, f
 assert len(meta.description) == 1 and 0 < len(meta.description[0]) <= 160, f
 descriptions.add(meta.description[0])
 titles.add(re.search(r'<title>(.+?)</title>', text)[1])
 if f.name != 'index.html' and f.is_relative_to(site/'guides'):
  assert 'They do not report client results' in text, f
 for ref in docs[f].refs:
  dest = urljoin(meta.canonical[0], ref)
  if urlsplit(dest).netloc != urlsplit(base).netloc: continue
  assert dest.startswith(base), (f, ref)
  path = site / urlsplit(dest[len(base):]).path
  if path.is_dir(): path /= 'index.html'
  assert path.is_file(), (f, path)
  if path in docs: queue.append(path)
assert seen == set(htmls) and len(descriptions) == len(titles) == 138
locs = [e.text for e in ET.parse(site/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert sorted(locs) == sorted(expected)
assert 'Sitemap: '+base+'sitemap.xml' in (site/'robots.txt').read_text().splitlines()
assert {f for f in site.rglob('*') if f.is_file()} == seen | {site/x for x in ['assets/style.css','assets/lead-journey.svg','sitemap.xml','robots.txt','.nojekyll']}
print('Verified 138 reachable project pages, unique metadata, canonical URLs, sitemap, robots and release file list.')

headings=set()
for f in htmls:
 page=f.read_text()
 assert '<html lang="en">' in page and '<main id="content">' in page
 assert 'href="#content"' in page and 'name="viewport"' in page
 h=re.search(r'<h1>(.*?)</h1>',page)[1]
 assert h.strip() and h not in headings, f
 headings.add(h)
 assert 'noindex' not in page and 'nofollow' not in page
 for link in re.findall('<a [^>]*>(.*?)</a>',page):
  assert re.sub('<[^>]*>', '', link).strip(), f
for section,total in [('cities',30),('trades',50)]:
 pages=[p for p in (site/section).glob('*.html') if p.name!='index.html']
 assert len(pages)==total
 paragraphs=set()
 for f in pages:
  page=f.read_text().split('<article>')[1].split('</article>')[0]
  if section=='cities':
   assert len(re.findall('href="https://',page))==1 and 'Worked example' in page
  else:
   assert all(x in page for x in ('What to ask','What can go wrong','How to handle it','What to measure'))
  for paragraph in re.findall(r'<p>([^<]+)</p>',page):
   assert paragraph not in paragraphs, f
   paragraphs.add(paragraph)
print('Checked unique headings, skip links, 30 sourced cities and 50 trade workflows.')
