"""Run against a locally served build using Playwright, ReportLab and optional axe-core."""
import os,json,time
from pathlib import Path
from io import BytesIO
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright
out=Path(os.getenv('OUTPUT','/tmp/review'))
out.mkdir(exist_ok=True)
url=os.getenv('URL','http://127.0.0.1:8133/')
def fixture(number=42,pages=1,password=None,blank=False):
    stream=BytesIO()
    doc=canvas.Canvas(stream,encrypt=password)
    for i in range(pages):
        if not blank:
            for k,line in enumerate(['Alex Example','Education','School of Business','Experience',f'- Reviewed {number} invoices in Excel','- Tested internal controls with audit evidence from 12 accounts', '- Reviewed financial statements against GAAP in Excel', 'Skills','Excel, SQL']):
                doc.drawString(40,760-k*28,line)
        doc.showPage()
    doc.save()
    return stream.getvalue()
if not os.getenv("URL"):
    import threading,http.server,functools
    server=http.server.ThreadingHTTPServer(("127.0.0.1",8133),functools.partial(http.server.SimpleHTTPRequestHandler,directory="dist"))
    threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH'),args=['--no-sandbox','--disable-gpu'])
    p=b.new_page(bypass_csp=bool(os.getenv("AXE")))
    p.set_default_timeout(30000)
    errors=[];outside=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:outside.append(r.url) if r.url.startswith('http') and not r.url.startswith(url) else None)
    p.on('dialog',lambda d:d.accept())
    def act(a,v=None):
        p.locator(f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v!=None else '')).first.click()
    def shot(name):
        p.evaluate('document.fonts.ready')
        p.screenshot(path=out/(name+'.png'),full_page=p.viewport_size['width']<900)
    def size(w):
        p.set_viewport_size(dict(width=w,height=900 if w>800 else 844))
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
    def axe():
        if os.getenv('AXE'):
            p.add_script_tag(content=Path(os.environ['AXE']).read_text(),type='text/javascript')
            print('axe',p.evaluate('async()=> (await axe.run()).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)])'))
    def file(payload,name='test.pdf'):
        p.set_input_files('#file',dict(name=name,mimeType='application/pdf',buffer=payload))
    p.goto(url)
    p.wait_for_selector('.hero')
    assert p.locator('meta[property="og:image"]').get_attribute('content').endswith('resume-studio-preview.png')
    assert p.locator('meta[name="twitter:card"]').get_attribute('content')=='summary_large_image'
    for w in [1440,1280,1024,845,768,320,390]:
        size(w);shot('home-'+str(w))
    size(1440);axe()
    for payload,name in [(b'bad','invalid.pdf'),(fixture(password='x'),'locked.pdf'),(fixture(blank=True),'scan.pdf'),(b'x'*10000001,'big.pdf'),(b'x','wrong.docx')]:
        if name=='big.pdf':p.eval_on_selector('#file',"input=>{const dt=new DataTransfer();dt.items.add(new File([new Uint8Array(10000001)],'big.pdf'));input.files=dt.files;input.dispatchEvent(new Event('change',{bubbles:true}))}")
        else:file(payload,name)
        p.wait_for_selector('dialog[open]');print(name,p.locator('dialog p').inner_text());act('close')
    start=time.monotonic()
    def drop(data):p.evaluate("""data=>{let dt=new DataTransfer();dt.items.add(new File([new Uint8Array(data)],'resume.pdf',{type:'application/pdf'}));document.querySelector('main').dispatchEvent(new DragEvent('drop',{bubbles:true,dataTransfer:dt}))}""",list(data))
    drop(fixture())
    p.wait_for_selector('canvas')
    print('PDF seconds',round(time.monotonic()-start,2))
    def switch(index,name):
        p.select_option('#role',str(index))
        p.wait_for_selector('#notice:empty',state='attached')
        assert name in p.inner_text('.score')
        return p.inner_text('.score strong'),p.inner_text('.grade')
    audit_score=(p.inner_text('.score strong'),p.inner_text('.grade'))
    tax_score=switch(14,'Federal Tax')
    assert tax_score[0]!=audit_score[0] and tax_score[1]!=audit_score[1]
    assert switch(0,'External Audit')==audit_score
    print('Dropped PDF audit',audit_score,'tax',tax_score)
    assert p.locator('.fixes .finding').count()>0
    for ext,magic in [('pdf',b'%PDF'),('xlsx',b'PK')]:
        if ext=='xlsx':act('export')
        with p.expect_download() as fileinfo:
            p.locator(('dialog ' if ext=='xlsx' else '.fixes ')+f'[data-a="suggestions"][data-v="{ext}"]').click()
        path=out/('Suggestions.'+ext)
        fileinfo.value.save_as(path)
        assert path.read_bytes().startswith(magic)
    print('PDF and Excel downloads passed')
    act('rubric');assert p.evaluate("document.activeElement.tagName")=='SUMMARY'
    p.eval_on_selector('.panel','el=>el.scrollTop=0')
    shot('field-change')
    act('plus');p.wait_for_selector('.magnified canvas')
    assert p.eval_on_selector('#doc','el=>el.scrollWidth<=el.clientWidth')
    act('fit');p.wait_for_selector('canvas')
    p.evaluate("""()=>{const field=document.querySelector('#role');for(const x of [29,1,14]){field.value=x;field.dispatchEvent(new Event('change',{bubbles:true}))}}""")
    p.wait_for_selector('#notice:empty',state='attached')
    assert 'Federal Tax' in p.inner_text('.score')
    assert p.inner_text('.score strong')==tax_score[0]
    act('toggle');assert '42 invoices' in p.inner_text('#doc')
    drop(fixture(56,2));p.wait_for_selector('canvas:nth-child(2)')
    assert 'Federal Tax' in p.inner_text('.score')
    switch(0,'External Audit')
    act('open',1);assert p.inner_text('.score strong')==audit_score[0]
    act('open',2)
    act('nav','Compare');p.wait_for_selector('.gain');assert '56 invoices' in p.inner_text('#diff')
    p.select_option('#mode','Documents');p.wait_for_selector('#right canvas:nth-child(2)');p.wait_for_selector('#left canvas');p.wait_for_timeout(300);shot('docs')
    act('open',1);act('nav','Bullets')
    p.fill('#rewrite','• '+'a'*125);p.wait_for_selector('#audit:has-text("Exact")')
    p.fill('#rewrite','• Reconciled 47 invoices');p.wait_for_selector('.warn')
    act('apply');p.wait_for_selector('#stripTabs [data-v="3"]')
    act('nav','Jobs');act('newJob');p.fill('#posting','Required: SQL and Excel');act('saveJob');p.wait_for_selector('#match h2')
    act('privacy');act('save');p.wait_for_selector('text=Saved locally');p.reload();p.wait_for_selector('#stripTabs')
    assert p.locator('#stripTabs button').count()==3
    act('open',1);p.wait_for_selector('canvas')
    act('export')
    with p.expect_download() as info:act('download',2)
    assert json.loads(info.value.path().read_text())['draft']=='Draft 1'
    analysis=json.loads(info.value.path().read_text())['analysis']
    assert analysis['summary']['coverage']==100 and analysis['summary']['grade'] and sum(map(len,analysis['scores'].values()))==23
    assert analysis['visual_layout_assessment'].startswith('PDF')
    other=b.new_page();other.goto(url);other.wait_for_selector('.hero');other.close()
    act('privacy');act('erase');p.wait_for_selector('.hero');p.reload();p.wait_for_selector('.hero')
    act('paste');p.fill('#input','Education\nNorth University\nExperience\n• Built 42 models');act('create')
    p.wait_for_selector('.score');p.reload();p.wait_for_selector('.hero')
    examples=json.loads(Path("dist/demo.json").read_text())
    p.evaluate("window.scrollTo(0,innerHeight*1.3)")
    p.wait_for_selector('[data-preview="3"][aria-pressed=true]')
    for i,d in enumerate(examples,1):
        p.locator(f'[data-preview="{i}"]').click()
        p.wait_for_timeout(600)
        assert d['score']==float(p.inner_text('.paperScore div span'))
        assert d['lines'][0] in p.inner_text('.selectedLine')
        assert str(d['rating'])+'/10' in p.inner_text('.proofNote')
        assert d["lines"][0] in p.inner_text(".excerpt")
        shot('example-'+str(i))
    act('sample');p.wait_for_selector('#stripTabs [data-v="4"]')
    assert p.inner_text('.score strong').startswith(str(examples[-1]['score']))
    act('open',1)
    act('resolve')
    act('filter','Reviewed')
    assert p.locator('.fixes article:visible').count()==1
    act('filter','All')
    assert p.locator('.finding[data-status=Reviewed]:visible').count()==1
    act('edit');act('useHint')
    assert '[' in p.input_value('#rewrite')
    unsaved=p.input_value('#rewrite')
    p.select_option('#bullet','1');p.select_option('#bullet','0')
    assert p.input_value('#rewrite')==unsaved
    act('apply')
    assert 'bracketed' in p.inner_text('#notice')
    for i,d in enumerate(examples,1):
        act('open',i)
        assert d['score']==float(p.inner_text('.score strong').split()[0])
        assert d['lines'][0] in p.inner_text('#doc')
    p.locator('#doc [data-a=edit]').first.press('Enter')
    assert examples[-1]['lines'][0] in p.input_value('#rewrite')
    act('open',4)
    p.locator('.divider').press('ArrowRight')
    assert p.locator('.divider').get_attribute('aria-valuenow')=='60'
    act('nav','Evolution');p.wait_for_selector('.evo');shot('evolution')
    act('open',4)
    for w in [1440,1280,1024,845,768,320,390]:
        size(w);shot('review-'+str(w))
    act("switch");p.wait_for_selector(".panel");shot("mobile-notes");axe()
    act('nav','Profiles');assert p.locator('#role option').count()==50
    p.select_option('#role','1');p.wait_for_selector('#notice:empty',state='attached');act('nav','Review');p.wait_for_selector('.fieldResult:has-text("Internal Audit")');assert '/ 100' in p.inner_text('.score')
    act('nav','Evolution');assert p.locator('circle').count()==4
    act('nav','Compare');p.select_option('#old','1');p.wait_for_selector('.gain');shot('mobile-compare')
    p.select_option('#mode','Scores')
    p.wait_for_selector('.scoreTable')
    p.locator('.scoreTable summary').first.click()
    assert p.locator('.scoreDetail:visible').count()>0
    shot('score-small')
    act('swap');p.wait_for_selector('.scoreRow')
    assert p.input_value('#new')=='1'
    act('swap');p.wait_for_selector('.scoreRow')
    size(1280);shot('compare')
    act('open',2);act('manage');act('archive');act('nav','History');act('open',2);assert p.locator('#stripTabs button').count()==4
    act('manage');act('back');assert p.locator('#stripTabs button').first.inner_text()=='Draft 2'
    print('Errors',errors,'external requests',outside)
    assert not errors and not outside
    print('PASS')
