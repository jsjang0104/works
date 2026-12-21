"""Build a local, versioned source manifest from corpus_list.md (Python 3.10+)."""
import argparse, hashlib, html, json, re, subprocess, time
from pathlib import Path
from urllib.parse import urlparse, urldefrag

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache"
TEXTS = ROOT / "texts"

def entries():
    items = []
    for row in (ROOT / "corpus_list.md").read_text(encoding="utf-8").splitlines():
        if not re.match(r'^\d+\.', row):
            continue
        n, de, ko, link = re.search(r'^(\d+)\..*?〈(.+?) \((.*?)\)〉.*?\[독일어 원문[^\]]*\]\((https://[^)]+)\)',row).groups()
        url = urldefrag(link)[0]
        assert urlparse(url).netloc in ('www.deutschelyrik.de','www.hamburg.de')
        id = int(n)
        f = CACHE / f"{id:02d}{'.pdf' if id == 23 else '.html'}"
        items.append((id,de,ko,link,url,f))
    assert [x[0] for x in items] == list(range(1,31))
    return items

def fetch():
    CACHE.mkdir(exist_ok=True)
    for n,de,ko,link,url,f in entries():
        if f.exists() and f.stat().st_size:
            continue
        tmp=f.with_suffix(".part")
        result=subprocess.run(["curl","--proto","=https","--proto-redir","=https","-fsSL","--retry","2",
                               "--max-time","45",url,"-o",str(tmp)])
        if result.returncode:
            print(n,"download failed",flush=True)
        else:
            tmp.replace(f)
            print(n, de, f.stat().st_size,flush=True)
        time.sleep(.35)

def extract(n, title, f):
    if n==23:
        pages=subprocess.check_output(["pdftotext","-layout",str(f),"-"],text=True).split("\f")
        matches=[(i,p) for i,p in enumerate(pages,1) if title in p and 'Theben?' in p]
        assert len(matches)==1
        number,page=matches[0]
        assert page.strip().startswith("2") and "Werkausgabe" in page
        body=page.split(title)[1].split("Werkausgabe")[0].strip()
        print(f"PDF p.{number}, printed page 2")
    else:
        area=f.read_text().split('<main')[-1].split('<nav')[0]
        page_title=html.unescape(re.search(r"<h1>(.*?)</h1>",area,re.S)[1]).strip('\ufeff ')
        assert page_title==title, (page_title,title)
        assert re.search(r'Bert(olt)? Brecht',area)
        pars=re.findall(r'<p\b[^>]*>(.*?)</p>',area,re.S)
        start=max(i for i,para in enumerate(pars) if 'Aufnahme' in para)
        body="<br><br>".join(pars[start+1:])
        body=re.sub(r"[\r\n\t]+"," ",body)
        body=re.sub(r"<br\s*/?>","\n",body,flags=re.I)
        body=html.unescape(re.sub(r"<[^>]+>","",body))
    body='\n'.join(" ".join(row.split()) for row in body.splitlines()).strip()
    body=re.sub("\n{3,}","\n\n",body)
    assert body and not any(word in body for word in ["Aufnahme","Bertolt Brecht","Werkausgabe","http:","�","<br"])
    return body

def build():
    TEXTS.mkdir(exist_ok=True)
    data=[]
    for n,de,ko,link,url,f in entries():
        body=extract(n,de,f)
        layout=[0, None]
        lines=[de]
        for row in body.splitlines():
            if not row:
                layout.append(None)
            elif re.fullmatch(r"[IVX]+|[0-9]+\.?",row):
                layout.append(row)
            else:
                layout.append(len(lines))
                lines.append(row)
        txt=de+"\n\n"+body+"\n"
        (TEXTS/f"{n:02}.de.txt").write_text(txt,encoding="utf8")
        data.append(dict(id=n,title=de,ko=ko,source=link,lines=lines,layout=layout,
                         file_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                         text_sha256=hashlib.sha256(txt.encode()).hexdigest()))
        print(f"{n:02} {len(lines)-1:>3} {de} | {lines[1]} ... {lines[-1]}", [x for x in layout if isinstance(x,str)])
    (TEXTS/"corpus.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    size=sum(len(p["lines"]) for p in data)
    print("body:",size-len(data),"titles included:",size,"calls:",len(data)*2+size*4)

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("fetch","build"))
    a=p.parse_args()
    {"fetch":fetch,"build":build}[a.action]()
