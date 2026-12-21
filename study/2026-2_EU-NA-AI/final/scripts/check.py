"""Offline integrity and regression tests. No network requests."""
from review import definitions, mapping, corpus, jobs, validate, assemble, TARGET, MODEL, ROOT, OUT, RESULT
from analyze import compute,masked
from pathlib import Path
from collections import Counter
import csv, tempfile, json, unittest
from fractions import Fraction

class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.poems=corpus()
        cls.units,cls.entities,cls.types=definitions(cls.poems)
    def test_sources(self):
        self.assertEqual(len(self.poems),30)
        expected=[6,5,6,5,5,6,7,6,7,10,8,8,10,8,11,20,22,14,21,20,22,26,27,22,24,28,32,76,65,74]
        self.assertEqual([len(p["lines"])-1 for p in self.poems],expected)
        for p in self.poems:
            self.assertEqual(p['lines'][0],p['title'])
            self.assertEqual([i for i in p["layout"] if type(i)==int],list(range(len(p["lines"]))))
            self.assertEqual((ROOT/f"texts/{p['id']:02}.de.txt").read_text(),assemble(p,p["lines"])+"\n")
        self.assertEqual(sum(map(len,self.units.values())),292)
        self.assertEqual((len(self.entities),len(set(row["poem"] for row in self.entities))),(23,6))
        self.assertEqual(len(self.types),13)
        self.assertIsNone(self.poems[11]['layout'][6])
        self.assertEqual(len(self.poems[22]['lines']),28)
        self.assertEqual([i for i in self.poems[24]["layout"] if type(i)==str],["1","2","3"])
    def test_prompts(self):
        reqs=list(jobs(self.poems))
        self.assertEqual(len(reqs),len(dict(reqs)))
        self.assertEqual(len(reqs),2584)
        counts=Counter()
        for k,body in reqs:
            pid,lang,c,index=k.split("_")
            counts[lang,c]+=1
            p=self.poems[int(pid)-1]
            self.assertEqual((body['model'],body['temperature']),(MODEL,1))
            self.assertEqual(len(body["messages"]),2)
            sys,src=body["messages"]
            self.assertIn(TARGET[lang],sys["content"])
            self.assertEqual("Bertolt Brecht" in sys["content"],c=='3')
            if c=='3':self.assertIn(p["title"],sys['content'])
            if c=='1':self.assertEqual(assemble(p,p['lines']),src["content"])
            else:
                self.assertEqual(p['lines'][int(index)],src["content"])
                self.assertNotIn("\n",src['content'])
            self.assertNotIn(p["ko"],str(body))
        self.assertEqual(sorted(counts.values()),[30,30,631,631,631,631])
    def test_gate(self):
        for p in self.poems:
            for l in TARGET:
                self.assertEqual(sorted(mapping(p["id"],l).values()),[1,2,3])
        reply=dict(model=MODEL,provider='Upstage',choices=[dict(finish_reason='length',message=dict(content='x'))])
        with self.assertRaises(ValueError):validate(reply)
        reply['choices'][0]['finish_reason']='stop'
        reply['model']="other"
        with self.assertRaises(ValueError):validate(reply)
    def test_counts(self):
        row=compute([100,100,100],[100,87.5,100],[1,2,1])
        self.assertTrue(row['h2'] and row['h3'])
        row=compute([100,75,100],[100,75,100],[1,2,2])
        self.assertFalse(row['h2'] or row['h3'])
        row=compute([100,100,100],[100,50,50],[0,0,0])
        self.assertFalse(row['lower_document'] or row['h2'] or row['h3'])
        with tempfile.TemporaryDirectory(dir=ROOT/'cache') as tmp:
            path=Path(tmp)/"test.txt"
            path.write_text("@01 ko 2222:- 2212:[1=1] 2222:222 unit-test\nABC 0 9+1 unit-test\n")
            scores,errors=masked(path,self.poems,self.units,self.entities,self.types)
            self.assertEqual(len(scores),1)
            self.assertEqual(errors[0]['c'],[1,2,3])
            self.assertEqual(scores[1,'ko']['local'][mapping(1,'ko')['B']],[1,2,2])
    @unittest.skipUnless((RESULT/'summary.json').exists(),'results not generated')
    def test_results(self):
        def rows(path):
            with path.open(encoding='utf-8-sig') as stream:
                return list(csv.DictReader(stream))
        self.assertEqual(len(rows(OUT/'calls.csv')),2584)
        self.assertEqual(len(rows(OUT/'lines.csv')),631)
        self.assertEqual(len(rows(OUT/'documents.csv')),60)
        stats=rows(RESULT/'poems.csv')
        self.assertEqual(len(stats),60)
        self.assertEqual(len(rows(RESULT/'sentences.csv')),584)
        self.assertEqual(len(rows(RESULT/'entities.csv')),46)
        self.assertEqual(len(rows(RESULT/'documents.csv')),180)
        summary=json.loads((RESULT/'summary.json').read_text())
        for l in TARGET:
            items=[r for r in stats if r['언어']==l]
            for key in ('h1','h2','h3'):
                self.assertEqual([int(r['번호']) for r in items if r[key.upper()]=='Y'],summary[l][key])
            for i,c in enumerate('①②③',1):
                e=sum(int(r["오류"+c]) for r in items)
                self.assertEqual(e,summary[l]['error_sum'][i-1])
                self.assertEqual(e,sum(1 for r in rows(RESULT/'errors.csv') if r['언어']==l and int(r['조건'])==i))
                self.assertEqual(e,sum(int(r[l+str(i)]) for r in rows(RESULT/'types.csv')))
if __name__=='__main__': unittest.main(verbosity=2)
