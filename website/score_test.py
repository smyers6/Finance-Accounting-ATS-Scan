"""Exercise the exact Python payload built for the worker with synthetic evidence."""
import json, os, sys, tempfile
from pathlib import Path
site=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)
    for name,data in json.loads((site/'dist/engine.json').read_text()).items():
        file=Path(name)
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_text(data)
    sys.path.insert(0,folder)
    exec((site/'bridge.py').read_text())
    roles=json.loads((site/'dist/roles.json').read_text())
    sample="""EDUCATION & HONORS
University • Accounting
PROFESSIONAL EXPERIENCE
Analyst 2025
● Reviewed financial statements and workpapers, correcting seven GAAP misstatements
● Presented a prototype in Excel to support testing of internal controls
● Planned team meetings with staff
TECHNICAL SKILLS & INTERESTS
Excel, SQL
"""
    for role in roles:
        for stage in ['student','experienced','career_changer']:
            a=analyze(sample,role,stage)
            assert a['summary']['coverage']==100
            assert 0<=a['summary']['overall_score']<=100
            assert a['summary']['overall_score']==sum(v['earned'] for v in a['summary']['categories'].values())
            assert not a['diagnostics'],a['diagnostics']
            assert not a['bullets'][0]['flags'] and a['bullets'][0]['numeric_or_scale_evidence_present']
    for verb in 'Presented Planned Mentored Answered Captained Assisted Monitored Taught'.split():
        assert not inspect(verb+' a team of six students at events')['flags']
    strong=analyze(sample,roles[0],'student')
    weak=analyze('Skills\nExcel',roles[0],'student')
    assert strong['summary']['earned']>weak['summary']['earned']
    assert strong['summary']['categories']['technical']!=analyze(sample,roles[1],'student')['summary']['categories']['technical']
    only_tool=analyze('Skills\nExcel\nExperience\n• Prepared monthly schedules in Excel',roles[0],'student')
    assert only_tool['scores']['technical']['core']['score']==0
    assert only_tool['scores']['technical']['applied']['score']==0
    assert only_tool['scores']['technical']['tools']['score']==4
    tax='Experience\n• Prepared federal tax returns for review in Excel\n• Analyzed deductions using tax workpapers'
    assert analyze(tax,roles[14],'student')['summary']['earned']>analyze(tax,roles[0],'student')['summary']['earned']
    print('PASS across all 50 profiles, 3 stages, verb checks, word numbers, headings and role sensitivity')
    os.chdir(site)
