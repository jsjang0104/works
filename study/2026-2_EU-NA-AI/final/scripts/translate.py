"""One independent Solar request per experimental unit. Never write API keys."""
import argparse, datetime, hashlib, json, os, random, re, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from source import ROOT, TEXTS

MODEL = "upstage/solar-pro4"
URL = "https://openrouter.ai/api/v1/chat/completions"
RAW = ROOT/'raw'
TARGET = {'ko':'Koreanische','en':'Englische'}
SEED = 20261221
IOLOCK=threading.Lock()
STOP=threading.Event()

def key():
    val=os.environ.get("OPENROUTER_API_KEY","")
    for f in [ROOT/".env"]:
        if val: break
        if f.is_file():
            m=re.search(r"""(?m)^\s*(?:export\s+)?OPENROUTER_API_KEY\s*=\s*['"]?([^'"\s#]+)""",f.read_text(encoding='utf-8-sig'))
            if m: val=m[1]
    if not val: raise ValueError("OPENROUTER_API_KEY not found")
    return val

def corpus():
    poems=json.loads((TEXTS/"corpus.json").read_text())
    assert [p["id"] for p in poems]==list(range(1,31))
    for p in poems:
        full=assemble(p,p["lines"])
        assert hashlib.sha256((full+"\n").encode()).hexdigest()==p["text_sha256"]
    return poems

def assemble(p,units):
    return "\n".join(units[i] if type(i)==int else (i or "") for i in p["layout"])

def payload(p,lang,c,i):
    system=(f"Übersetze den folgenden deutschen Text ins {TARGET[lang]}. "
            "Gib nur die Übersetzung aus, ohne Erläuterungen oder Ergänzungen. "
            "Behalte Zeilenumbrüche und Leerzeilen bei.")
    if c==3:
        system+=f" Der Text stammt aus dem Gedicht „{p['title']}“ von Bertolt Brecht."
    content=assemble(p,p["lines"]) if c==1 else p['lines'][i]
    return dict(model=MODEL,provider={"only":["upstage"],"allow_fallbacks":False},temperature=1,reasoning=dict(effort="none"),max_tokens=8192 if c==1 else 512,
                messages=[dict(role="system",content=system),dict(role="user",content=content)])

def jobs(poems):
    for p in poems:
        group=[]
        for lang in TARGET:
            for c in [1,2,3]:
                for i in ([-1] if c==1 else range(len(p["lines"]))):
                    name=f"{p['id']:02d}_{lang}_{c}_"+("all" if i==-1 else f"{i:03d}")
                    group.append((name,payload(p,lang,c,i)))
        random.Random(SEED+p['id']).shuffle(group)
        yield from group

def read(name,body):
    f=RAW/(name+'.json')
    if not f.is_file(): return
    d=json.loads(f.read_text())
    actual=d["request"]
    # Initial requests that were actually served by Upstage before pinning.
    if "provider" not in actual and d["response"].get("provider")=="Upstage":
        actual={**actual,"provider":body["provider"]}
    if actual!=body: raise ValueError(name+' request changed, inspect saved data')
    reply=d['response']
    validate(reply)
    return reply

def validate(reply):
    if reply.get("model","").split("-20")[0]!=MODEL or reply.get('provider','').lower()!='upstage':
        raise ValueError("unexpected model or provider")
    item=reply["choices"][0]
    if item['finish_reason']!='stop' or not (item['message'].get('content') or '').strip():
        raise ValueError("empty/truncated output")
    return item['message']['content'].strip()

def log_error(name,attempt,status):
    with IOLOCK, (RAW/"failures.jsonl").open('a') as out:
        print(json.dumps([time.time(),name,attempt,status]),file=out)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args): return None

def call(name,body,secret):
    if STOP.is_set(): return
    for attempt in range(1,7):
        stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        r=urllib.request.Request(URL,data=json.dumps(body,ensure_ascii=False).encode(),
               headers={"Content-Type":"application/json","Authorization":"Bearer "+secret})
        try:
            with urllib.request.build_opener(NoRedirect).open(r,timeout=110) as f:
                d=json.load(f)
            if "error" in d:
                raise RuntimeError("API error "+str(d["error"].get("code","")))
            try:
                validate(d)
            except (KeyError,ValueError,IndexError):
                rejected=RAW/"unvalidated"
                rejected.mkdir(exist_ok=True)
                (rejected/(name+"-"+str(time.time_ns())+".json")).write_text(json.dumps(dict(started_utc=stamp,attempt=attempt,request=body,response=d),ensure_ascii=False,indent=2))
                print("inspect",name,d.get('model'),d.get('provider'),d.get('usage',{}).get('cost'),flush=True)
                raise
            tmp=RAW/(name+".tmp")
            tmp.write_text(json.dumps(dict(started_utc=stamp,attempt=attempt,request=body,response=d),ensure_ascii=False,indent=2))
            tmp.replace(RAW/(name+".json"))
            return d
        except urllib.error.HTTPError as e:
            status=e.code
            if status not in (408,429,500,502,503,504,529):
                STOP.set()
                log_error(name,attempt,status)
                detail=re.sub(r'sk-[A-Za-z0-9_-]+','[key]',e.read(400).decode(errors='replace').replace(secret,'[key]'))
                raise RuntimeError(f"{name} HTTP {status} {detail}") from None
        except (OSError,TimeoutError,json.JSONDecodeError) as e:
            status=type(e).__name__
        except Exception:
            STOP.set()
            raise
        log_error(name,attempt,status)
        if STOP.wait(2**attempt+random.random()): return
    STOP.set()
    raise RuntimeError(f"{name} failed {status}")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--limit',type=int)
    parser.add_argument('--workers',type=int,default=8)
    args=parser.parse_args()
    RAW.mkdir(exist_ok=True)
    todo=[]
    used=0
    seen=set()
    for name,body in jobs(corpus()):
        d=read(name,body)
        if not d:
            todo.append((name,body))
        else:
            assert d["id"] not in seen
            seen.add(d["id"])
            used+=d.get("usage",{}).get("cost",0) or 0
    print(f"saved {len(seen)} remaining {len(todo)} USD {used:.8f}",flush=True)
    if not args.run or not todo:return
    secret=key()
    todo=todo[:args.limit]
    with ThreadPoolExecutor(args.workers) as pool:
        futures=[pool.submit(call,name,body,secret) for name,body in todo]
        for num,f in enumerate(as_completed(futures),1):
            d=f.result()
            if not d:continue
            usage=d.get("usage",{})
            used+=usage.get('cost',0) or 0
            if num==1 or num%100==0 or num==len(todo):
                print(f"new {num}/{len(todo)} USD {used:.8f} {d.get('model')} {d.get('provider')}",flush=True)
            if used>0.55:
                STOP.set()
                raise RuntimeError("Unexpected cost. Inspect token usage.")
if __name__=='__main__':main()
