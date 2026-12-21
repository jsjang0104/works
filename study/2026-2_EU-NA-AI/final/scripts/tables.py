"""Refresh the two report tables from the CSV, without touching analytical prose."""
import csv,re
from review import RESULT,ROOT
def rows(name):
    with (RESULT/(name+'.csv')).open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))
def replace(s,token,data):
    tag='<!-- '+token+' -->'
    end='<!-- /'+token+' -->'
    return re.sub(re.escape(tag)+'(?:.*?'+re.escape(end)+')?',lambda _:tag+'\n\n'+data+'\n\n'+end,s,flags=re.S)
def fmt(items):
    return '| '+' | '.join(str(x) for x in items)+' |'
def update():
    file=ROOT/'report.md'
    s=file.read_text()
    rows1=['| 오류 유형 | 한① | 한② | 한③ | 영① | 영② | 영③ |','|---|---:|---:|---:|---:|---:|---:|']
    rows1.extend(fmt(list(r.values())[1:]) for r in rows('types'))
    rows2=['| 번호 | 작품 | 한 H1 | H2 | H3 | 한 오류 | 영 H1 | H2 | H3 | 영 오류 |','|---:|---|:---:|:---:|:---:|---:|:---:|:---:|:---:|---:|']
    data=rows("poems")
    for i in range(30):
        a,b=data[2*i:2*i+2]
        assert a['언어']=='ko' and b['언어']=='en' and int(a['번호'])==i+1==int(b['번호'])
        line=[f"{i+1:02}",f"[{a['목록 번역명'].rstrip('†')}](viewer.html#{i+1}-ko)"]
        for p in [a,b]:
            line.extend({'Y':'○','N':'·','NA':'—'}[p[k]] for k in ('H1','H2','H3'))
            line.append('/'.join(p['오류'+k] for k in '①②③'))
        rows2.append(fmt(line))
    file.write_text(replace(replace(s,'TYPES','\n'.join(rows1)),'POEMS','\n'.join(rows2)))
if __name__=='__main__':update()
