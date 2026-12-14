"""Local, deterministic utilities. No network or AI calls."""
import argparse,json,sys, re, zipfile
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))
RUBRIC=load(ROOT/'references/rubric.json')
REGISTRY=load(ROOT/'industries/registry.json')
def validate(data,kind):
    schema=load(ROOT/f'schemas/evaluation-{kind}.schema.json')
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(data)
def grade(n):
    n=Decimal(str(n))
    if not n.is_finite() or not 0<=n<=100: raise ValueError('Invalid score')
    n=int(n.quantize(Decimal('1'),rounding=ROUND_HALF_UP))
    return next(g for k,g in [(97,'A+'),(93,'A'),(90,'A-'),(87,'B+'),(83,'B'),(80,'B-'),(77,'C+'),(73,'C'),(70,'C-'),(60,'D'),(0,'F')] if n>=k)
def summarize(scores):
    if set(scores)!=set(RUBRIC): raise ValueError('Category mismatch')
    total=Decimal(0); coverage=0; deductions=set(); categories={}
    for cat,subs in RUBRIC.items():
        if set(scores[cat])!=set(subs): raise ValueError('Subcategory mismatch')
        subtotal=Decimal(0); cov=0
        for key,maximum in subs.items():
            v=scores[cat][key]; n=v['score']; d=v.get('deduction_id')
            if n is None:
                if d: raise ValueError('Unassessed deduction')
                continue
            if isinstance(n,bool): raise ValueError('Boolean score')
            n=Decimal(str(n))
            if not n.is_finite() or not 0<=n<=maximum or n%Decimal('.25'): raise ValueError('Invalid subscore')
            if not v.get('reason') or (n>0 and not v.get('evidence')): raise ValueError('Missing evidence or reason')
            if n<maximum and not d: raise ValueError('Missing deduction ID')
            if d:
                if d in deductions or n==maximum: raise ValueError('Invalid duplicate or full-score deduction')
                deductions.add(d)
            subtotal+=n; cov+=maximum
        total+=subtotal; coverage+=cov; categories[cat]={'earned':float(subtotal),'coverage':cov}
    return {'earned':float(total),'coverage':coverage,'range':[float(total),float(total+100-coverage)],'overall_score':float(total) if coverage==100 else None,'grade':grade(total) if coverage==100 else None,'categories':categories}
def validate_output(d):
    validate(d,'output'); summary=summarize(d['scores'])
    for k in ('coverage','overall_score','grade'):
        if d[k]!=summary[k]: raise ValueError(f'{k} mismatch')
    role=load(ROOT/'industries'/f"{d['career_id']}.json")
    if d['profile_version']!=role['version']: raise ValueError('Profile version mismatch')
    allowed={x['id'] for x in role['competencies']}; refs=[x['id'] for x in d['sources']]; seen=set()
    if len(refs)!=len(set(refs)): raise ValueError('Duplicate sources')
    for c in d['competencies']:
        if c['id'] not in allowed or c['id'] in seen: raise ValueError('Invalid competency')
        if not set(c['source_ids'])<=set(refs): raise ValueError('Unknown source')
        if c['level']>0 and not c['evidence']: raise ValueError('Missing competency evidence')
        seen.add(c['id'])
    if d['research_mode']=='offline' and d['research_confidence'] in ('High','Moderate'): raise ValueError('Offline confidence overstated')
    if d['projections'] and summary['overall_score'] is None: raise ValueError('Cannot project incomplete score')
    for p in d['projections']:
        if p['score']<summary['overall_score']: raise ValueError('Improvement projection below baseline')
    return summary
def compare(a,b):
    x,y=validate_output(a),validate_output(b)
    for k in ('career_id','career_stage','profile_version','research_mode','sources'):
        if a[k]!=b[k]: raise ValueError('Incomparable benchmark or stage')
    if any(x['categories'][k]['coverage']!=y['categories'][k]['coverage'] for k in RUBRIC): raise ValueError('Incomparable coverage')
    return {k:y['categories'][k]['earned']-x['categories'][k]['earned'] for k in RUBRIC}
def extract(base,name):
    base=Path(base).resolve(strict=True); p=(base/name).resolve(strict=True)
    if not p.is_relative_to(base) or not p.is_file(): raise ValueError('File outside approved directory')
    if p.stat().st_size>10_000_000: raise ValueError('File exceeds 10 MB')
    ext=p.suffix.lower(); warnings=['No vendor ATS or visual layout verification.']; text=''
    if ext in ('.txt','.md'): text=p.read_text(encoding='utf-8')
    elif ext=='.json':
        d=load(p); text=d.get('content') if isinstance(d,dict) else None
        if not isinstance(text,str): raise ValueError('JSON requires string content')
    elif ext=='.pdf':
        from pypdf import PdfReader
        reader=PdfReader(p)
        if reader.is_encrypted or len(reader.pages)>50: raise ValueError('Encrypted or too many pages')
        text='\n'.join(page.extract_text() or '' for page in reader.pages)
        warnings.append('PDF extraction order may differ from visual reading order; no OCR.')
    elif ext=='.docx':
        from docx import Document
        with zipfile.ZipFile(p) as z:
            if sum(i.file_size for i in z.infolist())>30_000_000: raise ValueError('Expanded document too large')
        doc=Document(p); parts=[]
        from docx.text.paragraph import Paragraph
        from docx.table import Table
        for el in doc.element.body:
            if el.tag.endswith('}p'): parts.append(Paragraph(el,doc).text)
            elif el.tag.endswith('}tbl'):
                for row in Table(el,doc).rows: parts.append(' | '.join(c.text for c in row.cells))
                warnings.append('Table reading order requires review.')
        for sec in doc.sections:
            if sec.header.paragraphs or sec.footer.paragraphs:
                if any(x.text.strip() for x in sec.header.paragraphs+sec.footer.paragraphs): warnings.append('Header/footer text excluded; check important fields.')
        text='\n'.join(parts)
    else: raise ValueError('Unsupported file type')
    if len(text)>500_000: raise ValueError('Extracted text too large')
    if not text.strip(): warnings.append('No extractable text; OCR not implemented.')
    return {'status':'extracted_with_potential_ambiguity' if text.strip() else 'extraction_failed','text':text,'warnings':warnings,'visual_assessed':False}
def report(d):
    a=validate_output(d); lines=[f"# Candidate review: {d['career_id']}", 'Original educational rubric; not a proprietary ATS score or hiring prediction.',f"Earned {a['earned']} / assessed {a['coverage']}; bounds {a['range']}; grade {a['grade'] or 'unavailable'}",f"Research: {d['research_mode']} / {d['research_confidence']}; eligibility: {d['eligibility']}"]
    for cat,subs in d['scores'].items():
        lines.append(f'\n## {cat}: {a["categories"][cat]["earned"]}/{a["categories"][cat]["coverage"]}')
        for k,v in subs.items(): lines.append(f'- {k}: {v["score"] if v["score"] is not None else "not assessed"}/{RUBRIC[cat][k]} — {v["reason"]}. Evidence: '+('; '.join(v['evidence']) or 'none'))
    lines+=['\n## Diagnostics',*d['diagnostics'],'\n## Competencies']
    for c in d['competencies']: lines.append(f'- {c["id"]}: level {c["level"]}; '+('; '.join(c['evidence']) or 'not demonstrated'))
    for k,v in d['sections'].items(): lines.extend(['\n## '+k,v])
    lines+=['\n## Conditional projections']+[f"- {p['score']}: {p['assumptions']}" for p in d['projections']]+['\n## Sources']+[f"- {s['id']}: {s['url']} — {s['scope']}" for s in d['sources']]+['\n## Limitations']+d['limitations']
    return '\n'.join(lines)+'\n'
def check_modules():
    seen=set(); paths=set(); sources={x['id'] for x in load(ROOT/'references/sources.json')}
    for e in REGISTRY:
        id=e['id']
        if not re.fullmatch('[a-z0-9-]+',id) or id in seen: raise ValueError('Duplicate/invalid module')
        seen.add(id); p=ROOT/'industries'/f'{id}.json'; paths.add(p); d=load(p)
        if any(d[k]!=e[k] for k in ('id','name','parent','version')): raise ValueError('Registry mismatch')
        if len(d['competencies'])<6 or len({c['id'] for c in d['competencies']})!=len(d['competencies']): raise ValueError('Incomplete competencies')
        if not set(d['source_ids'])<=sources or not d['project'] or not d['interview_question']: raise ValueError('Incomplete role')
    if set((ROOT/'industries').glob('*.json'))-{ROOT/'industries/registry.json'}!=paths: raise ValueError('Unregistered role')
    return len(seen)
def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('validate-input','validate-output','report','scores'): sub.add_parser(cmd).add_argument('file')
    c=sub.add_parser('compare');c.add_argument('before');c.add_argument('after')
    c=sub.add_parser('count');c.add_argument('text');c.add_argument('--limit',type=int,default=125)
    c=sub.add_parser('extract');c.add_argument('directory');c.add_argument('filename')
    sub.add_parser('check-modules'); a=p.parse_args()
    try:
        if a.cmd=='validate-input': validate(load(a.file),'input'); result={'valid':True}
        elif a.cmd=='validate-output': result=validate_output(load(a.file))
        elif a.cmd=='scores': result=summarize(load(a.file)['scores'])
        elif a.cmd=='report': print(report(load(a.file)),end='');return 0
        elif a.cmd=='compare': result=compare(load(a.before),load(a.after))
        elif a.cmd=='count': result={'characters':len(a.text),'within_limit':len(a.text)<=a.limit}
        elif a.cmd=='extract': result=extract(a.directory,a.filename)
        else: result={'modules':check_modules()}
        print(json.dumps(result,ensure_ascii=True,indent=2));return 0
    except Exception as exc:
        # Do not echo input values or private filenames in errors.
        print(f'Validation or processing failed ({type(exc).__name__}). Inspect schema and local input.',file=sys.stderr);return 1
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in {
        "analyze-resume", "match-job", "bullet-check", "rewrite-audit", "compare-resumes"
    }:
        from intelligence_cli import main as intelligence_main
        raise SystemExit(intelligence_main())
    raise SystemExit(main())
