"""Verify completeness, export translations and condition-masked reading copies."""
import csv, json, hashlib, random, re, sys
from translate import ROOT,MODEL,RAW,TARGET,corpus,jobs,read,validate,assemble

OUT=ROOT/'translations'
REVIEW=ROOT/'review'
BLIND=REVIEW/'blind'
RESULT=ROOT/'results'
KEYS="ABC"

def writecsv(file,header,rows):
    file.parent.mkdir(exist_ok=True,parents=True)
    with file.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

def table(fn):
    with (REVIEW/f'{fn}.tsv').open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter="\t"))

def definitions(poems):
    units={}
    for p,line in zip(poems,(REVIEW/"units.txt").read_text().splitlines(),strict=True):
        n,*ends=map(int,line.split())
        assert n==p["id"] and ends==sorted(set(ends)) and ends[-1]==len(p['lines'])-1
        units[n]=list(zip([1]+[i+1 for i in ends],ends))
    entities=table('entities')
    for item in entities:
        assert item["span"] in poems[int(item["poem"])-1]["lines"][int(item["line"])]
    types={int(x["code"]):x["label"] for x in table("types")}
    assert len(types)==13
    return units,entities,types

def mapping(n,lang):
    perm=[1,2,3]
    random.Random(f'blind1/{n}/{lang}').shuffle(perm)
    return dict(zip(KEYS,perm))

def name(n,lang,c,i):
    return f'{n:02}_{lang}_{c}_'+('all' if c==1 else f'{i:03}')

def collect():
    poems=corpus()
    units,entities,types=definitions(poems)
    records={}
    ids=set()
    manifest=[]
    pending=[]
    for k,b in jobs(poems):
        d=read(k,b)
        if not d:
            pending.append(k)
            continue
        assert d['id'] not in ids,k
        ids.add(d['id'])
        content=validate(d)
        records[k]=content
        u=d["usage"]
        manifest.append([k,d['id'],d['model'],d.get('provider'),d['choices'][0]['finish_reason'],
                         u['prompt_tokens'],u['completion_tokens'],u.get('cost'),hashlib.sha256(content.encode()).hexdigest()])
    print(f"received={len(records)} pending={len(pending)}")
    OUT.mkdir(exist_ok=True)
    BLIND.mkdir(exist_ok=True,parents=True)
    ready,issues=[],[]
    for p in poems:
        n=p["id"]
        for lang in TARGET:
            keys={c:[name(n,lang,c,i) for i in range(1 if c==1 else len(p['lines']))] for c in [1,2,3]}
            if not all(k in records for ks in keys.values() for k in ks): continue
            ready.append((n,lang))
            docs={}
            for c,ks in keys.items():
                arr=[records[k] for k in ks]
                doc=arr[0] if c==1 else assemble(p,arr)
                docs[c]=doc
                (OUT/f"{n:02}.{lang}.c{c}.txt").write_text(doc+'\n')
                if c==1:
                    if len([t for t in doc.splitlines() if t.strip()])!=sum(i is not None for i in p['layout']):
                        issues.append(ks[0]+" check line alignment")
                for k,val in zip(ks,arr):
                    if c!=1 and '\n' in val: issues.append(k+" multiple output lines")
                    if lang=='ko' and not re.search(r'[가-힣]',val): issues.append(k+' no Hangul')
                    if lang=='en' and re.search(r'[가-힣]',val): issues.append(k+' contains Hangul')
                    if re.search(r'(?:^\x60{3}|^Here is|^다음은|^번역[:：]|^Explanation:)',val): issues.append(k+' extra text?')
            paths=BLIND/f'{n:02}.{lang}.txt'
            rows=["# "+str(n)+" "+lang,*(f'{i} {line}' for i,line in enumerate(p['lines']))]
            for letter,c in mapping(n,lang).items():
                rows.extend(["### "+letter,docs[c]])
            paths.write_text('\n'.join(rows)+"\n")
    print(f"complete poem-language sets={len(ready)}; review flags={len(issues)}")
    (OUT/'flags.txt').write_text('\n'.join(issues)+('\n' if issues else ''))
    if pending:return
    assert len(ids)==len(list(RAW.glob('*.json')))==2584
    assert len(ready)==60
    writecsv(OUT/'calls.csv',['request','generation_id','model','provider','finish_reason','prompt_tokens','completion_tokens','cost_usd','content_sha256'],sorted(manifest))
    print('prompt, completion, USD',*(round(sum(row[i] for row in manifest),9) for i in (5,6,7)))
    digest=hashlib.sha256('\n'.join(r[0]+':'+r[-1] for r in sorted(manifest)).encode()).hexdigest()
    (OUT/'fingerprint.txt').write_text(digest+"\n")
    print("fingerprint",digest)
    writecsv(OUT/'lines.csv',['작품','행','독일어','한국어 ②','한국어 ③','영어 ②','영어 ③'],
             ([p['id'],i,s,*[records[name(p['id'],lang,c,i)] for lang in TARGET for c in (2,3)]]
              for p in poems for i,s in enumerate(p['lines'])))
    writecsv(OUT/'documents.csv',['작품','언어','독일어','①','②','③'],
             ([p['id'],lang,assemble(p,p['lines']),*[(OUT/f"{p['id']:02}.{lang}.c{c}.txt").read_text() for c in [1,2,3]]] for p in poems for lang in TARGET))

def show(start,end,lang="both"):
    for i in range(start,end+1):
        for target in TARGET:
            if lang not in ("both",target):continue
            path=BLIND/f"{i:02}.{target}.txt"
            if not path.is_file():
                print(i,target,'pending')
                continue
            rows=path.read_text().split('### ')
            de=rows[0].splitlines()[1:]
            tr=[[t.strip() for t in row.splitlines()[1:] if t.strip() and not re.fullmatch(r'[IVX]+|[0-9]+\.?',t.strip())] for row in rows[1:]]
            print(f'---{i} {target} DE | A | B | C')
            if not (len(de)==len(tr[0])==len(tr[1])==len(tr[2])):
                print(path.read_text())
            else:
                for line,a,b,c in zip(de,*tr):
                    print('|'.join([line,a,b,c]))
if __name__=='__main__':
    if len(sys.argv)>1: show(int(sys.argv[1]),int(sys.argv[2]),*(sys.argv[3:]))
    else: collect()
