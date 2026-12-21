from review import *
def compare(start,stop,langs=('ko','en')):
    for p in corpus()[start-1:stop]:
        n=p['id']
        print(n,'|'+p['title']+'|',next(x for x in (REVIEW/'units.txt').read_text().splitlines() if int(x.split()[0])==n))
        for lang in langs:
            if not (BLIND/f"{n:02}.{lang}.txt").exists():
                print(n,lang,"pending");continue
            data=[]
            for c in mapping(n,lang).values():
                if c==1:
                    doc=(OUT/f'{n:02}.{lang}.c1.txt').read_text()
                    rows=[x.strip() for x in doc.splitlines() if x.strip() and not re.fullmatch(r'[IVX]+|[0-9]+\.?',x.strip())]
                else:
                    rows=[validate(json.loads((RAW/(name(n,lang,c,i)+".json")).read_text())["response"]).replace('\n','↩') for i in range(len(p['lines']))]
                data.append(rows)
            print(lang,'A|B|C')
            if len(set(map(len,data+[p["lines"]])))>1:
                for letter,rows in zip(KEYS,data):
                    if len(rows)!=len(p['lines']):
                        print(letter+'*','/'.join(rows))
                        rows[:]=['*']*len(p['lines'])
            for i,(s,a,b,c) in enumerate(zip(p['lines'],*data)):
                print(str(i)+(" "+s if lang==langs[0] else "")+"|"+a+"|"+b+"|"+c)
if __name__=="__main__":compare(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3:] or ['ko','en'])
