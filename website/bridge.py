import sys,json,difflib
sys.path.insert(0,'scripts')
from resume_intelligence import analyze_resume_text,find_skill_evidence,redact_contact_values
from job_matching import match_resume_to_job
from bullet_tools import audit_rewrite,inspect_bullet,count_characters
from version_comparison import compare_resume_texts
from summary import RUBRIC,summarize

def analyze(text):
    a=analyze_resume_text(text)
    b=a['bullets']
    for row in b:
        row.update(inspect_bullet(row['text']))
    scores={cat:{k:{'score':None} for k in group} for cat,group in RUBRIC.items()}
    def assess(cat,k,score,reason,evidence):
        scores[cat][k]=dict(score=score,reason=reason,evidence=evidence,deduction_id=k if score<RUBRIC[cat][k] else None)
    sections=a['recognized_sections']
    if len(sections)>=2:
        assess('formatting','structure',min(5,2+len(sections)),'Two recognized section headings earn 4. Three or more earn 5.',sections)
    if b:
        for key,maximum,rule,reason in [
            ('clarity',4,lambda r:r['starts_with_recognized_action_verb'],'Opens with a verb in the action list'),
            ('conciseness',3,lambda r:r['characters']<=150,'At most 150 characters after marker and outer spaces')]:
            good=[r['line'] for r in b if rule(r)]
            assess('bullets',key,round(maximum*4*len(good)/len(b))/4,reason+f" ({len(good)} of {len(b)} bullets)",dict(matched=good,review=[r['line'] for r in b if not rule(r)]))
    return dict(a,summary=summarize(scores),scores=scores,rubric=RUBRIC)

def compare(old,new):
    c=compare_resume_texts(old,new)
    c['diff']=[(x[:1],redact_contact_values(x[2:])) for x in difflib.ndiff(old.splitlines(),new.splitlines()) if x[0]!='?']
    return c

def audit(old,new,limit,exclude):
    return dict(audit_rewrite(old,new),count=count_characters(new,limit,exclude),words=len(new.split()),skills=list(find_skill_evidence(new)),lost=list(set(find_skill_evidence(old))-set(find_skill_evidence(new))),flags=inspect_bullet(new,limit)['flags'] if new.strip() else [])

def run(payload):
    key,*args=json.loads(payload)
    return json.dumps(dict(analyze=analyze,compare=compare,match=match_resume_to_job,audit=audit)[key](*args))
