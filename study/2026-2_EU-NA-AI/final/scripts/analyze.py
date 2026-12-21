"""Resolve masked assessments. Count distinct errors per poem, language and condition."""
import argparse
from collections import Counter,defaultdict
from itertools import product
from statistics import mean
from fractions import Fraction
import csv, json, re
from review import ROOT, OUT, REVIEW, RESULT, KEYS, TARGET, mapping, corpus, definitions, writecsv

CS=(1,2,3)
POEMS=range(1,31)
DOC_FIELDS=["화자·지시","행간 연결","이미지·반복","전개·어조"]

def compute(sent,doc,errors):
    def gap(a):
        return (a[0]+a[2])/2-a[1]
    strict=doc[1]<min(doc[0],doc[2])
    extra=gap(doc)-gap(sent)
    return dict(
        lower_sentence=sent[1]<min(sent[0],sent[2]),
        lower_document=strict,
        h2=strict and extra>=12.5,
        h3=errors[1]>max(errors[0],errors[2]),
        gap_sentence=float(gap(sent)),gap_doc=float(gap(doc)),gap_extra=float(extra),
        lower_1=doc[1]<doc[0],lower_3=doc[1]<doc[2],
        parity=doc[1]>=max(doc[0],doc[2]),at_least_one=all(x>0 for x in errors))

def masked(path,poems,units,entities,types):
    # @poem language <4 axis scores>:<local scores or '-' for all 2s> x3 & rationale
    # letters start[-end] type[+entity-index,...] reason. One row = one issue.
    assessments={}
    problems=[]
    for idx,text in enumerate(path.read_text().splitlines(),1):
        if not text.strip() or text.startswith("#"):continue
        if text.startswith("@"):
            token,lang,*tail=text[1:].split(maxsplit=5)
            n=int(token)
            assert n in POEMS and lang in TARGET and (n,lang) not in assessments,(idx,text)
            scores=tail[:3]
            assert len(tail)==4,(idx,text)
            cmap=mapping(n,lang)
            a=assessments[n,lang]=dict(notes=tail[3],axes={},local={},mask=cmap)
            for letter,code in zip(KEYS,scores,strict=True):
                c=cmap[letter]
                doc,local=code.split(":")
                if local=="-":local="2"*len(units[n])
                if local.startswith("["):
                    vals=[2]*len(units[n])
                    for pair in local[1:-1].split(","):
                        line,score=map(int,pair.split("="))
                        j=next(j for j,(b,e) in enumerate(units[n]) if b<=line<=e)
                        vals[j]=score
                    local="".join(map(str,vals))
                assert len(doc)==4 and set(doc+local)<=set("012") and len(local)==len(units[n]),(idx,text,letter,len(units[n]))
                a["axes"][c]=[int(x) for x in doc]
                a["local"][c]=[int(x) for x in local]
            continue
        letters,span,category,reason=text.split(maxsplit=3)
        assert set(letters)<=set(KEYS) and len(set(letters))==len(letters),(idx,text)
        lo,*end=map(int,span.split("-"))
        hi=end[0] if end else lo
        assert 0<=lo<=hi<len(poems[n-1]["lines"]),(idx,text)
        cat,*ents=map(int,category.split("+"))
        assert cat in types and reason.strip(),(idx,text)
        for k in ents:
            ent=entities[k-1]
            assert k>=1 and int(ent["poem"])==n and lo<=int(ent["line"])<=hi,(k,text)
        problems.append(dict(n=n,lang=lang,c=sorted(cmap[k] for k in letters),lo=lo,hi=hi,cat=cat,why=reason,ents=ents))
    return assessments,problems

def analyze(path,partial=False):
    poems=corpus()
    units,entities,types=definitions(poems)
    assessments,problems=masked(path,poems,units,entities,types)
    print(len(assessments),"sets",len(problems),"distinct issues")
    if partial:return
    assert set(assessments)==set(product(POEMS,TARGET))
    assert (REVIEW/'fingerprint.txt').read_text().strip()==(OUT/'fingerprint.txt').read_text().strip()
    with (OUT/'calls.csv').open(encoding='utf-8-sig') as f:
        calls=list(csv.DictReader(f))
    assert len(calls)==len(set(x['generation_id'] for x in calls))==2584
    events,local,doc,entrows,stats=[],[],[],[],[]
    counts=Counter()
    values={}
    for n,lang in product(POEMS,TARGET):
        p=poems[n-1]
        a=assessments[n,lang]
        group=[pr for pr in problems if (pr["n"],pr["lang"])==(n,lang)]
        for j,pr in enumerate(group,1):
            label=f'{n:02}-{lang}-{j:02}'
            span='–'.join(map(str,dict.fromkeys([pr['lo'],pr['hi']])))
            de=" / ".join(p["lines"][pr['lo']:pr['hi']+1])
            for c in pr["c"]:
                counts[lang,c,pr['cat']]+=1
                events.append([label,n,lang,c,span,de,types[pr['cat']],pr['why'],','.join(entities[k-1]["span"] for k in pr['ents']),"".join(map(str,pr["c"]))])
        for i,ent in enumerate(entities,1):
            if int(ent["poem"])!=n:continue
            failed=[any(c in pr['c'] and i in pr['ents'] for pr in group) for c in CS]
            entrows.append([i,n,lang,ent["line"],ent["span"],ent["referent"],*['오인·유실' if x else '유지' for x in failed]])
        for i,(b,e) in enumerate(units[n]):
            local.append([n,lang,i+1,b,e," / ".join(p['lines'][b:e+1]),*[a["local"][c][i] for c in CS]])
        for letter,c in a['mask'].items():
            doc.append([n,lang,c,letter,*a["axes"][c],sum(a['axes'][c]),a["notes"]])
        s=[Fraction(sum(a['local'][c])*50,len(units[n])) for c in CS]
        d=[Fraction(sum(a['axes'][c])*100,8) for c in CS]
        errors=[sum(c in pr['c'] for pr in group) for c in CS]
        ne=[any(pr['ents'] and c in pr['c'] for pr in group) for c in CS]
        e2=any(int(e['poem'])==n for e in entities)
        body=any(int(e['poem'])==n and int(e["line"]) for e in entities)
        r=compute(s,d,errors)
        r.update(h1=ne[1],eligible=e2,h1_only=ne[1] and not (ne[0] or ne[2]),
                 eligible_body=body,h1_body=any(pr['lo']>0 and 2 in pr['c'] and pr['ents'] for pr in group),
                 common=sum(len(pr['c'])==3 for pr in group),
                 only2=sum(pr['c']==[2] for pr in group),
                 h3_without_other=compute(s,d,[sum(c in pr["c"] and pr["cat"]!=13 for pr in group) for c in CS])["h3"],
                 h3_body=compute(s,d,[sum(c in pr['c'] and pr['lo']>0 for pr in group) for c in CS])['h3'],
                 all_equal=len(set(d))==1,
                 errors=errors,ne=ne,s=list(map(float,s)),d=list(map(float,d)),notes=a['notes'])
        values[n,lang]=r
        def yn(v):return 'Y' if v else 'N'
        stats.append([n,p['title'],p['ko'],lang,len(p['lines'])-1,yn(e2),yn(ne[1]) if e2 else 'NA',yn(r['h2']),yn(r['h3']),
                      *(round(float(x),2) for x in s),*map(float,d),*(round(r[k],2) for k in ['gap_sentence','gap_doc','gap_extra']),
                      *errors,r['common'],r['only2'],yn(r['lower_sentence']),yn(r['lower_document']),yn(r['h3_body']),yn(r['h3_without_other']),a['notes']])
    result={}
    tests=['h1','h1_only','h1_body','eligible','eligible_body','h2','lower_sentence','lower_document','lower_1','lower_3','parity','all_equal','h3','h3_body','h3_without_other','at_least_one','common','only2']
    for lang in TARGET:
        m=[values[n,lang] for n in POEMS]
        data={k:[n for n in POEMS if values[n,lang][k]] for k in tests}
        data['doc_mean']=[round(mean(x['d'][i] for x in m),3) for i in range(3)]
        data['sent_mean']=[round(mean(x['s'][i] for x in m),3) for i in range(3)]
        data['error_sum']=[sum(x['errors'][i] for x in m) for i in range(3)]
        data['ne_count']=[sum(x['ne'][i] for x in m) for i in range(3)]
        data['all_common_count']=sum(x['common'] for x in m)
        data['only2_count']=sum(x['only2'] for x in m)
        data['h2_cutoffs']={str(k):sum(x["lower_document"] and x["gap_extra"]>=k for x in m) for k in (0,6.25,12.5,25)}
        result[lang]=data
        print(lang,{k:len(data[k]) for k in tests},data['doc_mean'],data['sent_mean'],data['error_sum'])
    result['both']={k:[n for n in POEMS if all(values[n,l][k] for l in TARGET)] for k in tests}
    writecsv(RESULT/'poems.csv',['번호','독일어 제목','목록 번역명','언어','행 수','개체 있음','H1','H2','H3','문장①','문장②','문장③','문서①','문서②','문서③','문장 격차','문서 격차','격차 차이','오류①','오류②','오류③','동일 공통 오류','②만 오류','문장② 열세','문서② 열세','제목 제외 H3','기타 제외 H3','판정 메모(ABC 가림)'],stats)
    writecsv(RESULT/'errors.csv',['문제 ID','작품','언어','조건','원문행','원문','오류 유형','판정 이유','개체명','발생 조건'],events)
    writecsv(RESULT/'entities.csv',['번호','작품','언어','행','원문 명칭','지시 대상','①','②','③'],entrows)
    writecsv(RESULT/'sentences.csv',['작품','언어','단위','시작','끝','원문','①','②','③'],local)
    writecsv(RESULT/'documents.csv',['작품','언어','조건','가림표',*DOC_FIELDS,'합계(8)','판정 메모'],sorted(doc))
    writecsv(RESULT/'types.csv',['코드','유형',*[f'{l}{c}' for l in TARGET for c in CS]],
             [[k,t,*[counts[l,c,k] for l in TARGET for c in CS]] for k,t in types.items()])
    assert sum(sum(result[lang]["error_sum"]) for lang in TARGET)==len(events)
    (RESULT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (RESULT/'details.json').write_text(json.dumps({f'{n:02}-{l}':v for (n,l),v in values.items()},ensure_ascii=False,indent=2)+'\n')

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    analyze(REVIEW/'ratings.txt',args.check)
