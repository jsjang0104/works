"""Build plain, offline HTML for the report and an interactive, local concordance."""
import csv, re, json, html
from pathlib import Path
from review import ROOT,RESULT,OUT,REVIEW,corpus,assemble,table

def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def inline(s):
    t=html.escape(s)
    t=re.sub(r'\[(.*?)\]\((.*?)\)',r'<a href="\2">\1</a>',t)
    t=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',t)
    return t

def article():
    lines=(ROOT/'report.md').read_text().splitlines()
    out=[]
    i=0
    while i<len(lines):
        t=lines[i]
        if not t.strip() or t.startswith("<!--"):
            i+=1
            continue
        if t.startswith("|"):
            rows=[]
            while i<len(lines) and lines[i].startswith("|"):
                rows.append([col.strip() for col in lines[i].strip("|").split("|")])
                i+=1
            assert len({len(row) for row in rows})==1
            out.append('<div class="scroll"><table><thead><tr>'+''.join('<th>'+inline(c)+'</th>' for c in rows[0])+'</tr></thead><tbody>')
            for row in rows[2:]:
                out.append('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in row)+'</tr>')
            out.append('</tbody></table></div>')
            continue
        if t.startswith("- "):
            out.append("<ul>")
            while i<len(lines) and lines[i].startswith("- "):
                out.append("<li>"+inline(lines[i][2:])+"</li>")
                i+=1
            out.append("</ul>")
            continue
        i+=1
        if t.startswith("#"):
            level=len(t.split()[0])
            out.append(f'<h{level}>'+inline(t[level+1:])+f'</h{level}>')
        else:out.append('<p>'+inline(t)+'</p>')
    return "\n".join(out)

def build():
    p=Path(__file__).parent
    css=(p/"style.css").read_text()
    report=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>시 전체를 읽을 때와 한 행씩 읽을 때 | 브레히트 번역 실험</title><style>{css}</style></head>
<body><main class="article"><header>번역 연구　 /　 BERTOLT BRECHT　 ·　 30 POEMS</header>{article()}</main></body></html>'''
    (ROOT/'report.html').write_text(report)
    poems=corpus()
    summary=json.loads((RESULT/'summary.json').read_text())
    detail=json.loads((RESULT/'details.json').read_text())
    errors=read(RESULT/'errors.csv')
    independent=read(OUT/'lines.csv')
    sentences=read(RESULT/'sentences.csv')
    obj=[]
    for poem in poems:
        n=poem['id']
        item=dict(n=n,title=poem['title'],ko=poem['ko'].rstrip("†"),url=poem["source"].replace("#page=2","#page=4") if n==23 else poem["source"],
                  lines=poem["lines"],layout=poem["layout"],target={})
        for lang in ("ko","en"):
            st=detail[f"{n:02}-{lang}"]
            docs=[(OUT/f"{n:02}.{lang}.c{c}.txt").read_text().rstrip() for c in (1,2,3)]
            subset=lambda rows:[r for r in rows if r['작품']==str(n) and r['언어']==lang]
            found={}
            for row in subset(errors):
                found[row['문제 ID']]=[row[k] for k in ('원문행','발생 조건','오류 유형','판정 이유','원문')]
            segs=[[r[k] for k in ['시작','끝','①','②','③']] for r in subset(sentences)]
            assert sum(len(e[1]) for e in found.values())==sum(st["errors"])
            target="한국어 " if lang=="ko" else "영어 "
            lineouts=[[r[target+c] for r in independent if int(r["작품"])==n] for c in ("②","③")]
            assert all(assemble(poem,seq)==doc for seq,doc in zip(lineouts,docs[1:],strict=True))
            item["target"][lang]=dict(st=st,docs=docs[:1],parts=lineouts,issues=list(found.values()),segs=segs)
        obj.append(item)
    data=json.dumps(dict(items=obj,summary=summary,types=table("types")),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    template=(p/'viewer.template.html').read_text()
    page=template.replace("/*STYLE*/",css).replace('/*DATA*/',data)
    assert 'sk-or-v1-' not in report+page
    (ROOT/'viewer.html').write_text(page)
    print('HTML report + comparison',len(obj),'poems',len(errors),'error records')
if __name__=='__main__':build()
