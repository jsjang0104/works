"""Additional quality checks. Keep language and format indicators distinct from ratings."""
from collections import Counter
import json, csv, re
from review import *
def audit():
    poems=corpus()
    flags=[]
    coverage=[]
    for lang in TARGET:
        for c in [1,2,3]:
            group=[]
            for k,b in jobs(poems):
                if k.split("_")[1:3]!=[lang,str(c)]: continue
                r=read(k,b)
                t=validate(r)
                assert r.get("provider")=="Upstage"
                src=b['messages'][1]['content'].strip()
                no_ko=lang=="ko" and re.search("[가-힣]",t) is None
                copied=t==src
                multiline=c!=1 and "\n" in t
                if no_ko or copied or multiline:
                    flags.append([k,copied,"" if lang!="ko" else no_ko,multiline,src,t])
                group.append((copied,no_ko,multiline,r['usage']))
            coverage.append([lang,c,len(group),sum(x[0] for x in group),sum(x[1] for x in group) if lang=='ko' else '',sum(x[2] for x in group) if c!=1 else '',
                             *[round(sum(x[-1][k] for x in group),9) for k in ('prompt_tokens','completion_tokens','cost')]])
    writecsv(RESULT/'checks.csv',['언어','조건','요청','원문 완전 동일','완성형 한글 없음','단일행에 여러 줄','입력 토큰','출력 토큰','USD'],coverage)
    writecsv(OUT/'flagged_calls.csv',['ID','원문 완전 동일','한글 없음','여러 줄','요청 본문','원응답'],flags)
    writecsv(RESULT/'corpus.csv',['ID','독일어 제목','한국어 목록명','원문 URL','본문 행수','독일어 원문 SHA256','다운로드 SHA256'],
             [[p['id'],p['title'],p['ko'],p['source'],len(p['lines'])-1,p['text_sha256'],p['file_sha256']] for p in poems])
    print('coverage',coverage)
    print('cost',round(sum(r[-1] for r in coverage),9))
    print("total",sum(r[2] for r in coverage))
    print("german line alignment",[(p["id"],lang) for p in poems for lang in TARGET if
              sum(bool(s.strip()) for s in (OUT/f"{p['id']:02}.{lang}.c1.txt").read_text().splitlines())!=sum(i is not None for i in p["layout"])])
    totals=json.loads((RESULT/'summary.json').read_text())
    for lang in TARGET:
        rows=[a for a in csv.DictReader((RESULT/'poems.csv').open(encoding='utf-8-sig')) if a['언어']==lang]
        for key,col in [('h1','H1'),('h2','H2'),('h3','H3'),('h3_without_other','기타 제외 H3')]:
            assert [int(z['번호']) for z in rows if z[col]=='Y']==totals[lang][key]
        for k in ['h1','h2','h3']:
            assert set(totals['both'][k])==set(totals["ko"][k])&set(totals["en"][k])
    cells=list(csv.DictReader((RESULT/'errors.csv').open(encoding='utf-8-sig')))
    assert all(a['판정 이유'].strip() for a in cells)
    print("annotated issue sites",len(set(a['문제 ID'] for a in cells)),"errors",len(cells))
if __name__=='__main__': audit()
