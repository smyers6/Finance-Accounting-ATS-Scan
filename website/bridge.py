import sys,json,difflib
sys.path.insert(0,'scripts')
from resume_intelligence import analyze_resume_text,find_skill_evidence,redact_contact_values
from job_matching import match_resume_to_job
from bullet_tools import audit_rewrite,inspect_bullet,count_characters
from version_comparison import compare_resume_texts
from summary import RUBRIC,summarize

import re
from resume_intelligence import HEADING_ALIASES,normalize_heading
from bullet_tools import ACTION_VERBS,strip_bullet_marker

ACTION_VERBS.update("""presented planned mentored answered captained assisted monitored taught
audited assessed determined documented tracked maintained supported researched resolved trained
performed organized oversaw guided implemented collaborated facilitated delivered wrote constructed
processed produced handled advised identified completed earned corrected maintained collected
conducted verified initiated supervised led negotiated coached demonstrated investigated operated
served instructed supervised directed quantified drafted secured communicated compiled compared
launched founded established calculated increased decreased expanded redesigned represented
partnered contributed guided performed executed coordinated consolidated audited streamlined""".split())

def has(p,s):
    return bool(re.search(p,s,re.I))

def canonical(text):
    lookup={normalize_heading(a):k for k,v in HEADING_ALIASES.items() for a in v}
    result=[]
    for line in text.splitlines():
        key=normalize_heading(line)
        clean=key.replace(' ','')
        if len(key)<65 and not has(r'^[\s]*[•●▪◦‣*-]',line):
            for section in ['education','skills','experience','leadership','projects','certifications','awards']:
                if clean==section or (has(r'\b'+section+r'\b',key) and has(r'^(?:(?:and|additional|relevant|professional|academic|technical|work|other|education|background|finance|accounting|business|leadership|community|campus|involvement|activities|skills|interests|projects|experience|experiences|certifications|honors|awards|courses|coursework|training|selected|computer|languages|information|qualifications|competencies|extracurricular|volunteer|service|personal|development|employment|related|summary|competitions|case|tools|software|positions|held|achievements|associations|affiliations|organizations|athletics|analytics|data|technology|programming)\s*)+$',key)):
                    line=section.title()
                    break
            if key in ('additional information','additional qualifications','technical competencies and interests'):
                line='Skills'
            if key in ('case competitions','case competitions and activities'):line='Projects'
        result.append(line)
    return '\n'.join(result)

metric=r'\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|hundred|thousand|million|billion)\b'
outcome=r'\b(?:improv\w*|reduc\w*|grew|saved|earned|placed|won|correct\w*|flagged|prevented|increas\w*|resolved|eliminated|identified|delivered|automate\w*|reconcil\w*|generat\w*|streamlin\w*|result\w*|forecast\w*|report\w*|workpapers?|prototypes?|dashboards?|schedules?|recommendations?|models?|budgets?|rescues?|mentored|trained|taught|findings|exceptions?|strategies|presentations?|engine|application|analysis|ledgers?|statements?|entries|guidance|plans?)\b'
method=r'\b(?:using|through|via|with|by|against|based on|from|to (?:identify|assess|verify|evaluate|calculate|analyze|automate|improve|ensure|reduce|flag|reconcile|track|determine)|testing|validating|tracing|reviewing)\b'
def inspect(s,limit=150):
    row=inspect_bullet(s,limit)
    body=strip_bullet_marker(s).strip()
    action=row['starts_with_recognized_action_verb'] or has(r'^[a-z]{3,}(ed|ized)\b',body)
    generic=bool(row['generic_phrases'])
    quantified=has(metric,body)
    result=has(outcome,body)
    flags=[]
    if generic:flags.append('Replace generic phrasing with the specific contribution.')
    if len(body)>limit:flags.append(f'This bullet exceeds {limit} characters.')
    if len(body.split())<6 and not result and not quantified:flags.append('Name the work product or result.')
    if has(r'^(duties|responsibilities|various|involved in|tasked with)\b',body):flags.append('Lead with the action you took.')
    row.update(starts_with_recognized_action_verb=action,numeric_or_scale_evidence_present=quantified,flags=flags,result=result)
    return row

def analyze(text,role,stage,layout=None):
    normalized=canonical(text)
    a=analyze_resume_text(normalized)
    rows=a['bullets']
    for row in rows:row.update(inspect(row['text']))
    a['bullet_summary'].update(with_numeric_or_quantified_evidence=sum(x['numeric_or_scale_evidence_present'] for x in rows),with_recognized_action_verb=sum(x['starts_with_recognized_action_verb'] for x in rows))
    sections=a['recognized_sections']
    lines=[(i,s.strip()) for i,s in enumerate(normalized.splitlines(),1) if s.strip()]
    missing=[x['section'] for x in a['diagnostics'] if x['code']=='SECTION_NOT_RECOGNIZED']
    a['diagnostics']=[x for x in a['diagnostics'] if x['code']!='SECTION_NOT_RECOGNIZED']
    if missing:a['diagnostics'].append(dict(code='heading_check',severity='review',message='Check the extracted headings for '+', '.join(missing)+'. If the content is present, check its reading order.'))
    scores={cat:{} for cat in RUBRIC}
    def put(cat,key,ratio,reason,evidence):
        maximum=RUBRIC[cat][key]
        score=round(4*maximum*min(1,max(0,ratio)))/4
        scores[cat][key]=dict(score=score,reason=reason,evidence=evidence or ['No matching evidence'],deduction_id=key if score<maximum else None)
    def where(ids):
        return ['Lines '+', '.join(map(str,ids[:10]))+(' …' if len(ids)>10 else '')] if ids else []
    def find(pattern):
        return [i for i,s in lines if has(pattern,s)]
    F,T,E,B,O=RUBRIC.keys()
    noisy=find(r'�|\(cid:\d+\)|[\x00-\x08]|(?:\b[A-Za-z]\s+){6}')
    words=a['word_count']
    dates=find(r'\b(?:19|20)\d\d\b|\b(?:present|current)\b')
    school=find(r'\b(?:university|college|school|bachelor\w*|master\w*|degree|B\.?S\.?|BBA|MBA|GPA|coursework)\b')
    titles=find(r'\b(?:intern\w*|associate|analyst|president|captain|mentor|manager|consultant|instructor|assistant|officer|director|treasurer|coordinator|lifeguard|accountant|developer|auditor|founder|specialist|coach|member|lead|partner|volunteer)\b')
    fields=[label for label,ok in [('Contact',any(a['contact_presence'].values())),('Dates',dates),('Education',school),('Role titles',titles)] if ok]
    quality=1-len(noisy)/len(lines)
    put(F,'extraction',quality*min(1,words/15),'Readable lines without broken glyphs or split lettering. Short fragments give limited evidence.',[f'{words} words, {len(noisy)} suspect lines']+where(noisy))
    put(F,'structure',len(sections)/3,'Three distinct sections with content earn full credit.',sections)
    if layout and layout.get('count'):
        n=layout['count']
        size=layout['sized']/n
        bounds=layout['inside']/n
        margin=layout['margin']/n
        put(F,'visual',.5*size+.3*bounds+.2*margin,'PDF text runs at 9–24 pt (50%), within the page (30%) and inset at least 12 pt (20%).',[f'{size:.0%} in size range, {bounds:.0%} on page, {margin:.0%} inset'])
        a['visual_layout_assessment']='PDF typography and page geometry only'
    else:
        long=sum(len(s)>160 for _,s in lines)
        put(F,'visual',1-long/len(lines),'Studio text preview only. Lines up to 160 characters are used as a wrapping proxy. Original typography is unknown.',[f'{long} long lines in {len(lines)}'])
        a['visual_layout_assessment']='Studio text preview proxy'
    put(F,'field_clarity',len(fields)/4,'One point per recognizable field type. Check the associations in the original.',fields)
    markers=[r['text'][0] for r in rows]
    consistent=max((markers.count(m) for m in set(markers)),default=0)/max(1,len(markers))
    odd=find(r'\s+[,.]|[.,]{3,}')
    put(F,'consistency',.5*consistent+.5*(1-len(odd)/len(lines)),'Bullet marker consistency and spacing around punctuation.',[f'{len(set(markers))} marker styles, {len(odd)} spacing issues'])
    aliases={'gaap':r'gaap|generally accepted accounting principles','audit evidence':r'audit evidence|workpapers?|source documents?|audit documentation','internal controls':r'internal controls?|control testing|sox','financial statements':r'financial statements?|balance sheets?|income statements?|cash flows?','sampling':r'sampling|sampled|sample of','excel':r'excel|pivot ?tables?|xlookup'}
    aliases.update({
        'control testing':r'control testing|test(?:ed|ing)? (?:of )?(?:internal |it |financial )?controls?|tests? of controls?',
        'risk assessment':r'risk assessments?|assess(?:ed|ing)? (?:\w+ ){0,2}risks?',
        'process mapping':r'process map(?:ping|s)?|mapped (?:\w+ ){0,2}processes',
        'reconciliations':r'reconcil(?:e|ed|ing|iations?)',
        'account reconciliations':r'account reconciliations?|reconciled (?:\w+ ){0,3}accounts?',
        'journal entries':r'journal entr(?:y|ies)',
        'month-end close':r'month.end clos(?:e|ing)',
        'tax workpapers':r'tax work ?papers?|tax schedules?',
        'book-to-tax reconciliation':r'book.to.tax (?:reconcil\w+|adjustments?)',
        'deduction analysis':r'deduction analysis|analyz(?:e|ed|ing) (?:\w+ ){0,2}deductions?',
        'federal compliance':r'federal (?:tax )?(?:compliance|returns?)|form (?:1040|1120|1065)',
        'dcf valuation':r'dcf|discounted cash flows?',
        'financial modeling':r'financial modell?(?:ing|s)?|three.statement model|3.statement model',
        'pitch materials':r'pitch (?:books?|decks?|materials)|pitchbooks?',
        'comparable companies':r'comparable compan(?:y|ies)|trading comps',
        'forecasting':r'forecasts?|forecasting|forecasted',
        'budgeting':r'budgets?|budgeting|budgeted',
        'variance analysis':r'variance analysis|budget.to.actual|analyzed (?:\w+ ){0,2}variances?',
        'workflow automation':r'workflow automation|automated (?:\w+ ){0,2}workflows?',
        'sql':r'sql|mysql|postgresql|structured query language'
    })
    def term(t):
        return r'(?<!\w)(?:'+aliases.get(t.lower(),re.escape(t).replace(r'\ ',r'[\s-]+'))+r')(?!\w)'
    software={'excel','sql','python','erp','power bi','tableau','sap','quickbooks','vba','alteryx','power query','bloomberg','tax software'}
    names=[c['name'] for c in role['competencies']]
    domain=[t for t in names if t.lower() not in software]
    tools=[t for t in names if t.lower() in software]
    matches={k:find(term(k)) for k in names}
    a['profile_evidence']=matches
    relevant={k:matches[k] for k in domain if matches[k]}
    hit=set(i for v in relevant.values() for i in v)
    bullets={r['line'] for r in rows}
    applied=sorted(hit&bullets)
    target=min(3 if stage=='student' else 4,len(domain))
    strength=sum(1 if bullets.intersection(ids) else .5 for ids in relevant.values())
    put(T,'core',strength/max(target,1),f'{role["name"]} · {target} applied competencies for full credit. Mentions outside bullets earn half credit.',list(relevant))
    methods=[i for i,s in lines if i in applied and (has(method,s) or has(outcome,s))]
    put(T,'applied',(len(applied)+len(methods))/4,'Two field-specific bullets with methods or deliverables earn full credit.',[f'{len(applied)} applied, {len(methods)} with context']+where(applied))
    onjob=[k for k in tools if bullets.intersection(matches[k])]
    listed=[k for k in tools if matches[k]]
    put(T,'tools',(len(onjob)+len(listed))/(2*max(1,len(tools))),'Half credit for naming each profile tool, full credit for using it in a bullet.', ['Target tools: '+', '.join(tools),'Applied: '+(', '.join(onjob) or 'none'),'Detected: '+(', '.join(listed) or 'none')])
    terms=[t for t in relevant if any(i in matches[t] and len(s.split())>=6 for i,s in lines)]
    put(T,'terminology',len(terms)/min(3,max(1,len(domain))),'Distinct field terms in context, up to three. Verify technical accuracy.',terms)
    depth=[i for i,s in lines if i in applied and has(metric+'|'+method,s)]
    put(T,'differentiators',len(depth)/2,'Field evidence with scale or an explicit method on two lines.',where(depth))
    projects=find(r'\b(?:projects?|case (?:competition|study)|prototype|repository|github|simulation|capstone|engine|workpapers?|dashboard)\b')
    lead=find(r'\b(?:collaborat\w*|mentor\w*|led|coordinat\w*|present\w*|manag\w*|train\w*|taught|captain\w*|supervis\w*|organiz\w*|partnered|coached|communicat\w*)\b')
    ownership=[i for i in lead if i in bullets]
    hands=[r['line'] for r in rows if r['starts_with_recognized_action_verb'] and r['characters']>=30]
    practical=hands if stage!='experienced' else [i for i in hands if i in hit or i in ownership]
    put(E,'practical',len(practical)/(3 if stage=='student' else 5),'Substantive actions in work or projects. Experienced profiles emphasize relevant work and ownership.',where(practical))
    study=find(r'\b(?:accounting|finance|economics|business|management|CPA|coursework|GPA|degree|major|bachelor\w*|master\w*)\b')
    put(E,'academic',.5*bool(school)+.5*bool(study),'Education or training and a subject, credential or academic detail.',where(sorted(set(school+study))))
    put(E,'projects',len(projects)/2,'Two lines identifying a project, case or work product.',where(projects))
    put(E,'transferable',len(ownership)/2,'Two examples of communication, coordination or leadership.',where(ownership))
    signals={'student':[school,projects or hands],'experienced':[ownership,applied],'career_changer':[ownership,projects or applied]}[stage]
    put(E,'stage',sum(map(bool,signals))/2,{'student':'Study plus applied work or initiative.','experienced':'Ownership plus role-specific work.','career_changer':'Transferable skills plus a project or target-role experience.'}[stage],where(sorted(set(signals[0]+signals[1]))))
    for row in rows:row['missing_checks']=[]
    for k,rule,desc in [
      ('clarity',lambda r:r['starts_with_recognized_action_verb'] and not r['generic_phrases'],'Direct action opening without generic phrasing'),
      ('specificity',lambda r:r['numeric_or_scale_evidence_present'] or r['line'] in hit or has(method,r['text']),'Scale, a role term or an explicit method'),
      ('impact',lambda r:r['result'] or has(r'\b(?:for|supporting|providing|enabling|serving|protect\w*|guiding)\b',r['text']),'Outcome, work product or beneficiary'),
      ('conciseness',lambda r:r['characters']<=150,'Up to 150 characters without the bullet marker')]:
        good=[]
        for row in rows:
            if rule(row):good.append(row['line'])
            else:row['missing_checks'].append(k)
        put(B,k,len(good)/max(len(rows),1),f'{desc} · {len(good)} of {len(rows)} bullets',where(good))
    heads=[i for i,s in lines if normalize_heading(s) in {normalize_heading(alias) for v in HEADING_ALIASES.values() for alias in v}]
    put(O,'hierarchy',.5*bool(heads and heads[0]<=lines[min(8,len(lines)-1)][0])+.5*bool(bullets and heads and min(bullets)>heads[0]),'A section starts in the first nine nonempty lines and bullet detail follows a heading.',where(heads))
    early=[i for i,s in lines[:max(1,(len(lines)+1)//2)] if i in hit]
    put(O,'relevance',len(early)/2,'Role evidence in at least two lines in the first half.',where(early))
    stories=[r['line'] for r in rows if r['starts_with_recognized_action_verb'] and r['result'] and (has(method,r['text']) or r['numeric_or_scale_evidence_present'])]
    put(O,'narrative',len(stories)/2,'Two bullets link action, context and a result or deliverable.',where(stories))
    support=[s for s in sections if s in ('leadership','projects','skills','certifications','awards')]
    put(O,'supporting',len(support)/2,'Two supporting sections with content.',support)
    a['limitations'].append('Studio 2 estimates all criteria from observable signals. It does not verify claims or replace a contextual review.')
    return dict(a,feedback_version=2,summary=summarize(scores),scores=scores,rubric=RUBRIC,method='Studio 2.1',role=role['id'],stage=stage)

def compare(old,new):
    c=compare_resume_texts(old,new)
    c['diff']=[(x[:1],redact_contact_values(x[2:])) for x in difflib.ndiff(old.splitlines(),new.splitlines()) if x[0]!='?']
    return c

def audit(old,new,limit,exclude):
    return dict(audit_rewrite(old,new),count=count_characters(new,limit,exclude),words=len(new.split()),skills=list(find_skill_evidence(new)),lost=list(set(find_skill_evidence(old))-set(find_skill_evidence(new))),flags=inspect(new,limit)['flags'] if new.strip() else [])

def run(payload):
    key,*args=json.loads(payload)
    return json.dumps(dict(analyze=analyze,compare=compare,match=match_resume_to_job,audit=audit)[key](*args))
