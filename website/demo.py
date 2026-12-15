"""Compute the landing proof with the same engine sent to the browser."""
import re,os,sys,json,tempfile
from pathlib import Path
site=Path(__file__).resolve().parent
def generate():
    drafts=json.loads((site/'examples.json').read_text())
    role=json.loads((site/'dist/roles.json').read_text())[0]
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        sys.path.insert(0,tmp)
        for name,data in json.loads((site/'dist/engine.json').read_text()).items():
            f=Path(name)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(data,encoding='utf8')
        engine={}
        exec((site/'bridge.py').read_text(),engine)
        for i,d in enumerate(drafts):
            a,b,c,e,f,g=d['lines']
            d['text']='\n'.join(['Alex Jones','Chicago, IL   ·   alex@example.org','Education','North Lake University   ·   May 2028','B.S. in Accounting   ·   GPA 3.7','Experience','Accounting Intern   ·   Lakeview Supply','• '+a,'• '+b,'Projects','Audit Case   ·   Student Accounting Society','• '+c,'• '+e,'Leadership','Treasurer   ·   Volunteer Club','• '+f,'Skills',g])
            if i==0:d['text']=d['text'].replace('• Prepared','- Prepared').replace('• Reviewed','- Reviewed')
            checks={
                'Past-tense opening':bool(re.match(r'^[A-Za-z]+ed\b',a)),
                'Names the document':bool(re.search(r'\binvoices?\b',a,re.I)),
                'At least five words':len(a.split())>=5,
                'Ends with a period':a.endswith('.'),
                'Under 151 characters':0<len(a)<=150,
                'Names the spreadsheet tool':'Excel' in a,
                'Names the comparison source':'payment records' in a.lower(),
                'Counts invoices':bool(re.search(r'\d+ (vendor )?invoices',a)),
                'Counts duplicates':bool(re.search(r'\d+ duplicates',a)),
                'Quantifies savings':bool(re.search(r'prevent\w* \$[\d,]+',a))
            }
            d['checks']=checks
            d['rating']=sum(checks.values())
            d['score']=engine['analyze'](d['text'],role,'student')['summary']['earned']
        os.chdir(site)
    print([d['score'] for d in drafts])
    (site/'dist/demo.json').write_text(json.dumps(drafts))
if __name__=='__main__':generate()
