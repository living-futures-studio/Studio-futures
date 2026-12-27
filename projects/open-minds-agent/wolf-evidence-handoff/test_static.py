"""Static HTML, local references, accessibility markup, contrast; not rendering."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

root=Path(__file__).resolve().parent
class Parse(HTMLParser):
    def __init__(self):
        super().__init__(); self.nodes=[]
    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))
p=Parse()
p.feed((root/'index.html').read_text())
nodes=p.nodes
ids=[a['id'] for _,a in nodes if 'id' in a]
count=0
def check(condition,msg):
    global count
    assert condition,msg
    count+=1
check(len(ids)==len(set(ids)),"unique ids")
check(sum(t=='h1' for t,a in nodes)==1,"single h1")
check(sum(t=='main' for t,a in nodes)==1,"landmark")
check(any(t=='html' and a.get('lang')=='en' for t,a in nodes),"language")
check(any(t=='meta' and a.get('name')=='viewport' and 'width=device-width' in a.get('content','') for t,a in nodes),"viewport")
check(sum(t=='fieldset' for t,a in nodes)==1 and sum(t=='legend' for t,a in nodes)==1,"radio group")
check(sum(t=='label' and a.get('class')=='option' for t,a in nodes)==3,"three option labels")
check({a.get('value') for t,a in nodes if t=='input' and a.get('name')=='verdict'}=={'confirmed','unknown','absent'},"answer values")
check(any(a.get('id')=='feedback' and a.get('role')=='status' and a.get('aria-live')=='polite' for _,a in nodes),"status semantics")
check(sum(t=='button' and 'data-perspective' in a for t,a in nodes)==3,"three perspective buttons")
check(sum(t=='button' and 'data-stage' in a for t,a in nodes)==2,"two stage buttons")
for tag,a in nodes:
    for attr in ("aria-labelledby","aria-describedby"):
        if attr in a:
            check(all(x in ids for x in a[attr].split()),"ARIA IDREF")
    if tag=='a' and a.get('href','').startswith('#'):
        check(a['href'][1:] in ids,"internal link")
    if tag in ('script','link'):
        ref=a.get('src') or a.get('href')
        if ref:
            check(not urlparse(ref).scheme and (root/ref).is_file(),"local script/style")
check(sum(t=='a' and a.get('href','').startswith('https://') for t,a in nodes)==5,"source links")
check(not any(t in ('img','iframe','video','audio') for t,a in nodes),"no external media")
css=(root/'styles.css').read_text()
check(':focus-visible' in css,"focus style present")
check('min-height:44px' in css,"44px target rule present")
check('flex-wrap:wrap' in css,"responsive wrap rule present")
def lum(hexcolor):
    values=[int(hexcolor[i:i+2],16)/255 for i in (0,2,4)]
    adjusted=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(v*w for v,w in zip(adjusted,(.2126,.7152,.0722)))
for fg,bg in [("202c28","f8f5ec"),("47584f","f8f5ec"),("ffffff","234d3c"),("234d3c","e2eee3"),("204f3c","fffdf8"),("204f3c","f8f5ec"),("202c28","fffdf8"),("202c28","e2eee3")]:
    high,low=sorted((lum(fg),lum(bg)),reverse=True)
    ratio=(high+.05)/(low+.05)
    check(ratio>=4.5,f"contrast {fg}/{bg}: {ratio:.2f}")
    print(f"Contrast #{fg} on #{bg}: {ratio:.2f}:1")
print(f"PASS: {count} static checks. No browser rendering or assistive technology verified.")
